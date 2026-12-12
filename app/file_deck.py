# SPDX-License-Identifier: MIT
"""Asynchronous virtual-record loading and bounded native-cache publication."""
from array import array
import ctypes as C
import os
import threading
from memory import file_cache_policy
from playlist import Decoder,Playlist,DecodeError,DecodeCancelled,RATE

CAPTURE_LAG=123
CHUNK=RATE*4

class FileStatus(C.Structure):
    _fields_=[(key,C.c_uint64) for key in ('epoch','total','first','end')]+[(key,C.c_double) for key in ('position','last_position')]+[(key,C.c_int) for key in ('mode','loading','capacity')]

class NativeFileSource:
    def __init__(self,audio,cache_frames=None):
        self.audio=audio;self.lib=audio.lib;self.handle=audio.handle
        self.capacity=cache_frames if cache_frames is not None else audio.policy.get('file_frames',file_cache_policy(audio.policy['total_bytes'])['frames'])
        p=C.c_void_p;u=C.c_uint64;i=C.c_int;d=C.c_double
        signatures=(('deck_file_status_size',[],C.c_uint),('deck_file_status',[p,C.POINTER(FileStatus)],None),
            ('deck_file_stage',[i,u],p),('deck_file_discard',[p],None),('deck_file_stage_window',[p,u],i),
            ('deck_file_stage_publish',[p,u,i,p,p],i),('deck_file_adopt',[p,p,i,d,i],u),
            ('deck_file_publish',[p,u,u,i,p,p],i),('deck_file_window',[p,u],u),
            ('deck_file_mode',[p,i],i),('deck_file_seek',[p,d],i),('deck_file_encode',[p,i,p],i),('deck_file_samples_finite',[p,i],i))
        for name,args,result in signatures:
            fn=getattr(self.lib,name);fn.argtypes=args;fn.restype=result
        if self.lib.deck_file_status_size()!=C.sizeof(FileStatus):raise RuntimeError('File source ABI mismatch')
    def status(self):
        s=FileStatus();self.lib.deck_file_status(self.handle,C.byref(s));return s
    def stage(self,total,anchor):
        stage=self.lib.deck_file_stage(self.capacity,total)
        if not stage:raise DecodeError('Cannot allocate the file scratch window')
        if anchor and not self.lib.deck_file_stage_window(stage,anchor):self.discard(stage);raise DecodeError('Invalid file window')
        return stage
    def discard(self,stage):self.lib.deck_file_discard(stage)
    def adopt(self,stage,activate,position,replace):return self.lib.deck_file_adopt(self.handle,stage,int(activate),position,int(replace))
    def mode(self,enabled):return bool(self.lib.deck_file_mode(self.handle,int(enabled)))
    def seek(self,frame):return bool(self.lib.deck_file_seek(self.handle,frame))
    def window(self,anchor):return self.lib.deck_file_window(self.handle,anchor)
    def samples_finite(self,program):
        samples=(C.c_float*len(program)).from_buffer(program)
        return bool(self.lib.deck_file_samples_finite(samples,len(program)))
    def encode(self,program):
        n=len(program)//2;raw=(C.c_float*len(program)).from_buffer(program)
        out=(C.c_float*((n-CAPTURE_LAG)*2))()
        if self.lib.deck_file_encode(raw,n,out)!=n-CAPTURE_LAG:raise DecodeError('Cannot encode this file window')
        return out
    def publish(self,start,raw,groove,*,stage=None,epoch=None,current=lambda:True):
        samples=(C.c_float*len(raw)).from_buffer(raw);count=len(raw)//2
        for offset in range(0,count,512):
            if not current():raise DecodeCancelled('File loading cancelled')
            n=min(512,count-offset);a=C.byref(samples,offset*8);b=C.byref(groove,offset*8)
            ok=self.lib.deck_file_stage_publish(stage,start+offset,n,a,b) if stage else self.lib.deck_file_publish(self.handle,epoch,start+offset,n,a,b)
            if not ok:raise DecodeCancelled('File source changed')

def _background_priority():
    try:os.setpriority(os.PRIO_PROCESS,threading.get_native_id(),10)
    except (AttributeError,OSError):pass

