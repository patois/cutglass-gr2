# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Source tempo, independent of scratched output and instantaneous transport speed."""
from collections import OrderedDict
import os
import threading
import time
from tempo_lock import TempoLock,consensus
from playlist import Decoder,RATE,MAX_READ

class SourceBeatCounters:
    def __init__(self,session,*,decoder_factory=Decoder,autostart=True,clock=time.monotonic):
        self.session=session;self.decoder_factory=decoder_factory;self.cache=OrderedDict();self.clock=clock;self.trackers=[TempoLock(),TempoLock()];self.capture_progress=[None,None];self.tracking=()
        self.values=((None,0),(None,0));self.stop=threading.Event();self.lock=threading.Lock();self.decoder=None
        self.worker=threading.Thread(target=self.run,daemon=True) if autostart else None
        if self.worker:self.worker.start()
    @staticmethod
    def speed(controller):return controller.values['rpm']/(100/3)*(1+controller.values['pitch'])
    def remember(self,key,result):
        if not self.stop.is_set():
            self.cache[key]=result
            while len(self.cache)>32:self.cache.popitem(last=False)
        return result
    def file_tempo(self,index,track,looped):
        key=(str(track.path),track.fingerprint,looped)
        if key in self.cache:self.cache.move_to_end(key);return self.cache[key]
        decoder=self.decoder_factory(sample_validator=self.session.files[index].source.samples_finite)
        with self.lock:
            if self.stop.is_set():decoder.cancel();return None,0
            self.decoder=decoder
        try:
            count=min(track.frames,RATE*16)
            starts=(0,) if track.frames<=count else (0,(track.frames-count)//2,track.frames-count)
            results=[]
            for start in starts:
                if self.stop.is_set():return None,0
                # Preserve the decoder's bounded eight-second read contract.
                first=min(count,MAX_READ)
                samples=decoder.read(track,start,first)
                if count>first:
                    if self.stop.is_set():return None,0
                    samples.extend(decoder.read(track,start+first,count-first))
                if looped and count and count<RATE*16:
                    samples=(samples*((RATE*16+count-1)//count))[:RATE*16*2]
                results.append(self.session.audio.decks[index].estimate_tempo(samples))
            result=consensus(results)
            return self.remember(key,result)
        except (OSError,ValueError,RuntimeError):return self.remember(key,(None,0))
        finally:
            decoder.cancel()
            with self.lock:
                if self.decoder is decoder:self.decoder=None
    def base(self,index,visited=()):
        if index in visited:return None,0
        file=self.session.files[index];mode,track,looped=file.tempo_track()
        if mode:
            self.trackers[index].reset()
            if track is None:return None,0
            result=self.file_tempo(index,track,looped)
            latest_mode,latest,latest_loop=file.tempo_track()
            if not latest_mode or latest is None or (latest.path,latest.fingerprint,latest_loop)!=(track.path,track.fingerprint,looped):return None,0
            return result
        if self.session.audio.decks[index].source=='other':
            self.trackers[index].reset()
            value,confidence=self.base(1-index,(*visited,index))
            return (value*self.speed(self.session.controllers[1-index]) if value else None),confidence
        audio=self.session.audio.decks[index];now=self.clock()
        value,confidence=audio.tempo(False)
        status=getattr(audio,'status',None)
        if status is not None:
            count=status().captured;previous=self.capture_progress[index]
            if previous is None or previous[0]!=count:self.capture_progress[index]=(count,now)
            elif now-previous[1]>1.5:value,confidence=None,0.
        return self.trackers[index].update(value,confidence,now,('live',index,audio.source))
    def sample(self):
        if not self.session.router.current.beats:
            for tracker in self.trackers:tracker.reset()
            self.values=((None,0),(None,0));self.tracking=();return self.values
        values=[]
        for index,c in enumerate(self.session.controllers):
            value,confidence=self.base(index)
            values.append((value*self.speed(c) if value else None,confidence))
        self.values=tuple(values);self.tracking=tuple(dict(locked=t.locked,bpm=t.value,confidence=t.confidence) for t in self.trackers);return self.values
    def run(self):
        try:os.setpriority(os.PRIO_PROCESS,threading.get_native_id(),10)
        except (AttributeError,OSError):pass
        while not self.stop.is_set():
            self.sample();self.stop.wait(.5)
    def close(self):
        self.stop.set()
        with self.lock:
            if self.decoder:self.decoder.cancel()
        if self.worker:self.worker.join()
