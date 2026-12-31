# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded background inference and semantic beat timing; no audio ownership."""
import atexit
from array import array
import math
import os
from pathlib import Path
import selectors
import signal
from statistics import median
import struct
import subprocess
import threading
import time

MODEL_REVISION = ('beat-this-small0', '6074be2c4d490c5f6101fcc374a1ec72ae93456e23bb6019783b849f5dc7d47b', 1)
FRAMES = 48000*16
TICKS = 800


def _regular_grid(peaks, strength):
    """Fit one constant pulse when most consecutive detections agree.

    Keep the last accepted anchor across an extra detection. A missed beat
    advances the index by two, without inventing evidence for the empty slot.
    """
    if not 8 <= len(peaks) <= 84:
        return None
    gaps = [b-a for a,b in zip(peaks, peaks[1:])]
    seed = median(gaps)
    if not 12 <= seed <= 76:
        return None
    tolerance = max(1.5, .1*seed)
    direct = [i for i,gap in enumerate(gaps) if abs(gap-seed) <= tolerance]
    if len(direct) <= len(gaps)/2:
        return None

    start = direct[0]
    anchor = peaks[start]
    index = 0
    points = [(index, anchor)]
    for peak in peaks[start+1:]:
        gap = peak-anchor
        steps = round(gap/seed)
        if 1 <= steps <= 3 and abs(gap-steps*seed) <= tolerance + (steps-1)*.5:
            index += steps
            points.append((index, peak))
            anchor = peak

    # Require both high precision and high occupancy. A subdivision grid
    # explaining only alternate slots must not turn a slow song into a fast one.
    coverage = len(points)/max(len(peaks), index+1)
    if coverage < .72 or len(points) < 7:
        return None
    x = sum(i for i,_ in points)/len(points)
    y = sum(t for _,t in points)/len(points)
    period = sum((i-x)*(t-y) for i,t in points)/sum((i-x)**2 for i,_ in points)
    if any(abs(t-y-(i-x)*period) > tolerance for i,t in points):
        return None
    # Allow one tick of endpoint quantization across the entire fitted span.
    if not 12.5-1/index <= period <= 75+1/index:
        return None
    quality = strength*coverage
    if quality >= .45:
        return min(240., max(40., 3000/period)), quality


def beat_timing(logits):
    """Local maxima, regular pulse fit, then flexible 2–8 beat fallback."""
    if len(logits)!=TICKS or not all(math.isfinite(x) for x in logits):return None,0.
    groups=[]
    for i in range(6,TICKS-6):
        if logits[i]>0 and logits[i]==max(logits[i-3:i+4]):
            if groups and i==groups[-1][1]+1:groups[-1][1]=i
            else:groups.append([i,i])
    peaks=[(first+last)/2 for first,last in groups]
    if len(peaks)<5:return None,0.
    strength=sum(1/(1+math.exp(-min(80.,logits[first]))) for first,_ in groups)/len(peaks)
    grid = _regular_grid(peaks, strength)
    if grid is not None:
        return grid
    spans=[(peaks[i+k]-peaks[i])/k for k in range(2,min(8,len(peaks)-1)+1) for i in range(len(peaks)-k)]
    period=median(spans);bpm=3000/period if period else 0
    if not 40<=bpm<=240:return None,0.
    quality=strength*sum(abs(x-period)<period*.1 for x in spans)/len(spans)
    return (bpm,quality) if quality>=.45 else (None,0.)


