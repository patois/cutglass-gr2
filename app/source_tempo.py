# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Source tempo, independent of scratched output and instantaneous transport speed."""
from collections import OrderedDict, namedtuple
from contextlib import closing
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import threading
import time
from live_tempo import LiveTempoLock
from tap_tempo import speed
from tempo_model import native_pulse_supported
from tempo_analysis import ANALYZER_VERSION,TrackEvidence
from playlist import Decoder,DecodeCancelled,RATE,MAX_READ
from state_writer import atomic_json
from file_deck import file_reserve_ready

FILE_WINDOW=RATE*16
MIN_PULSE_FRAMES=RATE*4  # 400 feature ticks at 100 Hz

def retained_reader(primary,peer):
    """Keep the original scan slot through a handoff between FILE decks."""
    first=getattr(primary,'tempo_samples',None)
    second=getattr(peer,'tempo_samples',None)
    if first is None or second is None:return first
    def read(decoder,track,start,frames):
        # Each read independently checks the active track, range and epoch.
        # Release all locks before trying the other deck. Never stitch a
        # partial read to a different cache or expose it to the analyzer.
        samples=first(decoder,track,start,frames)
        if samples is not None:return samples
        if decoder.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
        return second(decoder,track,start,frames)
    return read


def preview_candidate(track,looped):
    # The worker must admit the same short clips as the native detector.
    # Only explicit loops can fill missing feature ticks by repetition.
    return looped or track.frames>=MIN_PULSE_FRAMES

def short_preview(native,looped):
    # A single pass cannot fill the model window. Tiled clips can, so
    # require a direct pulse for them. Both use the final rival veto.
    supported=native.get('direct_pulse') if looped else native_pulse_supported(native)
    if not supported or not native.get('bpm'):return None
    proposal=TrackEvidence()
    proposal.add(native)
    value=proposal.result()
    return value if value[0] else None


def octave_contest(native):
    """Two strong, nearly tied pulse levels in the opening region."""
    rows = sorted(native['candidates'], key=lambda row:row[2], reverse=True)
    if len(rows)<2 or native.get('direct_pulse'):
        return False
    bpm,q,score = rows[0]
    return q>=.45 and score>0 and any(
        c>=.45 and s>=.75*score and abs(max(b,bpm)-2*min(b,bpm))<.025*max(b,bpm)
        for b,c,s in rows[1:])


def resolve_opening(first,second):
    """A decisive second region can break a near tie in either direction."""
    rows = sorted(second['candidates'], key=lambda row:row[2], reverse=True)
    if not rows:return None
    b,q,s = rows[0]
    if q<.55 or s<=0 or any(score>.4*s for _,_,score in rows[1:]):return None
    best = max(score for _,_,score in first['candidates'])
    if any(c>=.45 and score>=.75*best and abs(b-x)<.015*b
           for x,c,score in first['candidates']):
        return b,min(.59,q)


Reading=namedtuple('Reading','bpm confidence source file hint',defaults=('',))
UNSET=(Reading(None,0,0,False),Reading(None,0,1,False))


@lru_cache(maxsize=8)
def scaled_tempos(readings,left,right):
    rates=(left,right)
    values=[]
    for i,reading in enumerate(readings):
        bpm=reading.bpm
        if bpm:
            if i!=reading.source:bpm*=rates[reading.source]
            bpm*=rates[i]
        values.append((bpm,reading.confidence))
    return tuple(values)


