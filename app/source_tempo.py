# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Source tempo, independent of scratched output and instantaneous transport speed."""
from collections import OrderedDict
import json
import math
import os
from pathlib import Path
import threading
import time
from tempo_lock import TempoLock
from tempo_analysis import ANALYZER_VERSION,TrackEvidence
from playlist import Decoder,RATE,MAX_READ
from state_writer import atomic_json

class SourceBeatCounters:
    def __init__(self,session,*,decoder_factory=Decoder,autostart=True,clock=time.monotonic,analysis_cpu=None,budget=None):
        self.budget=budget
        if budget is not None:
            for deck in session.audio.decks:deck.analysis_budget=budget
        self.analysis_cpu=analysis_cpu
        self.session=session;self.decoder_factory=decoder_factory;self.cache=OrderedDict();self.clock=clock;self.trackers=[TempoLock(),TempoLock()];self.capture_progress=[None,None];self.capture_stalled=[False,False];self.capture_routes=[None,None];self.tracking=()
        self.values=((None,0),(None,0));self.model_status=[];self.stop=threading.Event();self.lock=threading.Lock();self.decoders={}
        self.jobs={};self.partial={};self.active={};self.wake=threading.Event();self.file_workers=[]
        root=getattr(session,'root',None)
        self.cache_path=Path(root)/'tempo-cache.json' if root is not None else None
        self.load_cache()
        if autostart:
            for index in range(2):
                thread=threading.Thread(target=self.run_files,args=(index,),daemon=True)
                self.file_workers.append(thread);thread.start()
        self.worker=threading.Thread(target=self.run,daemon=True) if autostart else None
        if self.worker:self.worker.start()
    @staticmethod
    def speed(controller):return controller.values['rpm']/(100/3)*(1+controller.values['pitch'])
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
        try:
            atomic_json(self.cache_path,dict(format=1,analyzer=ANALYZER_VERSION,
                entries=[[key[0],key[1],key[2],*value] for key,value in self.cache.items()]))
        except (OSError,ValueError):pass
    def remember(self,key,result):
        if not self.stop.is_set():
            self.cache[key]=result
            while len(self.cache)>32:self.cache.popitem(last=False)
            # Only completed analyses reach this point. Provisional regional
            # estimates and transient/cancelled jobs never survive a restart.
            # Called on analysis workers, outside rendering and audio callbacks.
            self.save_cache()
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
    def wait_for_budget(self,index,key):
        while self.budget is not None and not self.budget.available():
            if self.stop.wait(.05) or self.cancelled(index,key):return False
        return not self.cancelled(index,key)
    def analyze_file(self,index,key,track,looped):
        decoder=self.decoder_factory(sample_validator=self.session.files[index].source.samples_finite)
        if isinstance(decoder,Decoder):decoder.decoder_nice=15
        with self.lock:
            if self.cancelled(index,key):decoder.cancel();return None,0
            self.decoders[index]=decoder;self.active[index]=key
        try:
            evidence=TrackEvidence();processed=0;last=0
            with self.session.audio.decks[index].tempo_analyzer() as analyzer:
                if getattr(analyzer,'model',None) is not None:
                    analyzer.model.cancelled=lambda:self.cancelled(index,key)
                while processed<track.frames:
                    if not self.wait_for_budget(index,key):return None,0
                    count=min(MAX_READ,track.frames-processed)
                    samples=decoder.read(track,processed,count)
                    if len(samples)!=count*2:raise ValueError('Short tempo decoder read')
                    # Repeat a short, explicitly looped source, keeping each
                    # native push inside the bounded read/analysis contract.
                    if looped and track.frames<RATE*16:
                        if processed==0:loop_samples=samples
                        else:loop_samples.extend(samples)
                    if not self.wait_for_budget(index,key):return None,0
                    analyzer.push(samples);processed+=count
                    if processed-last>=RATE*16 or processed==track.frames:
                        if looped and track.frames and track.frames<RATE*16:
                            remaining=RATE*16-track.frames
                            while remaining:
                                if not self.wait_for_budget(index,key):return None,0
                                n=min(remaining,track.frames,MAX_READ)
                                analyzer.push(loop_samples[:n*2]);remaining-=n
                        if not self.wait_for_budget(index,key):return None,0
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
            self.wake.wait(.5);self.wake.clear()
            with self.lock:
                job=self.jobs.pop(index,None)
                cached=job and job[0] in self.cache
            if job and not cached:
                key,track,looped=job
                while not self.cancelled(index,key) and not self.output_ready():
                    if self.stop.wait(.05):return
                if self.wait_for_budget(index,key):self.analyze_file(index,key,track,looped)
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
        if self.budget is not None and not self.budget.available():
            # No capture, FFT, snapshot or inference admission under pressure.
            # Age the last estimate normally without accumulating stale votes.
            key=self.trackers[index].key
            if key is None:return None,0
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
        self.prepare_worker()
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