class AnalysisBudget:
    """One display writer, nonblocking observations by optional workers."""
    def __init__(self,display_cpu,*,diagnostics=False):
        self.diagnostics_enabled=diagnostics
        self.display_cpu=display_cpu
        self.resume_at=0.
        self.preview_at=0.
        self.last_frame=None
        self.xruns=0
        self.reason='startup'

    def frame(self,now,interval,work,contacts,loading,xruns):
        # Never queue catch-up scans. Require a quiet interval after pressure,
        # and expire the permission if presentation itself stops progressing.
        if xruns!=self.xruns:delay,reason=10.,'audio'
        elif contacts:delay,reason=.5,'gesture'
        elif interval>.025:delay,reason=.5,'late frame'
        elif interval>.020 or work>.015:delay,reason=.12,'frame budget'
        else:delay,reason=0.,''
        # Speculative cache work yields to the same pressure, but must
        # never throttle itself just because a worker is filling the cache.
        pressure=delay>0
        # A first spectral reading may use a quiet gap between prefetch jobs.
        # Full scans and inference still require the entire file cooldown.
        self.preview_at=max(self.preview_at,now+delay,now+.025 if loading else now)
        # Loading can extend a pause, never shorten a late-frame or audio hold.
        if loading and delay<.35:delay,reason=.35,'file'
        self.xruns=xruns
        if now+delay>=self.resume_at:
            self.resume_at=now+delay
            self.reason=reason
        self.last_frame=now
        return pressure

    def preview_available(self):
        now=time.monotonic()
        return self.last_frame is not None and self.preview_at<=now<self.last_frame+.1

    def retry_delay(self,preview):
        # A wake only rechecks admission. Frames can extend either deadline
        # while a worker sleeps. Avoid spinning on stale frames or low cache
        # headroom after a preview deadline has already passed.
        now=time.monotonic()
        if self.last_frame is None or now>=self.last_frame+.1:return .05
        deadline=self.preview_at if preview and self.preview_at>now else self.resume_at
        # A fixed 50 ms retry can land on every third 60 Hz frame and
        # repeatedly miss the same quiet gap. During file work keep the
        # retry near 20 Hz with a different phase on each attempt.
        minimum=.043 if preview and self.reason=='file' else .020
        return min(.05,max(minimum,deadline-now)) if deadline>now else .05

    def available(self):
        now=time.monotonic()
        return self.last_frame is not None and self.resume_at<=now<self.last_frame+.1

class Pending:
    def __init__(self):self.ready=threading.Event();self.value=None;self.lock=threading.Lock()
    def finish(self,value=None):
        with self.lock:
            if not self.ready.is_set():self.value=value;self.ready.set()
    def result(self,timeout=60,*,budget=None,cancelled=None):
        if budget is None:
            if not self.ready.wait(timeout):raise RuntimeError('Tempo model timed out')
        else:
            # A paused FILE job must not lose progress to its own watchdog.
            # Keep checking ownership even when the display has no spare time.
            while not self.ready.is_set():
                if cancelled and cancelled():raise RuntimeError('Tempo source changed')
                if timeout<=0:raise RuntimeError('Tempo model timed out')
                started=time.monotonic()
                if self.ready.wait(min(.1,timeout)):break
                if budget.available():timeout-=time.monotonic()-started
        if self.value is None:raise RuntimeError('Tempo model request cancelled or failed')
        return self.value


class RetiredRequest(RuntimeError):
    """The owner changed while the pool was serving its snapshot."""


