# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Asynchronous virtual-record loading and bounded native-cache publication."""
from array import array
import ctypes as C
import errno
import mmap
import os
import signal
import sys
import threading
import time
from dataclasses import dataclass
from memory import file_cache_policy
from audio import Status
from playlist import Decoder,DecodeError,DecodeCancelled,RATE,MAX_READ,identity,audio_path
from file_timeline import FileTimeline,REPEATS,ORDERS,MEMO_FRAMES

CAPTURE_LAG=123
CHUNK=RATE*4
REFILL_RETRY='Low memory. Retrying file read.'

def file_error(error,*,retry=False):
    if isinstance(error,MemoryError) or isinstance(error,OSError) and error.errno==errno.ENOMEM:
        return REFILL_RETRY if retry else 'Not enough memory to load audio'
    return str(error)


def file_reserve_ready(info):
    """Can this deck leave a gap between optional jobs for display or tempo?"""
    if not info or info['loading'] or info['phase']=='LOADING':return False
    if not info['mode']:return True
    first,head,end=info['first'],info['position'],info['end']
    if not first<=head<end or (first>0 and head-first<RATE*8):return False
    # Only a finite, fully buffered ending can waive the forward reserve.
    return end-head>=RATE*12 or (info['phase']=='READY' and info.get('repeat')=='OFF'
                                 and end==info.get('frames'))


class PrefetchBudget:
    """One speculative decode across the session. Playback never waits here."""
    def __init__(self):
        self.slot=threading.Lock()
        self.resume_at=0.
        self.preview_requested_until=self.preview_until=self.next_preview=0.
    def start_playback(self,now,controllers):
        # Let restored files use artwork preparation time to build reserves.
        # Once the decks are ready, leave the first few seconds to initial
        # input, output and drawing. Don't delay the first BPM preview for
        # a short reserve. Urgent refills still bypass acquire on every pass.
        buffered=False
        for controller in controllers:
            info=controller.file_info
            if not file_reserve_ready(info):return
            if not info['mode']:continue
            if info['phase']!='READY':return
            buffered=True
        if buffered:self.resume_at=max(self.resume_at,now+5.)
    def frame(self,now,contacts,late):
        if contacts:self.resume_at=max(self.resume_at,now+.25)
        elif late:self.resume_at=max(self.resume_at,now+.05)
    def acquire(self,now):
        return now>=self.resume_at and now>=self.preview_until and self.slot.acquire(blocking=False)
    def request_preview(self,now):
        # A waiting worker renews this hint every 43–50 ms. It may stop
        # waiting or change tracks before the current refill finishes.
        self.preview_requested_until=now+.080
    def release(self,now):
        # Only the slot owner sets the gap. Leave time for the 25 ms
        # quiet check and a retry, at most once per half second.
        if self.next_preview<=now<self.preview_requested_until:
            self.preview_until=now+.095
            self.next_preview=now+.5
        self.slot.release()
    @staticmethod
    def urgent(head,first,end,start):
        # Direction matters when scratching backwards through cached history.
        return (head-first if start<first else end-head)<RATE*8


@dataclass(frozen=True)
class RecordRequest:
    sequence:int
    paths:tuple
    repeat:str
    order:str
    seed:int
    identity:int=0
    previous:object=None
    origin:float=0
    cue:bool=False
    restore:bool=False
    mode_revision:int=0
    prior_desired:bool=False

@dataclass
class Prepared:
    handle:object
    first:int
    end:int

class FileStatus(C.Structure):
    _fields_=[(key,C.c_uint64) for key in ('epoch','total','first','end')]+[(key,C.c_double) for key in ('position','last_position')]+[(key,C.c_int) for key in ('mode','loading','capacity')]+[(key,C.c_uint64) for key in ('queued','queue_consumed')]+[('queue_ready',C.c_int)]

