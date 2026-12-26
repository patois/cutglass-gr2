# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Ordered, repeatable records with continuous native sample coordinates.

Repeated audio is supplied at cache boundaries, never by polling and seeking
the playback head. The positive origin leaves backward scratch room while
keeping normal positions small enough for precise fractional interpolation.
"""
from array import array
from copy import copy
import hashlib
from playlist import Playlist,DecodeError,DecodeCancelled,MAX_READ,RATE,identity

REPEATS=('OFF','SINGLE','ALL')
ORDERS=('FORWARD','REVERSE','RANDOM')
TRACK_POLICIES=(('OFF','FORWARD'),('OFF','REVERSE'),('OFF','RANDOM'),
                ('SINGLE','FORWARD'),('ALL','FORWARD'),('SINGLE','REVERSE'),
                ('ALL','REVERSE'),('SINGLE','RANDOM'),('ALL','RANDOM'))
TRACK_MODES=(*ORDERS,'SINGLE REPEAT','REPEAT ALL','SINGLE REPEAT / REVERSE',
             'REPEAT ALL / REVERSE','SINGLE REPEAT / RANDOM','REPEAT ALL / RANDOM')

def track_mode(repeat,order):
    return TRACK_MODES[TRACK_POLICIES.index((repeat,order))]

def track_policy(mode):
    return TRACK_POLICIES[TRACK_MODES.index(mode)]

MAX_TIMELINE=1<<48
MEMO_FRAMES=RATE*2

def ordered_indices(count,order,seed):
    indices=list(range(count))
    if order=='REVERSE':indices.reverse()
    elif order=='RANDOM':indices.sort(key=lambda i:hashlib.sha256(f'{seed}:{i}'.encode('ascii')).digest())
    return tuple(indices)

def _cursor_order(count,order,seed,shuffles):
    if order=='FORWARD':return range(count)
    if order=='REVERSE':return range(count-1,-1,-1)
    if shuffles is None:return ordered_indices(count,order,seed)
    key=count,order,seed
    if key not in shuffles:shuffles[key]=ordered_indices(count,order,seed)
    return shuffles[key]

def remap_cursors(count,old_order,old_seed,new_order,new_seed,positions,indices=None,*,shuffles=None):
    """Keep track identities when a pending policy differs from the active one."""
    if count<2 or (old_order==new_order and (old_order!='RANDOM' or old_seed==new_seed)):
        return positions
    # The immutable active ordering is already attached to the FILE snapshot.
    # Migration and early startup may have only the saved order and seed.
    old=indices if indices is not None and len(indices)==count else _cursor_order(count,old_order,old_seed,shuffles)
    new=_cursor_order(count,new_order,new_seed,shuffles)
    return tuple(new.index(old[i]) if type(i) is int and 0<=i<count else i for i in positions)


class FileTimeline:
    def __init__(self,tracks,repeat='OFF',order='FORWARD',seed=0,single=0,*,capacity=RATE*16):
        if repeat not in REPEATS or order not in ORDERS or type(seed) is not int or not 0<=seed<2**32:raise DecodeError('Invalid playlist policy')
        self.canonical=tuple(tracks)
        indices=ordered_indices(len(self.canonical),order,seed)
        self.indices=tuple(indices);self.tracks=tuple(self.canonical[i] for i in indices)
        if not self.tracks:raise DecodeError('The playlist is empty')
        inverse=[0]*len(indices)
        for position,identity_index in enumerate(indices):inverse[identity_index]=position
        self.positions=tuple(inverse)
        self.repeat=repeat;self.order=order;self.seed=seed
        self.paths=tuple(str(t.path) for t in self.canonical);self.names=tuple(t.name for t in self.tracks)
        self._set_unit(single,capacity)
    def for_single(self,index,*,capacity):
        """Share immutable ordering while the previous loop is still playing."""
        if self.repeat!='SINGLE':raise DecodeError('Expected single-track repeat')
        return self.for_repeat('SINGLE',index,capacity=capacity)
    def for_repeat(self,repeat,single=0,*,capacity):
        """Keep verified tracks in the same order, but reset time coordinates."""
        if repeat not in REPEATS:raise DecodeError('Invalid playlist policy')
        result=copy(self);result.repeat=repeat
        unit=self.unit if self.repeat!='SINGLE' and repeat!='SINGLE' else None
        result._set_unit(single,capacity,unit)
        return result
    def _set_unit(self,single,capacity,unit=None):
        if type(single) is not int or not 0<=single<len(self.tracks):raise DecodeError('Invalid repeated track')
        self._span=None
        self.single=single
        repeat=self.repeat
        self.unit=unit if unit is not None else Playlist((self.tracks[single],) if repeat=='SINGLE' else self.tracks)
        self.logical_frames=self.unit.frames;self.origin=0
        if repeat=='OFF':self.frames=self.unit.frames
        else:
            cycles=MAX_TIMELINE//self.unit.frames
            if cycles<4:raise DecodeError('This record is too long to repeat')
            self.frames=cycles*self.unit.frames
            margin=max(RATE*3600,int(capacity)*2)
            self.origin=((margin+self.unit.frames-1)//self.unit.frames)*self.unit.frames
            if self.origin+self.unit.frames*2>=self.frames:raise DecodeError('Insufficient repeated timeline room')
        self.boundary_layout=(tuple(self.unit.starts),self.unit.frames,self.frames,repeat!='OFF',single if repeat=='SINGLE' else None)
    @property
    def starts(self):
        return tuple(self.initial_position(i) for i in range(len(self.tracks)))
    def position_for_identity(self,identity_index):
        return self.positions[identity_index] if 0<=identity_index<len(self.positions) else 0
    def instance(self,position):
        # The display and tempo worker often share the same track for
        # thousands of reads. Keep one immutable half-open interval per
        # timeline. Concurrent misses can only replace this hint.
        span=self._span
        if span is not None and span[1]<=position<span[2]:return span
        cycle=0 if self.repeat=='OFF' else int(max(0,position))//self.unit.frames*self.unit.frames
        phase=max(0,position-cycle);local=self.unit.track_at(phase)
        index=self.single if self.repeat=='SINGLE' else local
        first=cycle+self.unit.starts[local]
        end=first+self.unit.tracks[local].frames
        span=index,first,end,end<self.frames
        self._span=span
        return span
    def track_at(self,position):return self.instance(position)[0]
    def logical_position(self,position):return max(0,position) if self.repeat=='OFF' else max(0,position)%self.unit.frames
    def initial_position(self,index=0,offset=0):
        first=0 if self.repeat=='SINGLE' else self.unit.starts[index]
        return min(max(0,self.frames-2),max(0,self.origin+first+offset))
    def seek_position(self,index,near):
        if self.repeat=='SINGLE' and index!=self.single:return None
        first=0 if self.repeat=='SINGLE' else self.unit.starts[index]
        cycle=0 if self.repeat=='OFF' else int(max(0,near))//self.unit.frames*self.unit.frames
        return max(0,min(self.frames-2,cycle+first))
    def remap(self,previous,position):
        index,start,_,_=previous.instance(position);identity_index=previous.indices[index]
        target=self.positions[identity_index]
        offset=max(0,min(self.tracks[target].frames-1,position-start))
        return target,self.initial_position(target,offset)
    @staticmethod
    def _check_files(decoder,tracks,current):
        # A stat on removable media can outlive the request that started it.
        # Stop before touching the next path or reusing the completed range.
        cancelled=getattr(decoder,'cancelled',None)
        def check():
            if (cancelled is not None and cancelled.is_set()) or (current and not current()):
                raise DecodeCancelled('File loading cancelled')
        check()
        for track in tracks:
            fingerprint=identity(track.path)
            check()
            if fingerprint!=track.fingerprint:raise DecodeError('Audio file changed; reload the playlist')
    def _check_repeat(self,decoder,current=None):
        self._check_files(decoder,self.unit.tracks,current)
    def check_retained(self,decoder,first,end,current=None):
        """Validate just the files a normal decode of this window would read."""
        if end-first>=self.logical_frames:
            self._check_repeat(decoder,current)
            return
        def covered(position):
            while position<end:
                index,_,position,_=self.instance(position)
                yield self.tracks[index]
        self._check_files(decoder,covered(first),current)
    def _memo(self,decoder,current=None):
        self._check_repeat(decoder,current)
        memo=getattr(decoder,'_cutglass_repeat_unit',None)
        if memo is None or memo[0] is not self:
            samples=self.unit.read(decoder,0,self.unit.frames,current=current)
            # Later tracks may have taken long enough for an earlier file to change.
            self._check_repeat(decoder,current)
            memo=(self,samples)
            decoder._cutglass_repeat_unit=memo
        return memo[1]
    def fill_repeat(self,decoder,start,program,workspace,current):
        """Fill a worker stereo buffer spanning at least one full period."""
        length=self.logical_frames
        if self.repeat=='OFF' or len(program)<2*length:raise DecodeError('Invalid repeat buffer')
        filled=2*length
        phase=2*(start%length)
        split=filled-phase
        # Only samples decoded into program itself may rotate in place.
        # The memo must retain phase zero even for tiny final refills.
        in_place=length>MEMO_FRAMES and filled>len(workspace)
        if length<=MEMO_FRAMES:source=memoryview(self._memo(decoder,current))
        else:
            # Groove encoding starts only after the raw window is complete.
            # Decode each track once. Longer periods fit only in the program.
            source=program[:filled] if in_place else workspace[:filled]
            for offset,track in zip(self.unit.starts,self.unit.tracks):
                if current and not current():raise DecodeCancelled('File loading cancelled')
                decoder.read(track,0,track.frames,into=source[2*offset:2*(offset+track.frames)])
            self._check_repeat(decoder,current)
        if in_place:
            # Rotate in place. Save the smaller side before the overlapping
            # move. Half a full refill always fits in the groove workspace.
            if phase<=split:
                workspace[:phase]=source[:phase]
                source[:split]=source[phase:]
                source[split:]=workspace[:phase]
            else:
                workspace[:split]=source[phase:]
                source[split:]=source[:phase]
                source[:split]=workspace[:split]
        else:
            program[:split]=source[phase:]
            if phase:program[split:filled]=source[:phase]
        # Double from the completed prefix, even for one-frame loops.
        while filled<len(program):
            size=min(filled,len(program)-filled)
            program[filled:filled+size]=program[:size]
            filled+=size

    def read(self,decoder,start,count):
        if type(start) is not int or type(count) is not int or start<0 or count<0 or count>MAX_READ or start+count>self.frames:raise DecodeError('Invalid repeated file window')
        if not count:return array('f')
        if self.repeat=='OFF':return self.unit.read(decoder,start,count)
        length=self.unit.frames;phase=start%length
        if length<=MEMO_FRAMES:
            unit=self._memo(decoder)
            if phase+count<=length:return unit[phase*2:(phase+count)*2]
            if count<=length:return unit[phase*2:]+unit[:(phase+count-length)*2]
            # Rotate one short period so repetition writes directly into the
            # result. Keep the memo untouched even when callers append padding.
            period=unit[phase*2:]+unit[:phase*2] if phase else unit
            cycles,tail=divmod(count,length)
            output=period*cycles
            if tail:output.extend(period[:tail*2])
            return output
        if phase+count<=length:return self.unit.read(decoder,phase,count)
        if count>=length:
            # A complete loop fits in this request. Decode it once without
            # enlarging the persistent short-loop memo or rotating the source.
            unit=self.unit.read(decoder,0,length)
            self._check_repeat(decoder)
            output=unit[phase*2:]
            remaining=count-(length-phase)
            cycles,tail=divmod(remaining,length)
            for _ in range(cycles):output.extend(unit)
            if tail:output.frombytes(memoryview(unit)[:tail*2].cast('B'))
            return output
        # A partial wrap needs only two slices, even for an hours-long track.
        first=length-phase
        return self.unit.read(decoder,phase,first)+self.unit.read(decoder,0,count-first)