class ModelPool:
    """One single-thread subprocess, four queued snapshots, LIVE priority.

    Pending work is replaceable per analyzer. Epoch/track ownership lives in
    Analyzer, so a completed request can never publish into a different source.
    """
    def __init__(self,command,*,autostart=True,budget=None):
        self.budget=budget;self.idle_cpu=None;self.paused=False;self.pauses=0
        self.command=command;self.condition=threading.Condition();self.pending={}
        self.stopped=False;self.process=None;self.inflight=None;self.serial=0
        self.ready=False;self.completed=0;self.failures=0;self.last_error=''
        self.thread=threading.Thread(target=self.run,daemon=True) if autostart else None
        if self.thread:self.thread.start()
    @property
    def collecting(self):return getattr(self.budget,'diagnostics_enabled',False)
    def submit(self,owner,pcm,*,live=False):
        if len(pcm)!=FRAMES*8:raise ValueError('Expected a 16-second stereo float snapshot')
        with self.condition:
            if self.stopped:return None
            if owner not in self.pending and len(self.pending)>=4:return None
            if owner in self.pending:self.pending[owner][3].finish()
            self.serial+=1;future=Pending()
            self.pending[owner]=(0 if live else 1,self.serial,pcm,future)
            self.condition.notify();return future
    def cancel(self,owner):
        with self.condition:
            job=self.pending.pop(owner,None)
            if job:job[3].finish()
            if self.inflight and self.inflight[0] is owner:
                self.inflight[1].finish()
                self.condition.notify_all()
    def check_request(self):
        if self.stopped or (self.inflight and self.inflight[1].ready.is_set()):
            raise RetiredRequest('Tempo request retired')
    def pop(self):
        owner=min(self.pending,key=lambda k:self.pending[k][:2]);job=self.pending.pop(owner)
        return owner,job[2],job[3]
    def yield_to_playback(self,process):
        # Only the pipe reader stops the owned, isolated child. Never signal
        # from SDL or audio, and never suspend a thread sharing our locks.
        if self.budget is None or self.budget.available():return 0.
        started=time.monotonic()
        process.send_signal(signal.SIGSTOP)
        self.paused=True
        if self.collecting:self.pauses+=1
        try:
            with self.condition:
                while not self.stopped and not self.budget.available():
                    self.check_request()
                    self.condition.wait(.025)
        finally:
            self.paused=False
            process.send_signal(signal.SIGCONT)
        return time.monotonic()-started
    def read(self,count,timeout):
        data=bytearray();deadline=time.monotonic()+timeout;process=self.process
        if process is None:raise RuntimeError('Tempo worker unavailable')
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout,selectors.EVENT_READ)
            while len(data)<count:
                self.check_request()
                if time.monotonic()>=deadline:raise RuntimeError('Tempo worker unavailable')
                deadline+=self.yield_to_playback(process)
                self.check_request()
                if not selector.select(min(.02,max(0,deadline-time.monotonic()))):continue
                block=os.read(process.stdout.fileno(),count-len(data))
                if not block:raise RuntimeError('Tempo worker exited')
                data.extend(block)
        return data
    def send_snapshot(self,process,pcm):
        # Keep ownership checks responsive even when the child stops reading.
        # Avoid joining a 6 MiB snapshot under the interpreter lock.
        fd=process.stdin.fileno()
        os.set_blocking(fd,False)
        deadline=time.monotonic()+30
        with selectors.DefaultSelector() as selector:
            selector.register(fd,selectors.EVENT_WRITE)
            for packet in (memoryview(struct.pack('=I',FRAMES)),memoryview(pcm)):
                while packet:
                    self.check_request()
                    deadline+=self.yield_to_playback(process)
                    self.check_request()
                    if time.monotonic()>=deadline:raise RuntimeError('Tempo input timed out')
                    try:count=os.write(fd,packet)
                    except BlockingIOError:
                        selector.select(.02)
                        continue
                    if not count:raise RuntimeError('Tempo worker input closed')
                    packet=packet[count:]
    def open(self):
        if self.process is not None and self.process.poll() is None:return self.process
        self.process=subprocess.Popen(self.command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=0)
        # Run inference only in CPU time left by SDL. Keep it away from
        # capture, output and the decoder queue. Set the idle policy before
        # moving it, or retain the inherited background affinity on failure.
        self.idle_cpu=None
        if self.budget is not None and self.budget.display_cpu is not None:
            try:
                os.sched_setscheduler(self.process.pid,os.SCHED_IDLE,os.sched_param(0))
                os.sched_setaffinity(self.process.pid,{self.budget.display_cpu})
                self.idle_cpu=self.budget.display_cpu
            except (AttributeError,OSError,ValueError):pass
        try:
            if hasattr(os,'setpriority'):os.setpriority(os.PRIO_PROCESS,self.process.pid,19)
        except (OSError,ValueError):pass
        try:
            if self.idle_cpu is None and os.environ.get('GR2_CPU_SEPARATION')!='0' and hasattr(os,'sched_getaffinity'):
                allowed=os.sched_getaffinity(self.process.pid)
                if len(allowed)>=4:os.sched_setaffinity(self.process.pid,{min(allowed)})
        except (OSError,ValueError):pass
        if struct.unpack('=I',self.read(4,30))[0]!=0x43544d31:raise RuntimeError('Tempo worker protocol mismatch')
        self.ready=True
        return self.process
    def terminate(self):
        process=self.process;self.process=None;self.ready=False
        if process is not None:
            if process.poll() is None:
                try:process.terminate()
                except ProcessLookupError:pass
                try:process.wait(timeout=1)
                except subprocess.TimeoutExpired:process.kill();process.wait(timeout=1)
            for stream in (process.stdin,process.stdout):
                if stream:stream.close()
    def run(self):
        while True:
            with self.condition:
                while not self.pending and not self.stopped:self.condition.wait()
                if self.stopped:break
                if self.budget is not None and not self.budget.available():
                    self.condition.wait(.05)
                    continue
                owner,pcm,future=self.pop();self.inflight=(owner,future)
            start=time.monotonic()
            try:
                if future.ready.is_set():continue
                process=self.open()
                if process is None or self.stopped:raise RuntimeError('Tempo worker unavailable')
                if future.ready.is_set():continue
                self.send_snapshot(process,pcm)
                pcm=None
                logits=array('f');logits.frombytes(self.read(TICKS*4,30))
                value=beat_timing(logits)
                with self.condition:
                    if not future.ready.is_set():
                        if self.collecting:self.completed+=1;self.last_error=''
                        future.finish(value)
            except RetiredRequest:
                # A partially transferred request cannot share its byte stream
                # with another source. Only this worker replaces the child.
                future.finish()
                self.terminate()
                continue
            except (OSError,RuntimeError,ValueError,struct.error) as error:
                with self.condition:
                    if not self.stopped and self.collecting:self.failures+=1;self.last_error=str(error)[:160]
                future.finish();self.terminate()
            finally:
                pcm=None
                with self.condition:self.inflight=None
            # Leave a gap between requests. A single low-priority process
            # bounds CPU ownership while still keeping up with two source
            # streams, each requiring one window per sixteen seconds.
            with self.condition:
                deadline=time.monotonic()+min(1.,max(.1,(time.monotonic()-start)*.1))
                while not self.stopped and time.monotonic()<deadline:self.condition.wait(deadline-time.monotonic())
        self.terminate()
    def close(self):
        with self.condition:
            self.stopped=True
            for job in self.pending.values():job[3].finish()
            self.pending.clear()
            if self.inflight:self.inflight[1].finish()
            self.condition.notify_all()
        # Wake the pool owner. Its pipe operations and pause checks are bounded.
        if self.thread:self.thread.join(timeout=3)
        else:self.terminate()
    def status(self):
        with self.condition:
            process=self.process;running=process is not None and process.poll() is None
            return dict(idle_cpu=self.idle_cpu,paused=self.paused,pauses=self.pauses,ready=bool(running and self.ready),worker_pid=process.pid if running else None,
                        queued_requests=len(self.pending),active_request=bool(self.inflight),
                        completed_requests=self.completed,failed_requests=self.failures,last_error=self.last_error)


