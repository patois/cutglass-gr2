# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Worker-owned native spectral analysis and bounded whole-track evidence."""
import ctypes as C
import math
import mmap
from live_tempo import pulse_window
from tempo_model import FRAMES,MODEL_REVISION,ModelSlot,pool_for

ANALYZER_VERSION = ('spectral-hypotheses', 5, 'percussion-meter', MODEL_REVISION, False, 48000, 480, 2048)


class Analyzer:
    def __init__(self,lib,*,whiten=False,budget=None,file_frames=None):
        self.lib=lib;self.handle=None;self.cursor=(C.c_uint64*2)();self.model=None;self.frames=0;self.live=False
        for name,args,result in (
            ('deck_tempo_open',[C.c_int],C.c_void_p),
            ('deck_tempo_close',[C.c_void_p],None),
            ('deck_tempo_push',[C.c_void_p,C.c_void_p,C.c_int],C.c_int),
            ('deck_tempo_result',[C.c_void_p,C.c_void_p,C.c_void_p],C.c_int),
            ('deck_tempo_capture',[C.c_void_p,C.c_void_p,C.c_void_p],C.c_int)):
            fn=getattr(lib,name);fn.argtypes=args;fn.restype=result
        self.live_push=getattr(lib,'deck_tempo_live_push',None)
        if self.live_push:
            self.live_push.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
            self.live_push.restype=C.c_int
        self.live_metrics=getattr(lib,'deck_tempo_live_metrics',None)
        if self.live_metrics:
            self.live_metrics.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p]
            self.live_metrics.restype=C.c_int
        self.context=getattr(lib,'deck_tempo_context',None)
        if self.context:self.context.argtypes=[C.c_void_p];self.context.restype=C.c_double
        self.generation=getattr(lib,'deck_tempo_generation',None)
        if self.generation:self.generation.argtypes=[C.c_void_p];self.generation.restype=C.c_uint64
        self.discard_fn=getattr(lib,'deck_tempo_discard',None)
        if self.discard_fn:self.discard_fn.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p];self.discard_fn.restype=C.c_int
        self.direct=getattr(lib,'deck_tempo_direct_pulse',None)
        if self.direct:self.direct.argtypes=[C.c_void_p];self.direct.restype=C.c_int
        self.bass=getattr(lib,'deck_tempo_bass_support',None)
        if self.bass:self.bass.argtypes=[C.c_void_p];self.bass.restype=C.c_double
        enable=getattr(lib,'deck_tempo_model_enable',None);self.snapshot_fn=getattr(lib,'deck_tempo_model_snapshot',None)
        pool=None
        if enable and self.snapshot_fn:
            enable.argtypes=[C.c_void_p];enable.restype=C.c_int
            self.snapshot_fn.argtypes=[C.c_void_p,C.c_void_p,C.c_int];self.snapshot_fn.restype=C.c_int
            pool=pool_for(lib,budget)
            if pool:
                self.model=ModelSlot(pool)
                # A single pass shorter than the inference window never submits PCM.
                if file_frames is not None and file_frames<FRAMES:self.snapshot_fn=None
        # Resolve the optional worker before allocating native state. A
        # failed worker start may be retried repeatedly under memory pressure.
        self.handle=lib.deck_tempo_open(int(whiten))
        if not self.handle:raise MemoryError('Cannot allocate tempo analyzer')
        if pool and self.snapshot_fn and not enable(self.handle):
            self.close();raise MemoryError('Cannot allocate model source snapshot')
    @property
    def epoch(self):return (self.cursor[1],self.generation(self.handle) if self.generation else 0)
    def push(self,samples):
        if len(samples)%2:raise ValueError('Expected stereo source samples')
        pcm=(C.c_float*len(samples)).from_buffer(samples)
        push=self.live_push if self.live and self.live_push else self.lib.deck_tempo_push
        if not push(self.handle,pcm,len(samples)//2):raise ValueError('Invalid tempo PCM chunk')
        self.frames+=len(samples)//2
    def capture(self,deck):
        self.live=True;result=bool(self.lib.deck_tempo_capture(deck,self.handle,self.cursor))
        if self.model and self.model.epoch!=self.epoch:self.model.reset(self.epoch)
        return result
    def discard(self,deck):
        if not self.discard_fn or not self.discard_fn(deck,self.handle,self.cursor):raise RuntimeError('Cannot discard stale tempo history')
        self.live=True
        if self.model:self.model.reset(self.epoch)
    def snapshot(self):
        if self.snapshot_fn is None:return None
        frames=FRAMES
        # Anonymous pages are populated by the native snapshot with the GIL
        # released. The view owns its mapping until the pipe write completes.
        data=mmap.mmap(-1,frames*8)
        pointer=(C.c_float*(frames*2)).from_buffer(data)
        return memoryview(data).toreadonly() if self.snapshot_fn(self.handle,pointer,frames)==frames else None
    def native_result(self):
        rows=(C.c_double*36)();summary=(C.c_double*3)()
        count=self.lib.deck_tempo_result(self.handle,rows,summary)
        result=dict(bpm=summary[0] or None,confidence=summary[1],ambiguity=summary[2],context_seconds=self.context(self.handle) if self.context else None,
                    direct_pulse=bool(self.direct(self.handle)) if self.direct else False,bass_support=self.bass(self.handle) if self.bass else 0.,
                    candidates=[tuple(rows[3*i:3*i+3]) for i in range(count)])
        if self.live and self.live_metrics:
            result['live_window']=pulse_window(self.live_metrics,self.handle,rows,result)
        return result

    def defer_file(self,native):
        """Freeze one ambiguous opening window before advancing the ring."""
        if self.live or not self.model:raise RuntimeError('Expected FILE model')
        mark,epoch,pcm = self.frames,self.epoch,self.snapshot()
        return lambda: self.model.result(native,mark,epoch,lambda:pcm)

    def result(self,native=None):
        result=self.native_result() if native is None else native
        if self.model:
            mark=self.cursor[0] if self.live else self.frames
            result=self.model.result(result,mark,self.epoch,self.snapshot,live=self.live)
            if self.live and self.model.latest and result.get('live_window'):
                # Model requests use the absolute capture head. Drum times
                # start again at the most recent source boundary.
                bpm,quality,when=self.model.latest
                stamp=result['live_window'].at-(mark-when)/48000
                result=dict(result,live_model=(bpm,quality,stamp))
        return result
    def close(self):
        if self.model:self.model.close();self.model=None
        if self.handle:self.lib.deck_tempo_close(self.handle);self.handle=None
    def __enter__(self):return self
    def __exit__(self,*_):self.close()


class TrackEvidence:
    """Fixed tempo bins integrate independent windows without retaining PCM.

    A region contributes at most one vote per bin. Competing hypotheses remain
    visible; silence contributes nothing. This is evidence, not probability.
    """
    def __init__(self):self.bins={};self.regions=0;self.weight=0.;self.first_leaders=[];self.semantic_regions=0
    def add(self,result):
        rows=result['candidates']
        rows=[(b,c,s) for b,c,s in rows if all(math.isfinite(x) for x in (b,c,s)) and 40<=b<=240 and c>=.32 and s>0]
        if not rows:return
        self.regions+=1;maximum=max(s for _,_,s in rows);seen=set()
        quality=result.get('model_quality',0.)
        if isinstance(quality,(int,float)) and math.isfinite(quality) and quality>=.45:
            self.semantic_regions+=1
            if self.semantic_regions<=2:self.first_leaders.append((max(rows,key=lambda row:row[2])[0],quality))
        # Preserve evidence strength across regions. Normalizing every region
        # to one vote gives a weak outro the same power as a clear drum section.
        region_weight=maximum;self.weight+=region_weight
        for bpm,confidence,score in rows:
            # A logarithmic grid preserves relative tolerance across the range.
            key=round(math.log(bpm/40)/math.log(1.005))
            for k in (key-1,key,key+1):
                if k in seen:continue
                seen.add(k);w=score
                row=self.bins.setdefault(k,[0.,0.,0.,0])
                row[0]+=w;row[1]+=bpm*w;row[2]+=confidence*w;row[3]+=region_weight
    def result(self):
        if not self.bins:return None,0.
        if self.semantic_regions==2:
            (a,qa),(b,qb)=self.first_leaders
            # Two confidently timed but contradictory semantic sections do not
            # establish a musical metre. Loudness/native fusion strength alone
            # cannot supply the missing independent agreement.
            if min(qa,qb)>=.7 and abs(a-b)>max(.8,a*.04):return None,0.
        best=max(self.bins.values(),key=lambda row:row[0]);score,total,confidence,hits=best
        value=total/score
        rival=max((row[0] for row in self.bins.values() if abs(row[1]/row[0]-value)>max(.8,value*.04)),default=0)
        # Conflicting strong regions/metrical levels remain unresolved. Do not
        # make silent intros count as evidence against a later rhythmic region.
        if rival>=score*.97 or hits<self.weight*.5:return None,0.
        return value,min(1.,confidence/score)*( .75 if rival>=score*.90 else 1.)