class SourceBeatCounters:
    def __init__(self,session,*,decoder_factory=Decoder,autostart=True,clock=time.monotonic,analysis_cpu=None,budget=None):
        self.budget=budget
        if budget is not None:
            for deck in session.audio.decks:deck.analysis_budget=budget
        self.analysis_cpu=analysis_cpu
        self.session=session;self.decoder_factory=decoder_factory;self.cache=OrderedDict();self.clock=clock;self.trackers=[LiveTempoLock(),LiveTempoLock()];self.capture_progress=[None,None];self.capture_stalled=[False,False];self.capture_routes=[None,None];self.tracking=()
        self._readings=UNSET;self.model_status=[];self.stop=threading.Event();self.lock=threading.Lock();self.decoders={}
        self.file_update=threading.Event();self.cache_writer=threading.Lock()
        self.sample_enabled=session.router.current.beats
        self.parked=False
        self.arrivals=(threading.Event(),threading.Event())
        self.retries=OrderedDict()
        self.jobs={};self.partial={};self.active={};self.wake=[threading.Event(),threading.Event()];self.file_workers=[]
        root=getattr(session,'root',None)
        self.cache_path=Path(root)/'tempo-cache.json' if root is not None else None
        self.load_cache()
        self.worker=None
        if autostart:self.start()
    def start(self):
        # The first scene can read completed FILE estimates before the
        # analysis threads inherit their normal worker CPU placement.
        if self.worker or self.stop.is_set():return
        for index in range(2):
            thread=threading.Thread(target=self.run_files,args=(index,),daemon=True)
            thread.start();self.file_workers.append(thread)
        worker=threading.Thread(target=self.run,daemon=True)
        worker.start();self.worker=worker
    @property
    def values(self):
        # The sampler publishes both raw readings and their source decks
        # together. Pitch and RPM can change between its half-second polls.
        a,b=self.session.controllers
        return scaled_tempos(self._readings,speed(a),speed(b))
    def display(self):
        # Wake the sampler on a Settings change. The display never runs
        # analyzers, cancels decoders or takes the scan lock.
        if self.sample_enabled!=self.session.router.current.beats and not self.file_update.is_set():
            self.file_update.set()
        # A sampler update must not pair the new tempo with an old status.
        readings=self._readings
        a,b=self.session.controllers
        return scaled_tempos(readings,speed(a),speed(b)),(readings[0].hint,readings[1].hint)

    def file_reading(self,index,key,track,looped,*,schedule=True):
        # Older cache entries may contain subdivision-only readings for
        # clips without enough source ticks. Never publish or scan those.
        if not preview_candidate(track,looped):return Reading(None,0,index,True,'TOO SHORT')
        if schedule:self.file_tempo(index,track,looped)
        with self.lock:
            # The worker may have finished between scheduling and this read.
            if key in self.cache:
                result=self.cache[key]
                hint='' if result[0] else 'NO ESTIMATE'
            elif key in self.partial or key in self.active.values():
                result=self.partial.get(key,(None,0))
                hint='SCANNING'
            else:
                if not schedule and key not in self.retries:return None
                result=None,0
                hint='RETRYING' if key in self.retries else 'WAITING'
        return Reading(*result,index,True,hint)
    def load_cache(self):
        if self.cache_path is None:return
        try:
            with self.cache_path.open('rb') as source:data=source.read(524289)
            if len(data)>524288:return
            data=json.loads(data)
            if data['format']!=1 or data['analyzer']!=json.loads(json.dumps(ANALYZER_VERSION)):return
            rows=data['entries']
            if not isinstance(rows,list) or len(rows)>32:return
            loaded=OrderedDict()
            for path,fingerprint,looped,value,confidence in rows:
                if not isinstance(path,str) or len(path)>4096 or not isinstance(fingerprint,list) or len(fingerprint)!=4 or any(type(v)is not int for v in fingerprint) or type(looped)is not bool:return
                if value is not None and (type(value)not in (int,float) or not math.isfinite(value) or not 40<=value<=240):return
                if type(confidence)not in (int,float) or not math.isfinite(confidence) or not 0<=confidence<=1 or (value is None and confidence!=0):return
                loaded[(path,tuple(fingerprint),looped,ANALYZER_VERSION)]=(value,confidence)
            self.cache.update(loaded)
        except (OSError,ValueError,TypeError,KeyError,RecursionError,OverflowError):pass
    def save_cache(self):
        if self.cache_path is None:return
        # Serialize writes, taking the latest snapshot once the previous
        # writer finishes. Disk latency must never hold the analysis lock.
        with self.cache_writer:
            with self.lock:
                rows=[[key[0],key[1],key[2],*value] for key,value in self.cache.items()]
            try:atomic_json(self.cache_path,dict(format=1,analyzer=ANALYZER_VERSION,entries=rows))
            except (OSError,ValueError):pass
    def remember(self,key,result):
        with self.lock:
            if self.stop.is_set():return result
            self.retries.pop(key,None)
            self.cache[key]=result
            while len(self.cache)>32:self.cache.popitem(last=False)
        self.file_update.set()
        self.save_cache()
        return result
    def publish_partial(self,key,result):
        with self.lock:self.partial[key]=result
        self.file_update.set()
    @staticmethod
    def file_key(track,looped):
        # Repeat only changes the PCM sent to analysis for short clips.
        return (str(track.path),track.fingerprint,looped and track.frames<FILE_WINDOW,ANALYZER_VERSION)
    def current_file(self,index,key):
        mode,track,looped=self.session.files[index].tempo_track()
        return bool(mode and track is not None and self.file_key(track,looped)==key)
    def cancelled(self,index,key):return self.stop.is_set() or not self.session.router.current.beats or not self.current_file(index,key)
    def scan_cancelled(self,index,key):
        # A scan belongs to a recording, while a reading belongs to a deck.
        # Keep the worker alive through handoffs, including blocked reads.
        return (self.stop.is_set() or not self.session.router.current.beats or
                not (self.current_file(index,key) or self.current_file(1-index,key)))
    def file_tempo(self,index,track,looped):
        key=self.file_key(track,looped)
        with self.lock:
            if key not in self.cache and track.frames>=FILE_WINDOW:
                # Earlier cache files used distinct repeat keys for the same
                # long recording. Its duration is known only at lookup time.
                legacy=(key[0],key[1],True,key[3])
                if legacy in self.cache:self.cache[key]=self.cache.pop(legacy)
            if key in self.cache:self.cache.move_to_end(key);return self.cache[key]
            retry=self.retries.get(key)
            if retry and self.clock()<retry[0]:return None,0
            if self.file_workers:
                if key not in self.active.values() and not any(job[0]==key for job in self.jobs.values()):
                    # If the peer still needs our slot, leave its scan or
                    # pending job alone. Both slots run identical analyzers.
                    other=1-index
                    pending=self.jobs.get(index)
                    busy=self.active.get(index)
                    taken=(busy is not None and self.current_file(other,busy) or
                           pending is not None and self.current_file(other,pending[0]))
                    slot=other if taken else index
                    self.jobs[slot]=(key,track,looped)
                    self.wake[slot].set()
                return self.partial.get(key,(None,0))
        return self.analyze_file(index,key,track,looped)
    def preview_ready(self):
        ready=getattr(self.budget,'preview_available',lambda:False)()
        prefetch=getattr(self.session,'prefetch',None)
        if not ready and (prefetch is None or getattr(self.budget,'reason',None)!='file'):return False
        for controller in self.session.controllers:
            if not file_reserve_ready(getattr(controller,'file_info',None)):return False
        # Request a break between speculative jobs only. The analysis
        # budget still decides when work may start after the break.
        if not ready:prefetch.request_preview(time.monotonic())
        return ready

    def wait_for_budget(self,index,key,preview=False):
        while self.budget is not None and not self.budget.available():
            if preview and self.preview_ready():break
            retry=getattr(self.budget,'retry_delay',None)
            if self.stop.wait(retry(preview) if retry else .05) or self.scan_cancelled(index,key):return False
        return not self.scan_cancelled(index,key)
    def analyze_file(self,index,key,track,looped):
        try:return self._scan_file(index,key,track,looped)
        except DecodeCancelled:return None,0
        except (MemoryError,OSError,ValueError,RuntimeError):
            # A broken file or unavailable model must not trigger a full
            # rescan every sampler tick. Both decks share the retry time.
            if not self.scan_cancelled(index,key):
                with self.lock:
                    delay=min(8.,2*self.retries.get(key,(0,.25))[1])
                    self.retries[key]=(self.clock()+delay,delay)
                    self.retries.move_to_end(key)
                    while len(self.retries)>2:self.retries.popitem(last=False)
                # Retire a provisional BPM promptly on both decks. The
                # sampler owns the display and the existing retry schedule.
                self.file_update.set()
            return None,0

    def _scan_file(self,index,key,track,looped):
        source=self.session.files[index].source
        decoder=self.decoder_factory(sample_validator=source.samples_finite)
        if self.decoder_factory is Decoder:
            # The analyzer consumes each block synchronously. A short loop
            # keeps the opening samples for a later wrap and needs ownership.
            decoder.reuse_tempo=track.frames>=FILE_WINDOW
            decoder.spawn=getattr(source,'spawn',None)
            if hasattr(source,'tempo_read'):
                decoder.tempo_samples=retained_reader(self.session.files[index],self.session.files[1-index])
            decoder.pipe_reader=getattr(source,'read_stereo',None)
            decoder.pcm_reader=getattr(source,'read_pcm16',None)
        if isinstance(decoder,Decoder):decoder.decoder_nice=15
        with self.lock:
            if self.scan_cancelled(index,key):decoder.cancel();return None,0
            # Identical track identities share evidence, even if both workers
            # were woken before either one had claimed the track.
            if key in self.cache or key in self.active.values():
                decoder.cancel()
                return self.cache.get(key,self.partial.get(key,(None,0)))
            self.decoders[index]=decoder;self.active[index]=key
        try:
            evidence=TrackEvidence();processed=0;last=0
            opening=deferred=early=None
            provisional=False
            chunks=decoder.tempo_chunks(track) if isinstance(decoder,Decoder) else (
                decoder.read(track,pos,min(MAX_READ,track.frames-pos)) for pos in range(0,track.frames,MAX_READ))
            # Loops can fill the model window even from a very short track.
            file_frames=None if looped else track.frames
            with closing(chunks),self.session.audio.decks[index].tempo_analyzer(file_frames=file_frames) as analyzer:
                if getattr(analyzer,'model',None) is not None:
                    analyzer.model.cancelled=lambda:self.scan_cancelled(index,key)
                while processed<track.frames:
                    preview=(getattr(analyzer,'model',None) is not None and
                             preview_candidate(track,looped) and (last==0 or deferred is not None))
                    if not self.wait_for_budget(index,key,preview):return None,0
                    count=min(MAX_READ,track.frames-processed)
                    samples=next(chunks,None)
                    if samples is None or len(samples)!=count*2:raise ValueError('Short tempo decoder read')
                    # The 16 s window needs at most one 8 s prefix from
                    # a two-read clip. Keep only the samples needed to wrap.
                    if looped and track.frames<FILE_WINDOW:
                        needed=min(track.frames,FILE_WINDOW-track.frames)
                        if processed==0:loop_samples=samples
                        elif processed<needed:loop_samples.extend(samples[:(needed-processed)*2])
                    if not self.wait_for_budget(index,key,preview):return None,0
                    analyzer.push(samples);processed+=count;del samples
                    if preview and processed==MAX_READ and track.frames>=FILE_WINDOW:
                        # The opening eight seconds are already in the ring.
                        # Recheck pressure after the FFT. No extra reads,
                        # model snapshots or votes in the whole-track result.
                        if not self.wait_for_budget(index,key,True):return None,0
                        first=analyzer.native_result()
                        if self.scan_cancelled(index,key):return None,0
                        if first.get('bpm') and not octave_contest(first):
                            proposal=short_preview(first,False)
                            if proposal and abs(proposal[0]-first['bpm'])<=max(.8,.015*first['bpm']):
                                self.publish_partial(key,proposal)
                                provisional=True
                    if processed-last>=FILE_WINDOW or processed==track.frames:
                        if looped and track.frames and track.frames<FILE_WINDOW:
                            remaining=FILE_WINDOW-track.frames
                            # Group whole repetitions into at most 250 ms of
                            # extra PCM for tiny loops. Preserve the final
                            # partial repeat and all budget/cancellation checks.
                            repeats=max(1,(RATE//4)//track.frames)
                            chunk=loop_samples*repeats if repeats>1 else loop_samples
                            while remaining:
                                if not self.wait_for_budget(index,key,preview):return None,0
                                n=min(remaining,track.frames*repeats,MAX_READ)
                                analyzer.push(chunk if n*2==len(chunk) else memoryview(chunk)[:n*2])
                                remaining-=n
                        if not self.wait_for_budget(index,key,preview):return None,0
                        native=None
                        if preview:
                            native=analyzer.native_result()
                            if self.scan_cancelled(index,key):return None,0
                            if track.frames<FILE_WINDOW:
                                early=short_preview(native,looped)
                            elif deferred is not None:
                                early=resolve_opening(opening,native)
                            elif track.frames>=RATE*32 and octave_contest(native):
                                if provisional:
                                    self.publish_partial(key,(None,0))
                                    provisional=False
                                opening=native
                                deferred=analyzer.defer_file(native)
                                last=processed
                                continue
                            elif native.get('bpm') and native_pulse_supported(native):
                                early=native['bpm'],native['confidence']
                            if early:
                                self.publish_partial(key,early)
                            elif provisional:
                                self.publish_partial(key,(None,0))
                            provisional=False
                            # No inference, cache publication or further scan
                            # under the shorter preview allowance.
                            if not self.wait_for_budget(index,key):return None,0
                            if deferred is not None:
                                evidence.add(deferred())
                                deferred=None
                                if not self.wait_for_budget(index,key):return None,0
                        result=analyzer.result(native) if preview else analyzer.result()
                        if self.scan_cancelled(index,key):return None,0
                        evidence.add(result);last=processed
                        value=evidence.result()
                        if opening and processed==RATE*32 and early and value[0] is None:
                            value=early
                        self.publish_partial(key,value)
                    # Yield between decoder chunks without delaying LIVE work.
                    if self.file_workers and self.stop.wait(.005):return None,0
            if self.scan_cancelled(index,key):return None,0
            return self.remember(key,evidence.result())
        finally:
            decoder.cancel()
            with self.lock:
                self.partial.pop(key,None)
                if self.decoders.get(index) is decoder:self.decoders.pop(index,None)
                if self.active.get(index)==key:self.active.pop(index,None)
    def output_ready(self):
        status=getattr(self.session.audio,'status',None)
        # Optional FILE decoding/inference starts after the output has moved
        # beyond initial buffering. Audio initialization owns startup resources.
        return status is None or status().stream[0].frames>=RATE//2
    def prepare_worker(self):
        # A low-priority Python owner can stall SDL and input on every GIL
        # handoff. Only the decoder and inference processes run at low priority.
        # Decoder children and the model-pool thread inherit this mask. Keep
        # decoding off display and audio CPUs. ModelPool places inference separately.
        if self.analysis_cpu is not None:
            try:os.sched_setaffinity(0,{self.analysis_cpu})
            except (AttributeError,OSError,ValueError):pass
    def run_files(self,index):
        self.prepare_worker()
        while not self.stop.is_set():
            self.wake[index].wait();self.wake[index].clear()
            with self.lock:
                # Reserve this slot during startup and frame-budget waits.
                # A deck handoff must see the job even before a decoder exists.
                job=self.jobs.get(index)
                if job is None:continue
                if job[0] in self.cache:
                    self.jobs.pop(index)
                    continue
            key,track,looped=job
            try:
                while not self.scan_cancelled(index,key) and not self.output_ready():
                    if self.stop.wait(.05):return
                if self.wait_for_budget(index,key,preview_candidate(track,looped)):self.analyze_file(index,key,track,looped)
            finally:
                with self.lock:
                    if self.jobs.get(index) is job:self.jobs.pop(index)
    def base(self,index,visited=(),results=None):
        # A deck feeding its peer must contribute just one observation
        # to its LIVE lock during this sampling pass.
        if results is None:results={}
        if index in visited:return UNSET[index]
        if index not in results:results[index]=self._base(index,visited,results)
        return results[index]
    def _base(self,index,visited,results):
        file=self.session.files[index];mode,track,looped=file.tempo_track()
        if mode:
            self.trackers[index].reset()
            self.capture_stalled[index]=False
            close=getattr(self.session.audio.decks[index],'close_tempo',None)
            if close:close()
            if track is None:return UNSET[index]
            key=self.file_key(track,looped)
            reading=self.file_reading(index,key,track,looped)
            return reading if self.current_file(index,key) else UNSET[index]
        if self.session.audio.decks[index].source=='other':
            self.trackers[index].reset()
            self.capture_stalled[index]=False
            close=getattr(self.session.audio.decks[index],'close_tempo',None)
            if close:close()
            return self.base(1-index,(*visited,index),results)
        try:value,confidence=self.live(index,results)
        except (MemoryError,OSError,RuntimeError):
            # Failure to open or resume one LIVE analyzer must leave the
            # sampler running for its peer. Retry on the next regular poll.
            close=getattr(self.session.audio.decks[index],'close_tempo',None)
            if close:close()
            self.trackers[index].reset()
            value,confidence=None,0
        hint='' if value else 'CHECK INPUT' if self.capture_stalled[index] else 'LISTENING'
        return Reading(value,confidence,index,False,hint)
    def input_key(self,index):
        # session_core_append fans one hardware stream out to both capture
        # rings. Their gain precedes storage, so different trims can produce
        # different attacks. Never assume standalone decks share a stream.
        audio=self.session.audio.decks[index]
        if getattr(audio,'owner',None) is not self.session.audio or audio.source not in ('usb','analog'):
            return None
        gain=self.session.controllers[index].values.get('input_gain')
        if gain is not None and gain>0:return ('input',audio.source,gain)

    def live(self,index,results):
        audio=self.session.audio.decks[index];now=self.clock()
        stream=self.input_key(index)
        if self.capture_routes[index]!=audio.source:
            self.trackers[index].reset()
            self.capture_progress[index]=None;self.capture_stalled[index]=False;self.capture_routes[index]=audio.source
        status=getattr(audio,'status',None)
        if status is not None:
            count=status().captured;previous=self.capture_progress[index]
            if previous is None or previous[0]!=count or now<previous[1]:
                self.capture_progress[index]=(count,now);self.capture_stalled[index]=False
            elif now-previous[1]>1.5:
                if not self.capture_stalled[index]:
                    discard=getattr(audio,'discard_tempo',None)
                    if discard:discard()
                    self.capture_stalled[index]=True
                # Preserve the finite display hold during a gap, while all
                # analysis history starts after its pre-gap capture head.
                key=self.trackers[index].key or ('live',index,audio.source,getattr(audio,'tempo_epoch',None))
                return self.trackers[index].update(None,0.,now,key)
        # Reuse a completed observation even if the display budget closed
        # during the first analysis. Each deck still has its own watchdog,
        # display hold, pitch and RPM. No votes survive a change of source.
        if stream and stream in results:
            source,answer=results[stream]
            if self.input_key(source)==stream:
                audio.close_tempo()
                self.trackers[index].share_display(self.trackers[source],('shared',index,audio.source))
                return answer
        tracker=self.trackers[index]
        if self.budget is not None and not self.budget.available():
            # No capture, FFT, snapshot or inference admission under pressure.
            # Age the last estimate normally without accumulating stale votes.
            answer=tracker.update(None,0.,now,tracker.key) if tracker.key else (None,0)
        else:
            value,confidence=audio.tempo(False)
            evidence=getattr(audio,'tempo_evidence',None)
            key=('live',index,audio.source,getattr(audio,'tempo_epoch',None))
            answer=(tracker.observe(evidence,now,key) if evidence is not None
                    else tracker.update(value,confidence,now,key))
        if stream and self.input_key(index)==stream:results[stream]=index,answer
        return answer
    def sample(self):
        self.sample_enabled=self.session.router.current.beats
        self.parked=False
        if not self.sample_enabled:
            for tracker in self.trackers:tracker.reset()
            # A retiring scan can still create an inference pool. Repeat
            # cleanup until all producers have left before waiting indefinitely.
            self.parked=not self.retire_scans(set())
            from tempo_model import close_pools
            close_pools()
            for audio in self.session.audio.decks:
                close=getattr(audio,'close_tempo',None)
                if close:close()
            self.capture_stalled=[False,False];self.capture_progress=[None,None]
            self._readings=UNSET;self.tracking=();self.model_status=[];return self.values
        results={}
        # When deck one joins deck two, keep the established analyzer
        # and its pending inference. The returned deck order stays fixed.
        first,second=(t.key for t in self.trackers)
        if (second and second[0]=='live' and second[2]==self.session.audio.decks[1].source
                and (not first or first[0]!='live' or first[2]!=second[2])):
            stream=self.input_key(1)
            if stream and self.input_key(0)==stream:self.base(1,results=results)
        self._readings=(self.base(0,results=results),self.base(1,results=results))
        # Do not acquire the inference pool locks or poll its subprocess
        # for diagnostic snapshots during ordinary playback.
        if getattr(self.budget,'diagnostics_enabled',False):
            from tempo_model import pool_status
            self.model_status=pool_status()
            self.tracking=tuple(dict(locked=t.locked,bpm=t.value,confidence=t.confidence) for t in self.trackers)
        elif self.tracking or self.model_status:
            self.tracking=();self.model_status=[]
        return self.values
    def file_changed(self,index):
        # The display noticed an adopted file or track boundary. Signal only.
        # The sampler rechecks the audible source and owns all publication.
        self.arrivals[index].set()
        self.file_update.set()
    def retire_scans(self,wanted):
        # Slots can serve either deck after a handoff. Interrupt stale pipe
        # reads outside the cache lock and only from the sampler.
        with self.lock:
            for key in tuple(self.retries):
                if key not in wanted:self.retries.pop(key)
            for slot,job in tuple(self.jobs.items()):
                if job[0] not in wanted:self.jobs.pop(slot)
            obsolete=[decoder for slot,decoder in self.decoders.items()
                      if self.active.get(slot) not in wanted]
            active=bool(self.active)
        for decoder in obsolete:decoder.cancel()
        return active
    def refresh_files(self):
        # Only the sampler publishes values. A FILE update must never add
        # observations to an unrelated LIVE tracker. Only a new track may
        # request a scan between regular samples.
        if not self.session.router.current.beats:return
        readings=list(self._readings)
        arrivals=[event.is_set() for event in self.arrivals]
        for event,arrived in zip(self.arrivals,arrivals):
            if arrived:event.clear()
        tracks=[file.tempo_track() for file in self.session.files]
        keys=[self.file_key(track,looped) if mode and track is not None else None
              for mode,track,looped in tracks]
        if any(arrivals):self.retire_scans(set(keys)-{None})
        for index,(mode,track,looped) in enumerate(tracks):
            arrived=arrivals[index];key=keys[index]
            if key is None:
                if arrived:
                    # Drop the old file on both routes without discarding a
                    # newer LIVE observation from the regular sampling pass.
                    for i,reading in enumerate(readings):
                        if reading.file and reading.source==index:readings[i]=UNSET[i]
                    if not mode and self.session.audio.decks[index].source=='other':
                        peer=readings[1-index]
                        if peer.source!=index:readings[index]=peer
                continue
            reading=self.file_reading(index,key,track,looped,schedule=arrived and self.file_workers)
            if reading is None or self.cancelled(index,key):continue
            readings[index]=reading
            peer=1-index
            if self.session.audio.decks[peer].source=='other' and not self.session.files[peer].tempo_track()[0]:
                readings[peer]=readings[index]
        self._readings=tuple(readings)
    def run(self):
        self.prepare_worker()
        while not self.stop.is_set():
            self.sample()
            deadline=time.monotonic()+.5
            while not self.stop.is_set() and self.sample_enabled==self.session.router.current.beats:
                remaining=None if self.parked else deadline-time.monotonic()
                if remaining is not None and remaining<=0:break
                if not self.file_update.wait(remaining):break
                self.file_update.clear()
                if self.sample_enabled and not self.stop.is_set():self.refresh_files()
    def close(self):
        self.stop.set()
        self.file_update.set()
        from tempo_model import close_pools
        close_pools()
        with self.lock:
            for decoder in self.decoders.values():decoder.cancel()
        for event in self.wake:event.set()
        if self.worker:self.worker.join()
        for thread in self.file_workers:thread.join()
        # A worker entering analysis during the first shutdown may have
        # registered a pool late. No producers remain after these joins.
        close_pools()
        for audio in self.session.audio.decks:
            close=getattr(audio,'close_tempo',None)
            if close:close()