_pools={}
_pool_lock=threading.Lock()
def pool_for(library,budget=None):
    name=getattr(library,'_name',None)
    if not name:return None
    directory=Path(name).resolve().parent
    executable=directory/'tempo-model';model=directory/'tempo-model.onnx'
    if not executable.is_file() or not model.is_file():return None
    with _pool_lock:
        if directory not in _pools:_pools[directory]=ModelPool([str(executable),str(model)],budget=budget)
        return _pools[directory]

def close_pools():
    with _pool_lock:
        pools=list(_pools.values());_pools.clear()
    for pool in pools:pool.close()

def pool_status():
    with _pool_lock:pools=list(_pools.values())
    return [pool.status() for pool in pools]

atexit.register(close_pools)


def native_pulse_supported(native):
    # Keep a clear, bass-supported percussion grid. A learned model can also
    # mistake a clean slow pulse for subdivisions, or halve a very fast one.
    # This compares source evidence, without imposing a preferred BPM range.
    return bool(native.get('direct_pulse') or native.get('bpm') and
                native.get('confidence',0.)>=.6 and native.get('ambiguity',1.)<=.2 and native.get('bass_support',0.)>=.8)


def pulse_only(native):
    result=dict(native,model_quality=0.)
    result['candidates']=[(b,q,s*.25) for b,q,s in native.get('candidates',())]
    return result


