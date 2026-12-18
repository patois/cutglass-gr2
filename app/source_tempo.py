# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Source tempo, independent of scratched output and instantaneous transport speed."""
from collections import OrderedDict
import os
import threading
import time
from tempo_lock import TempoLock
from tempo_analysis import ANALYZER_VERSION,TrackEvidence
from playlist import Decoder,RATE,MAX_READ

class SourceBeatCounters:
    def __init__(self,session,*,decoder_factory=Decoder,autostart=True,clock=time.monotonic):
        self.session=session;self.decoder_factory=decoder_factory;self.cache=OrderedDict();self.clock=clock;self.trackers=[TempoLock(),TempoLock()];self.capture_progress=[None,None];self.capture_stalled=[False,False];self.capture_routes=[None,None];self.tracking=()
        self.values=((None,0),(None,0));self.model_status=[];self.stop=threading.Event();self.lock=threading.Lock();self.decoders={}
        self.jobs={};self.partial={};self.active={};self.wake=threading.Event();self.file_workers=[]
        if autostart:
            for index in range(2):
                thread=threading.Thread(target=self.run_files,args=(index,),daemon=True)
                self.file_workers.append(thread);thread.start()
        self.worker=threading.Thread(target=self.run,daemon=True) if autostart else None
        if self.worker:self.worker.start()
    @staticmethod
    def speed(controller):return controller.values['rpm']/(100/3)*(1+controller.values['pitch'])
    def remember(self,key,result):
        if not self.stop.is_set():
            self.cache[key]=result
            while len(self.cache)>32:self.cache.popitem(last=False)
        return result
    @staticmethod
    def file_key(track,looped):return (str(track.path),track.fingerprint,looped,ANALYZER_VERSION)
    def current_file(self,index,key):
        mode,track,looped=self.session.files[index].tempo_track()
        return bool(mode and track is not None and self.file_key(track,looped)==key)
    def cancelled(self,index,key):return self.stop.is_set() or not self.session.router.current.beats or not self.current_file(index,key)
    def file_tempo(self,index,track,looped):
        key=self.file_key(track,looped)
        with self.lock:
            if key in self.cache:self.cache.move_to_end(key);return self.cache[key]
            if self.file_workers:
                if self.active.get(index)!=key:self.jobs[index]=(key,track,looped);self.wake.set()
                return self.partial.get(key,(None,0))
        return self.analyze_file(index,key,track,looped)
    def analyze_file(self,index,key,track,looped):
        decoder=self.decoder_factory(sample_validator=self.session.files[index].source.samples_finite)
        with self.lock:
            if self.cancelled(index,key):decoder.cancel();return None,0
            self.decoders[index]=decoder;self.active[index]=key
        try:
            evidence=TrackEvidence();processed=0;last=0
            with self.session.audio.decks[index].tempo_analyzer() as analyzer:
                while processed<track.frames:
                    if self.cancelled(index,key):return None,0
                    count=min(MAX_READ,track.frames-processed)
                    samples=decoder.read(track,processed,count)
                    if len(samples)!=count*2:raise ValueError('Short tempo decoder read')
                    # Repeat a short, explicitly looped source, keeping each
                    # native push inside the bounded read/analysis contract.
                    if looped and track.frames<RATE*16:
                        if processed==0:loop_samples=samples
                        else:loop_samples.extend(samples)
                    analyzer.push(samples);processed+=count
                    if processed-last>=RATE*16 or processed==track.frames:
                        if looped and track.frames and track.frames<RATE*16:
                            remaining=RATE*16-track.frames
                            while remaining:
                                if self.cancelled(index,key):return None,0
                                n=min(remaining,track.frames,MAX_READ)
                                analyzer.push(loop_samples[:n*2]);remaining-=n
                        if self.cancelled(index,key):return None,0
                        result=analyzer.result()
                        if self.cancelled(index,key):return None,0
                        evidence.add(result);last=processed
                        with self.lock:self.partial[key]=evidence.result()
                    # Yield between decoder chunks without delaying LIVE work.
                    if self.file_workers and self.stop.wait(.005):return None,0
            if self.cancelled(index,key):return None,0
            with self.lock:return self.remember(key,evidence.result())
        except (OSError,ValueError,RuntimeError):
            # Cancellation/transient decoder errors must not poison the cache.
            return None,0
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
    def run_files(self,index):
        try:os.setpriority(os.PRIO_PROCESS,threading.get_native_id(),15)
        except (AttributeError,OSError):pass
        while not self.stop.is_set():
            self.wake.wait(.5);self.wake.clear()
            with self.lock:
                job=self.jobs.pop(index,None)
                cached=job and job[0] in self.cache
            if job and not cached:
                key,track,looped=job
                while not self.cancelled(index,key) and not self.output_ready():
                    if self.stop.wait(.05):return
                if not self.cancelled(index,key):self.analyze_file(index,key,track,looped)
    def base(self,index,visited=()):
        if index in visited:return None,0
        file=self.session.files[index];mode,track,looped=file.tempo_track()
        if mode:
            self.trackers[index].reset()
            self.capture_stalled[index]=False
            close=getattr(self.session.audio.decks[index],'close_tempo',None)
            if close:close()
            if track is None:return None,0
            result=self.file_tempo(index,track,looped)
            latest_mode,latest,latest_loop=file.tempo_track()
            if not latest_mode or latest is None or (latest.path,latest.fingerprint,latest_loop)!=(track.path,track.fingerprint,looped):return None,0
            return result
        if self.session.audio.decks[index].source=='other':
            self.trackers[index].reset()
            self.capture_stalled[index]=False
            close=getattr(self.session.audio.decks[index],'close_tempo',None)
            if close:close()
            value,confidence=self.base(1-index,(*visited,index))
            return (value*self.speed(self.session.controllers[1-index]) if value else None),confidence
        audio=self.session.audio.decks[index];now=self.clock()
        if self.capture_routes[index]!=audio.source:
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
        value,confidence=audio.tempo(False)
        evidence=getattr(audio,'tempo_evidence',None)
        key=('live',index,audio.source,getattr(audio,'tempo_epoch',None))
        if evidence is not None:return self.trackers[index].observe(evidence,now,key)
        return self.trackers[index].update(value,confidence,now,key)
    def sample(self):
        if not self.session.router.current.beats:
            for tracker in self.trackers:tracker.reset()
            from tempo_model import close_pools
            close_pools()
            for audio in self.session.audio.decks:
                close=getattr(audio,'close_tempo',None)
                if close:close()
            self.capture_stalled=[False,False]
            self.values=((None,0),(None,0));self.tracking=();self.model_status=[];return self.values
        values=[]
        for index,c in enumerate(self.session.controllers):
            value,confidence=self.base(index)
            values.append((value*self.speed(c) if value else None,confidence))
        from tempo_model import pool_status
        self.model_status=pool_status()
        self.values=tuple(values);self.tracking=tuple(dict(locked=t.locked,bpm=t.value,confidence=t.confidence) for t in self.trackers);return self.values
    def run(self):
        try:os.setpriority(os.PRIO_PROCESS,threading.get_native_id(),10)
        except (AttributeError,OSError):pass
        while not self.stop.is_set():
            self.sample();self.stop.wait(.5)
    def close(self):
        self.stop.set()
        from tempo_model import close_pools
        close_pools()
        with self.lock:
            for decoder in self.decoders.values():decoder.cancel()
        self.wake.set()
        if self.worker:self.worker.join()
        for thread in self.file_workers:thread.join()
        # A worker entering analysis during the first shutdown may have
        # registered a pool late. No producers remain after these joins.
        close_pools()
        for audio in self.session.audio.decks:
            close=getattr(audio,'close_tempo',None)
            if close:close()
