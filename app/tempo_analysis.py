# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Worker-owned native spectral analysis and bounded whole-track evidence."""
import ctypes as C
import math

ANALYZER_VERSION = ('spectral-hypotheses', 3, 'percussion-meter', False, 48000, 480, 2048)


class Analyzer:
    def __init__(self,lib,*,whiten=False):
        self.lib=lib;self.handle=None;self.cursor=(C.c_uint64*2)()
        for name,args,result in (
            ('deck_tempo_open',[C.c_int],C.c_void_p),
            ('deck_tempo_close',[C.c_void_p],None),
            ('deck_tempo_push',[C.c_void_p,C.c_void_p,C.c_int],C.c_int),
            ('deck_tempo_result',[C.c_void_p,C.c_void_p,C.c_void_p],C.c_int),
            ('deck_tempo_capture',[C.c_void_p,C.c_void_p,C.c_void_p],C.c_int)):
            fn=getattr(lib,name);fn.argtypes=args;fn.restype=result
        self.handle=lib.deck_tempo_open(int(whiten))
        if not self.handle:raise MemoryError('Cannot allocate tempo analyzer')
        self.context=getattr(lib,'deck_tempo_context',None)
        if self.context:self.context.argtypes=[C.c_void_p];self.context.restype=C.c_double
    def push(self,samples):
        if len(samples)%2:raise ValueError('Expected stereo source samples')
        pcm=(C.c_float*len(samples)).from_buffer(samples)
        if not self.lib.deck_tempo_push(self.handle,pcm,len(samples)//2):raise ValueError('Invalid tempo PCM chunk')
    def capture(self,deck):return bool(self.lib.deck_tempo_capture(deck,self.handle,self.cursor))
    def result(self):
        rows=(C.c_double*36)();summary=(C.c_double*3)()
        count=self.lib.deck_tempo_result(self.handle,rows,summary)
        return dict(bpm=summary[0] or None,confidence=summary[1],ambiguity=summary[2],context_seconds=self.context(self.handle) if self.context else None,
                    candidates=[tuple(rows[3*i:3*i+3]) for i in range(count)])
    def close(self):
        if self.handle:self.lib.deck_tempo_close(self.handle);self.handle=None
    def __enter__(self):return self
    def __exit__(self,*_):self.close()


class TrackEvidence:
    """Fixed tempo bins integrate independent windows without retaining PCM.

    A region contributes at most one vote per bin. Competing hypotheses remain
    visible; silence contributes nothing. This is evidence, not probability.
    """
    def __init__(self):self.bins={};self.regions=0;self.weight=0.
    def add(self,result):
        rows=result['candidates']
        rows=[(b,c,s) for b,c,s in rows if all(math.isfinite(x) for x in (b,c,s)) and 40<=b<=240 and c>=.32 and s>0]
        if not rows:return
        self.regions+=1;maximum=max(s for _,_,s in rows);seen=set()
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
        best=max(self.bins.values(),key=lambda row:row[0]);score,total,confidence,hits=best
        value=total/score
        rival=max((row[0] for row in self.bins.values() if abs(row[1]/row[0]-value)>max(.8,value*.04)),default=0)
        # Conflicting strong regions/metrical levels remain unresolved. Do not
        # make silent intros count as evidence against a later rhythmic region.
        if rival>=score*.97 or hits<self.weight*.5:return None,0.
        return value,min(1.,confidence/score)*( .75 if rival>=score*.90 else 1.)