def refine(native,model,age):
    """Use semantic beat level, retaining current source timing alternatives."""
    if native.get('direct_pulse'):return native
    bpm,quality=model
    rows=native.get('candidates',())
    if age>40:
        if native_pulse_supported(native):return pulse_only(native)
        result=dict(native);result.update(bpm=None,confidence=0.,candidates=[],model_quality=0.)
        return result
    maximum=max((s for _,_,s in rows),default=0.)
    matches=[r for r in rows if r[1]>=.25 and abs(r[0]-bpm)<=max(.8,bpm*.025)] if bpm else []
    if native_pulse_supported(native):
        aligned=bpm and abs(bpm-native['bpm'])<=max(.8,bpm*.025)
        # A proposed different beat level needs both semantic timing and at
        # least as much native periodicity as the established pulse. This
        # prevents learned tempo biases from erasing an explicit drum grid.
        corroborated=quality>=.7 and matches and max(q for _,q,_ in matches)>=native['confidence']
        if not corroborated or aligned:
            if aligned:return dict(native,model_quality=quality)
            # A reliable pulse without semantic confirmation remains useful,
            # but its correlated band votes must not outweigh music sections
            # where the learned beat level and source timing agree.
            return pulse_only(native)
    result=dict(native,model_quality=quality)
    if matches:
        value,strength,score=max(matches,key=lambda r:r[2])
        confidence=(strength+quality)*.5
        others=[(b,q,s*.25) for b,q,s in rows if abs(b-value)>max(.8,value*.025)]
        candidates=[(value,confidence,max(score*2,maximum*2*quality)),*others][:12]
        result.update(bpm=value,confidence=confidence,candidates=candidates,ambiguity=max((s for _,_,s in others),default=0)/candidates[0][2])
        return result
    # A recent semantic prediction may resolve a missing native quarter grid,
    # but still needs a current integer-related source pulse. An old prediction
    # without present timing support cannot refresh the LIVE lock.
    related=bpm and any(q>=.32 and min(abs(b/bpm/r-1) for r in (.5,1.,2.))<.025 for b,q,_ in rows)
    if bpm and age<=8 and related:
        confidence=quality*.8;result.update(bpm=bpm,confidence=confidence,candidates=[(bpm,confidence,max(1.,maximum)*quality)],ambiguity=0.)
    else:result.update(bpm=None,confidence=0.,candidates=[],ambiguity=0.)
    return result


class ModelSlot:
    def __init__(self,pool):
        self.pool=pool;self.cancelled=None;self.owner=object();self.epoch=None;self.future=None
        self.requested=None;self.latest=None;self.failed_until=0.
    def reset(self,epoch):
        self.pool.cancel(self.owner);self.epoch=epoch;self.future=None
        self.requested=None;self.latest=None;self.failed_until=0.
    def result(self,native,mark,epoch,snapshot,*,live=False):
        if epoch!=self.epoch:self.reset(epoch)
        if native.get('direct_pulse'):return native
        if not any(q>=.25 and s>0 for _,q,s in native.get('candidates',())):
            self.reset(epoch)
            result=dict(native);result.update(bpm=None,confidence=0.,candidates=[],model_quality=0.)
            return result
        if self.future and self.future.ready.is_set():
            try:self.latest=(*self.future.result(),self.requested)
            except RuntimeError:self.latest=None;self.failed_until=time.monotonic()+5
            self.future=None
        present=False
        if self.latest and self.latest[0]:
            present=any(q>=.25 and abs(b-self.latest[0])<=max(.8,b*.025) for b,q,_ in native.get('candidates',()))
        interval=8 if live and self.latest and not present else 16
        due=self.requested is None or mark-self.requested>=48000*interval
        if live and due and not self.future and native_pulse_supported(native):
            # A regular, occupied drum grid independently confirms a strong
            # bass-supported spectral winner. Skip the snapshot and model
            # while they agree. A conflict can use the next eligible poll.
            window=native.get('live_window')
            beat=window.drums.get(native['bpm']) if window else None
            if beat and beat.occupancy>=.95 and beat.alignment>=.9:due=False
        if not self.future and due and native.get('context_seconds',0)>=16 and time.monotonic()>=self.failed_until:
            try:pcm=snapshot()
            except (OSError,MemoryError):
                if not live:raise
                # Keep the LIVE spectral history and normal confidence cap.
                # Retry the optional 16-second mapping after a quiet interval.
                self.failed_until=time.monotonic()+5
                pcm=None
            if pcm is not None:
                self.future=self.pool.submit(self.owner,pcm,live=live)
                del pcm  # The queue owns the mapping through the pipe transfer.
                if self.future:self.requested=mark
        if not live and self.future:
            try:self.latest=(*self.future.result(budget=self.pool.budget,cancelled=self.cancelled),self.requested)
            finally:self.future=None
        if self.latest:
            return refine(native,self.latest[:2],max(0.,(mark-self.latest[2])/48000))
        if not live and native.get('context_seconds',0)>=16:
            # A failed/overloaded neural job is transient, not a cacheable
            # classical-only result under the model analyzer's cache identity.
            raise RuntimeError('Tempo model result unavailable')
        if native_pulse_supported(native):return native
        # Show a native provisional estimate while semantic evidence is being
        # acquired, but do not grant a strong or sustained-moderate lock first.
        result=dict(native);result['confidence']=min(.44,result.get('confidence',0.))
        result['candidates']=[(b,min(.44,q),s) for b,q,s in native.get('candidates',())]
        return result
    def close(self):self.pool.cancel(self.owner);self.future=None;self.latest=None