class NativeFileSource:
    def __init__(self,audio,cache_frames=None):
        self.audio=audio;self.lib=audio.lib;self.handle=audio.handle
        self.capacity=cache_frames if cache_frames is not None else audio.policy.get('file_frames',file_cache_policy(audio.policy['total_bytes'])['frames'])
        p=C.c_void_p;u=C.c_uint64;i=C.c_int;d=C.c_double
        signatures=(('deck_file_status_size',[],C.c_uint),('deck_file_status',[p,C.POINTER(FileStatus)],None),
            ('deck_file_stage_layout',[p,p,i,u],i),('deck_file_stage',[i,u],p),('deck_file_discard',[p],None),('deck_file_stage_window',[p,u],i),
            ('deck_file_stage_publish',[p,u,i,p,p],i),('deck_file_adopt',[p,p,i,d,i],u),('deck_file_exchange',[p,p,i,d,i],u),
            ('deck_file_publish',[p,u,u,i,p,p],i),('deck_file_window',[p,u],u),
            ('deck_file_repeat_read',[p,u,u,u,i,p],i),
            ('deck_file_tempo_read',[p,u,u,i,p],i),
            ('deck_file_read_stereo',[i,p,i],i),('deck_file_read_pcm16',[i,p,i],i),('deck_file_read_mono16',[i,p,i],i),
            ('deck_file_clear',[p],i),('deck_file_mode',[p,i],i),('deck_file_error',[p,p,i],None),('deck_file_seek',[p,d],i),('deck_file_encode_window',[p,i,p,i],i),('deck_file_encode_loop',[p,i,p,i,i],i),('deck_file_samples_finite',[p,i],i),('deck_file_queue_request',[p,d,C.c_uint64],p),('deck_file_queue_arm',[p,p,d,C.c_uint64,C.c_uint64,i],i),('deck_file_queue_retired',[p],p))
        for name,args,result in signatures:
            fn=getattr(self.lib,name);fn.argtypes=args;fn.restype=result
        self.spawn=None
        if hasattr(os,'pidfd_open') and hasattr(signal,'pidfd_send_signal') and hasattr(self.lib,'deck_spawn_decoder'):
            # A recent Python can still be running on an older kernel.
            try:os.close(os.pidfd_open(os.getpid()))
            except OSError:pass
            else:
                self.spawn=self.lib.deck_spawn_decoder
                self.spawn.argtypes=[C.c_int,C.POINTER(C.c_char_p)]
                self.spawn.restype=C.c_int
        self.batch_frames=8192
        self.publish_batches=0
        self.batch_ready=hasattr(self.lib,'deck_file_publish_batch') and hasattr(self.lib,'deck_file_stage_publish_batch')
        if self.batch_ready:
            self.lib.deck_file_publish_batch.argtypes=[p,u,u,i,p,p,i];self.lib.deck_file_publish_batch.restype=i
            self.lib.deck_file_stage_publish_batch.argtypes=[p,u,i,p,p];self.lib.deck_file_stage_publish_batch.restype=i
        if not self.batch_ready:self.batch_frames=512
        if self.lib.deck_file_status_size()!=C.sizeof(FileStatus):raise RuntimeError('File source ABI mismatch')
        self._try_status=C.PYFUNCTYPE(i,p,C.POINTER(FileStatus))(('deck_file_try_status',self.lib))
        args=(p,C.POINTER(Status),C.POINTER(FileStatus),i)
        self.lib.deck_frame_status.argtypes=args;self.lib.deck_frame_status.restype=i
        self._try_frame=C.PYFUNCTYPE(i,*args)(('deck_frame_status',self.lib))
    def frame_status(self,state):
        s=FileStatus()
        # Only the immediate read may run while holding the interpreter.
        if not self._try_frame(self.handle,state,s,1):
            self.lib.deck_frame_status(self.handle,state,s,0)
        return s
    def status(self):
        # Keep the interpreter only for an immediate native snapshot. If
        # audio owns the deck, release it while waiting for the same fields.
        s=FileStatus()
        if not self._try_status(self.handle,C.byref(s)):
            self.lib.deck_file_status(self.handle,C.byref(s))
        return s
    def stage(self,total,anchor,layout=None):
        stage=self.lib.deck_file_stage(self.capacity,total)
        if not stage:raise DecodeError('Cannot allocate the file scratch window')
        try:
            if anchor and not self.lib.deck_file_stage_window(stage,anchor):raise DecodeError('Invalid file window')
            if layout is not None:
                starts,unit,*_=layout
                values=(C.c_uint64*len(starts))(*starts)
                if not self.lib.deck_file_stage_layout(stage,values,len(starts),unit):
                    raise DecodeError('Invalid prediction track boundaries')
            return stage
        except BaseException:
            self.discard(stage)
            raise
    def discard(self,stage):self.lib.deck_file_discard(stage)
    def checked_mode(self,result):
        if not result:
            error=C.create_string_buffer(256);self.lib.deck_file_error(self.handle,error,len(error))
            message=error.value.decode(errors='replace')
            if message.startswith('FEEDBACK LOOP'):raise DecodeError(message)
        return result
    def exchange(self,stage,activate,position,replace):
        """Keep stage ownership. On success it now holds the retired window."""
        return self.checked_mode(self.lib.deck_file_exchange(self.handle,stage,int(activate),position,int(replace)))
    def adopt(self,stage,activate,position,replace,*,stop=False):return self.checked_mode(self.lib.deck_file_adopt(self.handle,stage,int(activate),position,int(replace)|(2 if stop else 0)))
    def clear(self):return bool(self.lib.deck_file_clear(self.handle))
    def mode(self,enabled):return bool(self.checked_mode(self.lib.deck_file_mode(self.handle,int(enabled))))
    def seek(self,frame):return bool(self.lib.deck_file_seek(self.handle,frame))
    def window(self,anchor):return self.lib.deck_file_window(self.handle,anchor)
    def queue_request(self,boundary,ident):return self.lib.deck_file_queue_request(self.handle,boundary,ident)
    def queue_arm(self,stage,target,ident,epoch,replace=False):return bool(self.lib.deck_file_queue_arm(self.handle,stage,target,ident,epoch,replace))
    def queue_retired(self):return self.lib.deck_file_queue_retired(self.handle)
    def read_pcm16(self,stream,program,channels=2):
        if not len(program) or len(program)>RATE*2 or len(program)%2:return False
        samples=(C.c_float*len(program)).from_buffer(program)
        if channels not in (1,2):return False
        read=self.lib.deck_file_read_mono16 if channels==1 else self.lib.deck_file_read_pcm16
        return bool(read(stream.fileno(),samples,len(program)//2))
    def read_stereo(self,pipe,program):
        samples=(C.c_float*len(program)).from_buffer(program)
        return bool(self.lib.deck_file_read_stereo(pipe.fileno(),samples,len(program)//2))
    def samples_finite(self,program):
        samples=(C.c_float*len(program)).from_buffer(program)
        return bool(self.lib.deck_file_samples_finite(samples,len(program)))
    def encode(self,program,*,skip=0,into=None,period=0):
        n=len(program)//2;raw=(C.c_float*len(program)).from_buffer(program)
        # Zero-fill on first native write, outside the interpreter lock.
        if type(skip) is not int or not 0<=skip<n-CAPTURE_LAG:raise DecodeError('Invalid groove window')
        size=(n-CAPTURE_LAG-skip)*2
        out=into
        if out is None:out=(C.c_float*size).from_buffer(mmap.mmap(-1,size*4))
        elif not isinstance(out,C.c_float*size):raise DecodeError('Invalid groove buffer')
        if 0<period<n-skip:
            written=self.lib.deck_file_encode_loop(raw,n,out,skip,period)
        else:written=self.lib.deck_file_encode_window(raw,n,out,skip)
        if written!=n-CAPTURE_LAG-skip:raise DecodeError('Cannot encode this file window')
        return out
    def publish(self,start,raw,groove,*,stage=None,epoch=None,current=lambda:True,batch_frames=512):
        samples=(C.c_float*len(raw)).from_buffer(raw);count=len(raw)//2
        # A prepend must join the retained first frame before extending left.
        # Publishing its lowest chunk first leaves a gap and is rejected.
        prepend=stage is None and start<self.status().first
        batch_frames=batch_frames if self.batch_ready else 512
        if batch_frames not in (512,1024,2048,4096,8192):raise ValueError('Invalid publication batch')
        offsets=range((count-1)//batch_frames*batch_frames,-1,-batch_frames) if prepend else range(0,count,batch_frames)
        for offset in offsets:
            if not current():raise DecodeCancelled('File loading cancelled')
            n=min(batch_frames,count-offset);a=C.byref(samples,offset*8);b=C.byref(groove,offset*8)
            if batch_frames>512:
                ok=self.lib.deck_file_stage_publish_batch(stage,start+offset,n,a,b) if stage else self.lib.deck_file_publish_batch(self.handle,epoch,start+offset,n,a,b,int(prepend))
            else:ok=self.lib.deck_file_stage_publish(stage,start+offset,n,a,b) if stage else self.lib.deck_file_publish(self.handle,epoch,start+offset,n,a,b)
            if getattr(self,'diagnostics_enabled',True):self.publish_batches+=1
            if not ok:raise DecodeCancelled('File source changed')
    def publish_window(self,*args,**kwargs):
        return self.publish(*args,**kwargs,batch_frames=self.batch_frames)
    def repeat_read(self,epoch,unit,start,program,current):
        samples=(C.c_float*len(program)).from_buffer(program)
        frames=len(program)//2
        for offset in range(0,frames,8192):
            if not current():raise DecodeCancelled('File loading cancelled')
            if not self.lib.deck_file_repeat_read(self.handle,epoch,unit,start+offset,
                    min(8192,frames-offset),C.byref(samples,offset*8)):
                raise DecodeCancelled('File source changed')
    def tempo_read(self,decoder,epoch,start,frames):
        if not 0<frames<=MAX_READ:return None
        program=decoder.tempo_buffer(frames)
        samples=(C.c_float*len(program)).from_buffer(program)
        for offset in range(0,frames,8192):
            if decoder.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
            if not self.lib.deck_file_tempo_read(self.handle,epoch,start+offset,
                    min(8192,frames-offset),C.byref(samples,offset*8)):return None
        return program

def _background_priority():
    from processing_layout import background_file_cpu
    background_file_cpu()

class RefillBuffers:
    """Private staging or refill storage, owned through synchronous publication."""
    def __init__(self,*,lead=RATE,count=CHUNK,stage_current=None):
        self.frames=lead+count+CAPTURE_LAG
        self.count=count
        self.stage_current=stage_current
        self.program=self.groove=self.workspace=None
        self.previous=None
        self.repeated=False

    @classmethod
    def for_refill(cls,previous,start,count,total):
        lead=min(start,RATE)
        # Reuse only an exact shape with full lookahead. Terminal windows
        # get their own zero-filled pages, even after a failed decode.
        if (previous is not None and count==previous.count and
                lead+count+CAPTURE_LAG==previous.frames and start+count+CAPTURE_LAG<=total):
            return previous
        return cls(lead=lead,count=count)

    def read(self,playlist,decoder,first,end,cache=None):
        previous,self.previous=self.previous,None
        self.repeated=False
        frames=end-first
        if first<0 or end>playlist.frames or frames<=0:return None
        # A newly allocated window may need a zero tail beyond the final
        # sample. Only a new mapping can supply that padding implicitly.
        if frames!=self.frames:
            if self.program is not None:return None
            if playlist.repeat!='OFF' or end!=playlist.frames:return None
            if not 0<self.frames-frames<=CAPTURE_LAG:return None
        # The shorter side of a rotated loop must fit in the groove workspace.
        if playlist.repeat!='OFF' and frames>=playlist.logical_frames>max(MEMO_FRAMES,2*self.count):return None
        current=self.stage_current
        # Match the entire preroll, program and lookahead at the same
        # playlist phase. Re-encode normally, never copy filter history.
        if cache:source,status,current=cache
        if cache and playlist.repeat!='OFF' and playlist.logical_frames>MEMO_FRAMES:
            unit=playlist.logical_frames
            origin=status.first+(first-status.first)%unit
            self.repeated=origin+frames<=status.end
        if self.program is None:
            size=self.count*2
            storage=mmap.mmap(-1,self.frames*8+size*4,flags=mmap.MAP_PRIVATE)
            self.groove=(C.c_float*size).from_buffer(storage,self.frames*8)
            self.workspace=memoryview(self.groove).cast('B').cast('f')
            self.program=memoryview(storage)[:self.frames*8].cast('f')
        if self.repeated:
            playlist.check_retained(decoder,first,end,current)
            source.repeat_read(status.epoch,unit,origin,self.program,current)
            return self.program
        if playlist.repeat!='OFF' and frames>=playlist.logical_frames:
            if current and not current():raise DecodeCancelled('File loading cancelled')
            playlist.fill_repeat(decoder,first,self.program,self.workspace,current)
            return self.program
        index,start,stop,_=playlist.instance(first)
        if end>stop:
            # Write each side of a track or loop boundary directly into
            # the unpublished buffer. Keep one continuous filter preroll.
            cursor=first
            while True:
                if current and not current():raise DecodeCancelled('File loading cancelled')
                following=min(stop,end)
                decoder.read(playlist.tracks[index],cursor-start,following-cursor,
                             into=self.program[2*(cursor-first):2*(following-first)])
                if following==end:break
                cursor=following
                index,start,stop,_=playlist.instance(cursor)
            # Earlier files can change while a later decoder is running.
            playlist.check_retained(decoder,first,end,current)
            return self.program
        track=playlist.tracks[index]
        offset=first-start
        # Only reuse across seeks with a stable PCM phase. Compressed
        # streams with priming and other WAV rates keep full-window reads.
        stable=track.flac or (track.pcm16_wave and track.source_rate in (44100,RATE))
        if not stable or frames!=RATE+CHUNK+CAPTURE_LAG:
            target=self.program if frames==self.frames else self.program[:2*frames]
            decoder.read(track,offset,frames,into=target)
            return self.program
        # Consecutive windows share the filter history and lookahead. Move
        # only those raw samples after publication, then encode from scratch.
        # Every read still checks file identity. A failed or partial write
        # leaves no reusable range, even if the worker retries immediately.
        delta=offset-previous[1] if previous and previous[0] is track else 0
        overlap=frames-CHUNK
        if delta==CHUNK:
            self.program[:2*overlap]=self.program[2*CHUNK:]
            decoder.read(track,offset+overlap,CHUNK,into=self.program[2*overlap:])
        elif delta==-CHUNK:
            self.program[2*CHUNK:]=self.program[:2*overlap]
            decoder.read(track,offset,CHUNK,into=self.program[:2*CHUNK])
        else:decoder.read(track,offset,frames,into=self.program)
        self.previous=(track,offset)
        return self.program


class FileDeck:
    def __init__(self,source,decoder_factory=None,*,media_root=None):
        self.media_root=media_root
        self.source=source;self.prefetch=None
        # CDLL releases Python execution during the full-buffer scan. Keeping
        # that scan native avoids competing with UI/input on every sample.
        self.decoder_factory=decoder_factory if decoder_factory is not None else lambda:Decoder(
            sample_validator=source.samples_finite,spawn=getattr(source,'spawn',None),
            pipe_reader=getattr(source,'read_stereo',None),pcm_reader=getattr(source,'read_pcm16',None))
        self.lock=threading.Lock();self.operation=threading.Lock()
        self.stop=threading.Event();self.load_event=threading.Event();self.cache_event=threading.Event()
        self.queue_job=None;self.queue_serial=time.monotonic_ns();self.retired=[];self.restore_track=0
        self.sequence=0;self.request=None;self.playlist=None;self.selected=0;self.seek_request=None;self.desired=False
        self.policy=('OFF','FORWARD',0,0);self.mode_revision=0
        self.worker_busy=False
        self.work={name:dict(phase='idle',jobs=0,buffered_jobs=0,repeat_jobs=0,decode_ms=0.,encode_ms=0.,publish_ms=0.,started=0.) for name in ('load','cache')}
        self.phase='EMPTY';self.error='';self.progress=(0,0);self.loading_decoder=None;self.cache_decoder=None
        self.loader=threading.Thread(target=self._load_loop,daemon=True);self.worker=threading.Thread(target=self._cache_loop,daemon=True)
        self.loader.start();self.worker.start()
    def snapshot(self,state=None):
        with self.lock:
            phase=self.phase;error=self.error;desired=self.desired;progress=self.progress;request=self.request
            # Adoption publishes native source and playlist metadata while
            # holding this lock; keep the boundary snapshot in that epoch.
            s=self.source.status() if state is None else self.source.frame_status(state)
            self._queue_consumed_locked(s)
            playlist=self.playlist;selected=self.selected;queued=self.queue_job
            policy=self.policy
            busy=self.worker_busy
            if getattr(self,'diagnostics_enabled',True):
                details=dict(work={key:dict(value) for key,value in self.work.items()},
                             publication_batch_frames=getattr(self.source,'batch_frames',512),
                             publish_batches=getattr(self.source,'publish_batches',0))
            else:details=None
        current,track_start,track_end,has_next=playlist.instance(s.position) if playlist else (0,0,0,False)
        info={
            'worker_busy':busy, 'queued_track':queued['index'] if queued else None,
            'queued_ready':bool(queued and getattr(s, 'queue_ready', False)),
            'queued_name':queued['timeline'].names[queued['index']] if queued else '', 'phase':phase,
            'error':error, 'desired':desired, 'progress':progress, 'epoch':s.epoch,
            'boundary_layout':playlist.boundary_layout if playlist else None,
            'requested_paths':request.paths if request else (), 'paths':playlist.paths if playlist else (),
            'indices':playlist.indices if playlist else (),
            'names':playlist.names if playlist else (), 'selected':selected, 'current':current,
            'track_start':track_start, 'track_end':track_end, 'has_next':has_next,
            'frames':playlist.logical_frames if playlist else 0,
            'repeat':playlist.repeat if playlist else policy[0],
            'order':playlist.order if playlist else policy[1], 'seed':playlist.seed if playlist else policy[2],
            'requested_repeat':policy[0], 'requested_order':policy[1], 'requested_seed':policy[2],
            'repeat_identity':playlist.indices[playlist.single] if playlist and playlist.repeat == 'SINGLE' else policy[3],
            'logical_position':playlist.logical_position(s.position) if playlist else 0, 'position':s.position,
            'last_position':s.last_position, 'mode':bool(s.mode),
            'loading':bool(playlist is not None and s.loading), 'first':s.first, 'end':s.end,
            'capacity':s.capacity,
        }
        if details:info.update(details)
        return info
    def tempo_track(self):
        with self.lock:
            status=self.source.status();self._queue_consumed_locked(status)
            playlist=self.playlist
            if not status.mode or playlist is None:return bool(status.mode),None,False
            index=playlist.track_at(status.position)
            looped=playlist.repeat=='SINGLE' or playlist.repeat=='ALL' and len(playlist.tracks)==1
            return True,playlist.tracks[index],looped
    def tempo_samples(self,decoder,track,offset,frames):
        # Only seek-stable sources. MP3 priming and decoder history must
        # follow the independent sequential scan.
        if not (track.flac or track.pcm16_wave) or track.source_rate not in (44100,48000):return None
        # The fixed-layout stereo export reader is faster and takes no audio lock.
        if decoder.pcm_reader and track.direct_pcm16:return None
        if offset<0 or offset+frames>track.frames:return None
        with self.lock:
            status=self.source.status();self._queue_consumed_locked(status)
            playlist=self.playlist
            if not status.mode or not playlist:return None
            index,start,_,_=playlist.instance(status.position)
            if playlist.tracks[index]!=track:return None
            start+=offset
            if playlist.repeat!='OFF':
                start=status.first+(start-status.first)%playlist.logical_frames
            if start<status.first or start+frames>status.end:return None
        return self.source.tempo_read(decoder,status.epoch,start,frames)
    def load(self,paths,activate=True,*,restore=False,append=False):
        paths=tuple(str(path) for path in paths)
        if not paths:raise DecodeError('Choose at least one audio file')
        with self.lock:
            self._cancel_queue_locked()
            prior_desired=self._fallback_mode()
            previous=self.playlist if append else None;origin=0
            if previous is not None:
                current,origin,_,_=previous.instance(self.source.status().position);self.policy=(*self.policy[:3],previous.indices[current])
            elif not restore:self.policy=(*self.policy[:3],0)
            self.sequence+=1;self.request=RecordRequest(self.sequence,paths,*self.policy,previous=previous,origin=origin,restore=restore,mode_revision=self.mode_revision,prior_desired=prior_desired);self.phase='LOADING';self.error='';self.progress=(0,len(paths));self.desired=bool(activate)
            decoder=self.loading_decoder
        if decoder:decoder.cancel()
        self.load_event.set()
    def append(self,paths):
        # Include the latest pending request when LOAD is pressed again while
        # decoding, so a newer append never drops an earlier addition.
        with self.lock:
            existing=self.request.paths if self.phase=='LOADING' and self.request else self.playlist.paths if self.playlist else ()
        self.load((*existing,*map(str,paths)),append=True)
    def clear(self):
        with self.operation:
            with self.lock:
                if not self.source.clear():raise DecodeError('Release the record before clearing the playlist')
                self.sequence+=1;self.mode_revision+=1;self._cancel_queue_locked()
                self.request=self.playlist=self.seek_request=None;self.selected=0
                self.phase='EMPTY';self.error='';self.progress=(0,0);self.desired=bool(self.source.status().mode)
                decoder=self.loading_decoder
        if decoder:decoder.cancel()
        self.cache_event.set()
    def configure(self,repeat=None,order=None,seed=None,single_identity=None,*,cue=False):
        with self.lock:
            self._cancel_queue_locked()
            old=self.policy
            policy=(old[0] if repeat is None else repeat,old[1] if order is None else order,old[2] if seed is None else seed,old[3] if single_identity is None else single_identity)
            if policy[0] not in REPEATS or policy[1] not in ORDERS or type(policy[2]) is not int or not 0<=policy[2]<2**32 or type(policy[3]) is not int or policy[3]<0:raise DecodeError('Invalid playlist policy')
            playlist=self.playlist;origin=0
            if playlist is not None:
                current,origin,_,_=playlist.instance(self.source.status().position)
                if single_identity is None:policy=(*policy[:3],playlist.indices[current])
            paths=self.request.paths if self.request else playlist.paths if playlist else ()
            self.policy=policy
            if not paths:return
            previous=playlist if playlist and paths==playlist.paths else None
            restore=self.request.restore if self.request else False
            prior_desired=self._fallback_mode()
            self.sequence+=1;self.request=RecordRequest(self.sequence,paths,*policy,previous,origin,cue,restore,self.mode_revision,prior_desired)
            self.phase='LOADING';self.error='';self.progress=(0,len(paths));self.seek_request=None;decoder=self.loading_decoder
        if decoder:decoder.cancel()
        self.load_event.set()
    def select(self,delta):
        with self.lock:
            if self.playlist and self.playlist.tracks:
                self.selected=(self.selected+int(delta))%len(self.playlist.tracks)
                return self.sequence,self.selected
    def _cancel_queue_locked(self):
        latest=None
        request=getattr(self.source,'queue_request',None)
        if request:
            old=request(0,0)
            if old:self.retired.append(old)
            # If playback crossed the boundary first, the replacement is
            # already audible. Reconcile only after native cancellation.
            if self.queue_job is not None:
                latest=self.source.status();self._queue_consumed_locked(latest)
        self.queue_job=None
        self.cache_event.set()
        return latest
    def confirm_selected(self,action='LOAD NOW',expected=None):
        if action!='QUEUE NEXT':return self.seek_selected(expected)
        with self.lock:
            state=self.source.status();self._queue_consumed_locked(state);playlist=self.playlist
            if self.phase!='READY' or playlist is None or expected is not None and expected!=(self.sequence,self.selected):return False
            if not state.mode:return False
            latest=self._cancel_queue_locked()
            if latest is not None:
                if not latest.mode:return False
                state=latest;playlist=self.playlist
            selected=self.selected
            timeline=playlist
            if playlist.repeat=='SINGLE' and selected!=playlist.single:
                timeline=playlist.for_single(selected,capacity=self.source.capacity)
            target=timeline.seek_position(selected,state.position)
            if target is None:target=timeline.initial_position(selected)
            self.queue_serial+=1;ident=self.queue_serial
            boundary=playlist.instance(state.position)[2]
            old=self.source.queue_request(boundary,ident)
            if old:self.retired.append(old)
            # A seek still waiting for the hand to lift would otherwise
            # clear this newer native queue on its first successful retry.
            self.seek_request=None;self.error=''
            self.queue_job=dict(id=ident,sequence=self.sequence,playlist=playlist,timeline=timeline,index=selected,target=target,epoch=state.epoch,ready=False)
        self.cache_event.set();return True
    def _collect_retired(self):
        with self.lock:
            old=self.retired
            if old:self.retired=[]
            else:old=None
        if old:
            for stage in old:self.source.discard(stage)
        take=getattr(self.source,'queue_retired',None)
        if take:
            # Each successful take transfers ownership. Free it before
            # another call or list growth could fail and lose the handle.
            while True:
                retired=take()
                if not retired:break
                self.source.discard(retired)
    def _queue_consumed_locked(self,state):
        job=self.queue_job
        if job is not None and getattr(state,'queue_consumed',0)==job['id']:
            self.playlist=job['timeline'];self.queue_job=None
            # A frame or tempo read can observe the swap before the worker.
            # Retire the old window and recheck the newly adopted range.
            self.cache_event.set()
            if self.playlist.repeat=='SINGLE':self.policy=(*self.policy[:3],self.playlist.indices[job['index']])

    def _service_queue(self,decoder,job):
        state=self.source.status()
        if getattr(state,'queue_consumed',0)==job['id']:
            with self.lock:self._queue_consumed_locked(state)
            return
        if getattr(state,'queued',0)!=job['id']:
            with self.lock:
                if self.queue_job is job:self.queue_job=None
            return
        if job['ready']:return
        current=lambda:not self.stop.is_set() and self.queue_job is job and self.sequence==job['sequence']
        stage=self._stage(job['timeline'],decoder,job['target'],current)
        try:
            with self.operation:
                with self.lock:
                    if current() and self.source.queue_arm(stage.handle,job['target'],job['id'],self.source.status().epoch,job['timeline'] is not job['playlist']):
                        stage=None;job['ready']=True
                    elif current() and self.source.status().epoch!=job['epoch']:self._cancel_queue_locked()
        finally:
            if stage:self.source.discard(stage.handle)
    def seek_start(self):
        if not self.source.status().mode:return False
        with self.lock:
            if not self.playlist or self.phase=='LOADING':return False
            self._cancel_queue_locked()
            playlist=self.playlist;index=playlist.single if playlist.repeat=='SINGLE' else 0
            target=playlist.seek_position(index,self.source.status().position)
            self.seek_request=(playlist,target);self.error=''
        self.cache_event.set();return True
    def seek_selected(self,expected=None):
        if not self.source.status().mode:return False
        with self.lock:
            if not self.playlist:return False
            if expected is not None and expected!=(self.sequence,self.selected):return False
            self._cancel_queue_locked()
            playlist=self.playlist;selected=self.selected;pending=self.phase=='LOADING'
            if pending and self.request is not None and self.request.paths!=playlist.paths:return False
            target=playlist.seek_position(selected,self.source.status().position)
            restage=target is None or pending
            if not restage:self.seek_request=(playlist,target);self.error=''
        if restage:
            self.configure(single_identity=playlist.indices[selected],cue=True);return True
        self.cache_event.set();return True
    def set_mode(self,enabled):
        with self.operation:
            with self.lock:
                if enabled and self.playlist is None:raise DecodeError('Load a playlist first')
                previous=self.desired;self.mode_revision+=1;self.desired=bool(enabled)
                try:self.source.mode(self.desired)
                except (OSError,ValueError,RuntimeError) as error:
                    self.desired=previous;self.error=str(error);raise
                if self.error.startswith('FEEDBACK LOOP'):self.error=''
        self.cache_event.set()
    def close(self):
        self.stop.set();self.load_event.set();self.cache_event.set()
        with self.lock:decoders=(self.loading_decoder,self.cache_decoder)
        for decoder in decoders:
            if decoder:decoder.cancel()
        self.loader.join();self.worker.join()
        with self.lock:self._cancel_queue_locked()
        self._collect_retired()
    def _current(self,sequence):
        with self.lock:return not self.stop.is_set() and self.sequence==sequence
    def _fallback_mode(self):
        # Called under the metadata lock. Superseding a preparation inherits
        # its original mode unless a newer explicit mode choice intervened.
        if self.phase=='LOADING' and self.request is not None and self.request.mode_revision==self.mode_revision:return self.request.prior_desired
        return self.desired
    def _work(self,phase,**values):
        if not hasattr(self,'work'):return
        name='load' if threading.current_thread() is self.loader else 'cache'
        with self.lock:
            self.work[name].update(phase=phase,**values)
            # Both jobs can overlap. Budget updates need only their combined state.
            self.worker_busy=any(job['phase'] in ('decode','encode','publish') for job in self.work.values())
    def _publish(self,*args,**kwargs):
        profile=getattr(self,'diagnostics_enabled',True)
        self._work('publish');started=time.perf_counter() if profile else None
        try:return getattr(self.source,'publish_window',self.source.publish)(*args,**kwargs)
        finally:
            if started is None:self._work('idle')
            else:self._work('idle',publish_ms=(time.perf_counter()-started)*1000)
    def _window(self,playlist,decoder,start,count,buffers=None,cache=None):
        try:
            first=max(0,start-RATE);end=min(playlist.frames,start+count+CAPTURE_LAG)
            profile=getattr(self,'diagnostics_enabled',True)
            if profile:self._work('decode',started=time.monotonic());started=time.perf_counter()
            else:self._work('decode')
            program=buffers.read(playlist,decoder,first,end,cache) if buffers else None
            reused=program is not None
            if not reused:program=playlist.read(decoder,first,end-first)
            if profile:self._work('encode',decode_ms=(time.perf_counter()-started)*1000);started=time.perf_counter()
            else:self._work('encode')
            if not reused:
                padding=start+count+CAPTURE_LAG-end
                if padding:program.extend(array('f',[0])*(padding*2))
            offset=start-first
            if reused and playlist.repeat!='OFF' and playlist.logical_frames<count:
                groove=self.source.encode(program,skip=offset,into=buffers.groove,period=playlist.logical_frames)
            else:groove=self.source.encode(program,skip=offset,into=buffers.groove if reused else None)
            raw=memoryview(program)[offset*2:(offset+count)*2]
            if profile and hasattr(self,'work'):
                name='load' if threading.current_thread() is self.loader else 'cache'
                with self.lock:
                    self.work[name]['jobs']+=1
                    if reused:self.work[name]['buffered_jobs']+=1
                    if reused and buffers.repeated:self.work[name]['repeat_jobs']+=1
            if profile:self._work('prepared',encode_ms=(time.perf_counter()-started)*1000)
            else:self._work('prepared')
            # Owned views retain their backing buffers through publication. No
            # preroll is published, and neither backing allocation is resized.
            return raw,groove
        except BaseException:
            self._work('error');raise
    def _direct_buffers(self,decoder):
        # Custom decoders and publishers keep their original interfaces.
        return type(decoder) is Decoder and type(self.source) is NativeFileSource and sys.byteorder=='little'
    def _stage(self,playlist,decoder,position,current):
        lead=min(RATE*2,self.source.capacity//4);first=max(0,int(position)-lead)
        count=min(CHUNK,self.source.capacity//2,playlist.frames-first)
        stage=self.source.stage(playlist.frames,first,playlist.boundary_layout)
        try:
            # Staging never borrows a cache worker's live decode buffers.
            # Decode straight into anonymous storage, including across joins.
            buffers=None
            if self._direct_buffers(decoder):
                buffers=RefillBuffers(lead=min(first,RATE),count=count,stage_current=current)
            raw,groove=self._window(playlist,decoder,first,count,buffers)
            self._publish(first,raw,groove,stage=stage,current=current)
            return Prepared(stage,first,first+count)
        except BaseException:self.source.discard(stage);raise
    def _load_loop(self):
        _background_priority();handled=-1
        while not self.stop.is_set():
            self.load_event.wait();self.load_event.clear()
            if self.stop.is_set():break
            with self.lock:
                request=self.request
                if request is None:continue
                sequence,paths=request.sequence,request.paths
                if sequence==handled:continue
                handled=sequence
            stage=decoder=None
            try:
                decoder=self.decoder_factory()
                with self.lock:
                    if self.stop.is_set() or self.sequence!=sequence:continue
                    self.loading_decoder=decoder
                tracks=[]
                cached=request.previous.canonical if request.previous is not None else ()
                for index,path in enumerate(paths):
                    if not self._current(sequence):raise DecodeCancelled('File loading cancelled')
                    if index<len(cached) and str(cached[index].path)==path:
                        # A moved file can retain its inode through a new link.
                        if self.media_root is not None:audio_path(path,self.media_root)
                        if identity(cached[index].path)!=cached[index].fingerprint:raise DecodeError('Audio file changed; reload the playlist')
                        tracks.append(cached[index])
                    elif self.media_root is not None:
                        # Resolve once on the worker, immediately before probing.
                        tracks.append(decoder.probe(path,media_root=self.media_root))
                    else:tracks.append(decoder.probe(path))
                    with self.lock:
                        if self.sequence==sequence:self.progress=(len(tracks),len(paths))
                # Every fingerprint has been rechecked, including for a
                # repeat-only edit. Keep the audible timeline immutable.
                previous=request.previous
                if (previous is not None and paths==previous.paths and
                        request.order==previous.order and request.seed==previous.seed):
                    chosen=previous.position_for_identity(request.identity)
                    single=chosen if request.repeat=='SINGLE' else 0
                    playlist=previous.for_repeat(request.repeat,single,capacity=self.source.capacity)
                else:
                    playlist=FileTimeline(tracks,request.repeat,request.order,request.seed,capacity=self.source.capacity)
                    chosen=playlist.position_for_identity(request.identity)
                    if previous is None and not request.cue and not request.restore:chosen=0
                    if request.repeat=='SINGLE' and chosen:
                        playlist=playlist.for_single(chosen,capacity=self.source.capacity)
                while self._current(sequence):
                    with self.lock:target=self._adoption_target(playlist,request)
                    if stage is None or not self._prepared_at(stage,target,playlist.frames):
                        if stage:self.source.discard(stage.handle);stage=None
                        stage=self._stage(playlist,decoder,target,lambda:self._current(sequence));continue
                    with self.operation:
                        with self.lock:
                            if self.stop.is_set() or self.sequence!=sequence:break
                            target=self._adoption_target(playlist,request)
                            if not self._prepared_at(stage,target,playlist.frames):continue
                            # The finally block releases the displaced window
                            # after both the metadata and operation locks are free.
                            epoch=self.source.exchange(stage.handle,self.desired,target,True)
                            if epoch:
                                selected=playlist.single if playlist.repeat=='SINGLE' else 0
                                if request.cue:selected=chosen
                                elif request.previous is not None:selected=playlist.positions[request.previous.indices[self.selected]]
                                self.playlist=playlist;self.selected=selected;self.phase='READY';self.error='';self.seek_request=None
                                if playlist.repeat=='SINGLE':self.policy=(*self.policy[:3],playlist.indices[playlist.single])
                                self.cache_event.set();break
                    self.stop.wait(.02)
            except DecodeCancelled:pass
            except (MemoryError,OSError,ValueError,RuntimeError) as err:
                with self.operation:
                    with self.lock:
                        if not self.stop.is_set() and self.sequence==sequence:
                            self.phase='ERROR';self.error=file_error(err)
                            if self.mode_revision==request.mode_revision:
                                self.desired=request.prior_desired;self.source.mode(self.desired)
            finally:
                if stage:self.source.discard(stage.handle)
                if decoder is not None:decoder.cancel()
                with self.lock:
                    if self.loading_decoder is decoder:self.loading_decoder=None
    @staticmethod
    def _prepared_at(stage,position,total):
        return (stage.first==0 or position>=stage.first+256) and (stage.end==total or position+256<stage.end)
    def _adoption_target(self,playlist,request):
        if request.cue:
            chosen=playlist.position_for_identity(request.identity)
            return playlist.initial_position(chosen)
        if request.previous is None:return playlist.initial_position(playlist.single if playlist.repeat=='SINGLE' else min(self.restore_track,len(playlist.tracks)-1) if request.restore else 0)
        position=self.source.status().position
        if playlist.repeat=='SINGLE':return playlist.initial_position(playlist.single,(position-request.origin)%playlist.unit.frames)
        return playlist.remap(request.previous,position)[1]
    def _cache_loop(self):
        _background_priority()
        while not self.stop.is_set():
            try:
                decoder=self.decoder_factory()
                break
            except MemoryError:
                if self.stop.wait(.25):return
        else:return
        # Staging, seeks and tempo analysis always own separate storage.
        reusable=self._direct_buffers(decoder)
        buffers=None
        with self.lock:self.cache_decoder=decoder
        try:
            while not self.stop.is_set():
                job=None;cleanup_failed=True
                try:
                    self._collect_retired()
                    cleanup_failed=False
                    with self.lock:job=self.queue_job
                    if job is not None:self._service_queue(decoder,job)
                except DecodeCancelled:continue
                except (MemoryError,OSError,ValueError,RuntimeError) as err:
                    # Decoding runs unlocked. A newer confirmation owns its
                    # own stage and must survive an older request's failure.
                    with self.lock:
                        if self.queue_job is job:
                            self.error=file_error(err)
                            if job is not None:self._cancel_queue_locked()
                with self.lock:playlist=self.playlist;seek=self.seek_request
                if not playlist:
                    buffers=None
                    # No head to track. Adoption, queue cancellation and
                    # shutdown all signal this event, including while we
                    # release buffers. Retry a failed cleanup on a timer.
                    self.cache_event.wait(.25 if cleanup_failed else None)
                    self.cache_event.clear();continue
                try:
                    current=lambda:not self.stop.is_set() and self.playlist is playlist
                    if seek and seek[0] is playlist:
                        self._seek(playlist,decoder,seek)
                        with self.lock:
                            if self.seek_request is None and self.error==REFILL_RETRY:self.error=''
                        continue
                    s=self.source.status()
                    with self.lock:job=self.queue_job
                    if job and getattr(s,'queue_consumed',0)==job['id']:
                        with self.lock:self._queue_consumed_locked(s)
                        continue
                    with self.lock:desired=self.desired;preparing=self.phase=='LOADING'
                    if not preparing and desired!=bool(s.mode):
                        with self.operation:
                            with self.lock:
                                if self.playlist is playlist and self.phase!='LOADING' and not self.stop.is_set():self.source.mode(self.desired)
                        s=self.source.status()
                    head=max(0,min(playlist.frames-1,int(s.position)))
                    if head<s.first or head>=s.end:
                        anchor=max(0,head-min(RATE*2,self.source.capacity//4))
                        with self.operation:
                            if current():self.source.window(anchor)
                        s=self.source.status()
                    if (s.first==0 and s.end==playlist.frames and job is None and
                            not cleanup_failed and not preparing and desired==bool(s.mode)):
                        # Every possible position is resident. Seeks, mode
                        # edits, queue changes, adoption and close all wake
                        # this worker. A partial window still tracks motion.
                        buffers=None
                        self.cache_event.wait();self.cache_event.clear();continue
                    capacity=self.source.capacity;retained=s.end-s.first
                    if retained<capacity:
                        wanted_first=max(0,min(head-capacity//2,playlist.frames-capacity))
                        wanted_end=min(playlist.frames,wanted_first+capacity);space=capacity-retained
                        # An empty window must reach the head before backfilling:
                        # otherwise the next pass resets/discards that history.
                        # A moving head can keep the forward target a few samples
                        # ahead forever. Finish missing history before decoding a
                        # tiny forward job; once full, the normal margin gives
                        # prefetch its existing chunk-sized hysteresis.
                        if self.prefetch and s.first>wanted_first and head-s.first<RATE*8 and s.end-head>=RATE*8:
                            count=min(CHUNK,space,s.first-wanted_first);start=s.first-count
                        elif s.end<wanted_end and (not retained or wanted_end-s.end>=min(CHUNK,space) or s.first<=wanted_first):start=s.end;count=min(CHUNK,space,wanted_end-s.end)
                        elif s.first>wanted_first:count=min(CHUNK,space,s.first-wanted_first);start=s.first-count
                        else:self.cache_event.wait(.05);self.cache_event.clear();continue
                    else:
                        margin=min(capacity//4,RATE*16);step=min(CHUNK,capacity//4)
                        if head<s.first+margin and s.first>0:count=min(step,s.first);start=s.first-count
                        elif head>s.end-margin and s.end<playlist.frames:start=s.end;count=min(step,playlist.frames-s.end)
                        else:self.cache_event.wait(.05);self.cache_event.clear();continue
                    if count<=0:self.stop.wait(.02);continue
                    # Explicit loads, queued tracks, seeks and short reserves
                    # bypass this slot. Retry with a fresh head after deferral.
                    budget=self.prefetch
                    optional=budget is not None and not budget.urgent(head,s.first,s.end,start)
                    if optional and not budget.acquire(time.monotonic()):
                        self.cache_event.wait(.04);self.cache_event.clear();continue
                    try:
                        if reusable:buffers=RefillBuffers.for_refill(buffers,start,count,playlist.frames)
                        raw,groove=self._window(playlist,decoder,start,count,buffers,(self.source,s,current))
                        with self.operation:
                            if current():
                                self._publish(start,raw,groove,epoch=s.epoch,current=current)
                                with self.lock:
                                    if self.error==REFILL_RETRY:self.error=''
                    finally:
                        raw=groove=None
                        if optional:budget.release(time.monotonic())
                    if optional:
                        # Give the other deck a turn. A seek wakes this wait.
                        self.cache_event.wait(.12);self.cache_event.clear()
                except DecodeCancelled:continue
                except (MemoryError,OSError,ValueError,RuntimeError) as err:
                    with self.lock:
                        if seek and seek[0] is playlist and self.seek_request is not seek:continue
                        if self.playlist is playlist:
                            self.error=file_error(err,retry=True)
                            if self.error==REFILL_RETRY:buffers=None
                            if self.error.startswith('FEEDBACK LOOP'):
                                self.desired=bool(self.source.status().mode);self.mode_revision+=1
                    self.cache_event.wait(.25);self.cache_event.clear()
        finally:
            decoder.cancel()
            with self.lock:self.cache_decoder=None
    def _seek(self,playlist,decoder,request):
        def current():
            return not self.stop.is_set() and self.playlist is playlist and self.seek_request is request
        target=request[1];s=self.source.status()
        with self.lock:
            if not current():return
            if not self.desired:
                self.seek_request=None
                return
        if s.first<=target and target+256<s.end:
            with self.operation:
                with self.lock:
                    if current() and self.source.seek(target):self.seek_request=None
            self.stop.wait(.02)
            return
        stage=self._stage(playlist,decoder,target,current)
        try:
            while current():
                with self.operation:
                    with self.lock:
                        if not current():break
                        if self.source.exchange(stage.handle,self.desired,target,False):
                            self.seek_request=None
                            break
                self.stop.wait(.02)
        finally:
            if stage:self.source.discard(stage.handle)