class FileDeck:
    def __init__(self,source,decoder_factory=None):
        self.source=source
        # CDLL releases Python execution during the full-buffer scan. Keeping
        # that scan native avoids competing with UI/input on every sample.
        self.decoder_factory=decoder_factory if decoder_factory is not None else lambda:Decoder(sample_validator=source.samples_finite)
        self.lock=threading.Lock();self.operation=threading.Lock()
        self.stop=threading.Event();self.load_event=threading.Event();self.cache_event=threading.Event()
        self.sequence=0;self.request=None;self.playlist=None;self.selected=0;self.seek_request=None;self.desired=False
        self.phase='EMPTY';self.error='';self.progress=(0,0);self.loading_decoder=None;self.cache_decoder=None
        self.loader=threading.Thread(target=self._load_loop,daemon=True);self.worker=threading.Thread(target=self._cache_loop,daemon=True)
        self.loader.start();self.worker.start()
    def snapshot(self):
        with self.lock:
            playlist=self.playlist;selected=self.selected;phase=self.phase;error=self.error;desired=self.desired;progress=self.progress;request=self.request
            # Adoption publishes native source and playlist metadata while
            # holding this lock; keep the boundary snapshot in that epoch.
            s=self.source.status()
        current=playlist.track_at(s.position) if playlist else 0
        track_start=playlist.starts[current] if playlist else 0
        track_end=playlist.starts[current+1] if playlist and current+1<len(playlist.tracks) else playlist.frames if playlist else 0
        return dict(phase=phase,error=error,desired=desired,progress=progress,requested_paths=request[1] if request else (),paths=playlist.paths if playlist else (),
                    names=playlist.names if playlist else (),selected=selected,
                    current=current,track_start=track_start,track_end=track_end,has_next=bool(playlist and current+1<len(playlist.tracks)),frames=playlist.frames if playlist else 0,
                    position=s.position,last_position=s.last_position,mode=bool(s.mode),loading=bool(s.loading),first=s.first,end=s.end,capacity=s.capacity)
    def load(self,paths,activate=True):
        paths=tuple(str(path) for path in paths)
        if not paths:raise DecodeError('Choose at least one audio file')
        with self.lock:
            self.sequence+=1;self.request=(self.sequence,paths);self.phase='LOADING';self.error='';self.progress=(0,len(paths));self.desired=bool(activate)
            decoder=self.loading_decoder
        if decoder:decoder.cancel()
        self.load_event.set()
    def select(self,delta):
        with self.lock:
            if self.playlist:self.selected=max(0,min(len(self.playlist.tracks)-1,self.selected+int(delta)))
    def seek_selected(self):
        if not self.source.status().mode:return False
        with self.lock:
            if not self.playlist:return False
            self.seek_request=(self.playlist,self.playlist.starts[self.selected]);self.error=''
        self.cache_event.set();return True
    def set_mode(self,enabled):
        with self.operation:
            with self.lock:
                if enabled and self.playlist is None:raise DecodeError('Load a playlist first')
                self.desired=bool(enabled);self.source.mode(self.desired)
        self.cache_event.set()
    def close(self):
        self.stop.set();self.load_event.set();self.cache_event.set()
        with self.lock:decoders=(self.loading_decoder,self.cache_decoder)
        for decoder in decoders:
            if decoder:decoder.cancel()
        self.loader.join();self.worker.join()
    def _current(self,sequence):
        with self.lock:return not self.stop.is_set() and self.sequence==sequence
    def _window(self,playlist,decoder,start,count):
        first=max(0,start-RATE);end=min(playlist.frames,start+count+CAPTURE_LAG)
        program=playlist.read(decoder,first,end-first)
        program.extend(array('f',[0])*max(0,start+count+CAPTURE_LAG-end)*2)
        groove=self.source.encode(program);offset=start-first
        raw=program[offset*2:(offset+count)*2]
        # Return a bounded, aligned copy; the encoder's preroll stays off record.
        encoded=(C.c_float*(count*2)).from_buffer_copy(C.string_at(C.addressof(groove)+offset*8,count*8))
        return raw,encoded
    def _stage(self,playlist,decoder,position,current):
        lead=min(RATE*2,self.source.capacity//4);first=max(0,int(position)-lead)
        count=min(CHUNK,self.source.capacity//2,playlist.frames-first)
        stage=self.source.stage(playlist.frames,first)
        try:
            raw,groove=self._window(playlist,decoder,first,count)
            self.source.publish(first,raw,groove,stage=stage,current=current)
            return stage
        except BaseException:self.source.discard(stage);raise
    def _load_loop(self):
        _background_priority();handled=-1
        while not self.stop.is_set():
            self.load_event.wait();self.load_event.clear()
            if self.stop.is_set():break
            with self.lock:
                request=self.request
                if request is None:continue
                sequence,paths=request
                if sequence==handled:continue
                handled=sequence;decoder=self.decoder_factory();self.loading_decoder=decoder
            stage=None
            try:
                tracks=[]
                for path in paths:
                    if not self._current(sequence):raise DecodeCancelled('File loading cancelled')
                    tracks.append(decoder.probe(path))
                    with self.lock:
                        if self.sequence==sequence:self.progress=(len(tracks),len(paths))
                playlist=Playlist(tracks);stage=self._stage(playlist,decoder,0,lambda:self._current(sequence))
                while self._current(sequence):
                    with self.operation:
                        with self.lock:
                            if self.stop.is_set() or self.sequence!=sequence:break
                            epoch=self.source.adopt(stage,self.desired,0,True)
                            if epoch:
                                stage=None;self.playlist=playlist;self.selected=0;self.phase='READY';self.error='';self.seek_request=None
                                self.cache_event.set();break
                    self.stop.wait(.02)
            except DecodeCancelled:pass
            except (OSError,ValueError,RuntimeError) as err:
                if self._current(sequence):
                    with self.lock:self.phase='ERROR';self.error=str(err)
            finally:
                if stage:self.source.discard(stage)
                decoder.cancel()
                with self.lock:
                    if self.loading_decoder is decoder:self.loading_decoder=None
    def _cache_loop(self):
        _background_priority();decoder=self.decoder_factory()
        with self.lock:self.cache_decoder=decoder
        try:
            while not self.stop.is_set():
                with self.lock:playlist=self.playlist;seek=self.seek_request
                if not playlist:self.cache_event.wait(.1);self.cache_event.clear();continue
                try:
                    current=lambda:not self.stop.is_set() and self.playlist is playlist
                    if seek and seek[0] is playlist:
                        self._seek(playlist,decoder,seek,current);continue
                    s=self.source.status()
                    with self.lock:desired=self.desired
                    if desired!=bool(s.mode):
                        with self.operation:
                            with self.lock:
                                if self.playlist is playlist and not self.stop.is_set():self.source.mode(self.desired)
                        s=self.source.status()
                    head=max(0,min(playlist.frames-1,int(s.position)))
                    if head<s.first or head>=s.end:
                        anchor=max(0,head-min(RATE*2,self.source.capacity//4))
                        with self.operation:
                            if current():self.source.window(anchor)
                        s=self.source.status()
                    capacity=self.source.capacity;retained=s.end-s.first
                    if retained<capacity:
                        wanted_first=max(0,min(head-capacity//2,playlist.frames-capacity))
                        wanted_end=min(playlist.frames,wanted_first+capacity);space=capacity-retained
                        if s.end<wanted_end:start=s.end;count=min(CHUNK,space,wanted_end-s.end)
                        elif s.first>wanted_first:count=min(CHUNK,space,s.first-wanted_first);start=s.first-count
                        else:self.cache_event.wait(.05);self.cache_event.clear();continue
                    else:
                        margin=min(capacity//4,RATE*16);step=min(CHUNK,capacity//4)
                        if head<s.first+margin and s.first>0:count=min(step,s.first);start=s.first-count
                        elif head>s.end-margin and s.end<playlist.frames:start=s.end;count=min(step,playlist.frames-s.end)
                        else:self.cache_event.wait(.05);self.cache_event.clear();continue
                    if count<=0:self.stop.wait(.02);continue
                    raw,groove=self._window(playlist,decoder,start,count)
                    with self.operation:
                        if current():self.source.publish(start,raw,groove,epoch=s.epoch,current=current)
                except DecodeCancelled:continue
                except (OSError,ValueError,RuntimeError) as err:
                    with self.lock:
                        if self.playlist is playlist:self.error=str(err)
                    self.cache_event.wait(.25);self.cache_event.clear()
        finally:
            decoder.cancel()
            with self.lock:self.cache_decoder=None
    def _seek(self,playlist,decoder,request,current):
        target=request[1];s=self.source.status()
        with self.lock:desired=self.desired
        if not desired:
            with self.lock:
                if self.seek_request is request:self.seek_request=None
            return
        if s.first<=target and target+256<s.end:
            with self.operation:
                if current() and self.source.seek(target):
                    with self.lock:
                        if self.seek_request is request:self.seek_request=None
            self.stop.wait(.02)
            return
        stage=self._stage(playlist,decoder,target,current)
        try:
            while current():
                with self.operation:
                    with self.lock:latest=self.seek_request is request;active=self.desired
                    if not latest:break
                    if self.source.adopt(stage,active,target,False):
                        stage=None
                        with self.lock:
                            if self.seek_request is request:self.seek_request=None
                        break
                self.stop.wait(.02)
        finally:
            if stage:self.source.discard(stage)
