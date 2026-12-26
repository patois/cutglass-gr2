# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Two independent deck interfaces borrowing one native audio session.

Close file/beat workers before closing this owner. Allocation opens no PCM
streams; call start only after settings and display assets are prepared.
"""
import ctypes as C
import math
import os
import threading
from pathlib import Path
from audio import Audio,Status
from memory import dual_deck_policy

SOURCES=('analog','usb','other')
INPUT_CHOICES=(*SOURCES,'file')

class Routes(C.Structure):
    _fields_=[('capture',C.c_int*2),('file',C.c_int*2)]

class StreamStatus(C.Structure):
    _fields_=[(key,C.c_uint64) for key in ('frames','xruns','recoveries')]+[(key,C.c_int) for key in ('active','valid','buffer','period','avail','delay','error','scheduler_policy','scheduler_priority','scheduler_error')]

class SessionStatus(C.Structure):
    _fields_=[('stream',StreamStatus*3)]+[(key,C.c_uint64) for key in ('rendered','played','clipped','limited')]+[(key,C.c_double) for key in ('mix','gain','deck1_gain','deck2_gain','hf_gain')]+[(key,C.c_int) for key in ('clipping','limiting','started')]

class SessionTiming(C.Structure):
    _fields_=[(key,C.c_uint64) for key in ('blocks','wall_ns','cpu_ns','lock_ns','max_wall_ns','max_cpu_ns','max_lock_ns','max_write_gap_ns',
        'last_wall_ns','last_cpu_ns','last_lock_ns','last_write_gap_ns','xrun_wall_ns','xrun_cpu_ns','xrun_lock_ns','xrun_write_gap_ns','xrun_at_ns','helper_enabled','helper_blocks','helper_cpu_ns')]

class CueStatus(C.Structure):
    _fields_=[(key,C.c_uint64) for key in ('frames','xruns','drops','starves')]+[(key,C.c_double) for key in ('queued','ratio','gain')]+[(key,C.c_int) for key in ('active','error','buffer','period','delay','valid','profile','target','requested_us','block_frames','scheduler_error')]

class DualAudio:
    def __init__(self,output_latency_us=None,*,total_bytes=None,library=None):
        if type(output_latency_us) is int and 6000<=output_latency_us<=40000:os.environ['GR2_OUTPUT_LATENCY_US']=str(output_latency_us)
        self.policy=dual_deck_policy(total_bytes);self.lock=threading.RLock()
        p=self.policy
        self.deck_policy=dict(total_bytes=p['total_bytes'],tier_gib=p['tier_gib'],frames=p['history_frames_per_deck'],
            seconds=p['history_seconds_per_deck'],buffer_bytes=p['total_history_bytes']//2,
            raw_buffer_bytes=p['total_history_bytes']//4,file_frames=p['file_frames_per_deck'])
        self.lib=C.CDLL(str(library or Path(__file__).with_name('libcutglass.so')))
        ptr=C.c_void_p;i=C.c_int;d=C.c_double
        for name,args,result in (
            ('session_cue_profile',[ptr,i],i),('session_cue_config',[ptr,C.c_char_p,i,d],i),('session_cue_status',[ptr,C.POINTER(CueStatus)],None),('session_cue_status_size',[],C.c_uint),
            ('session_open_performance',[i,C.c_char_p,C.c_char_p],ptr),('session_close',[ptr],None),('session_start',[ptr],i),('session_diagnostics',[ptr,i],None),
            ('session_deck',[ptr,i],ptr),('session_capture_source',[ptr,i,i],i),('session_route',[ptr,i,i,i],i),
            ('session_capture_source_flags',[ptr,i,i,i],i),
            ('session_restore',[ptr,C.POINTER(Routes)],i),('session_routes',[ptr,C.POINTER(Routes)],i),
            ('session_hf_limiter',[ptr,i],None),('session_eq',[ptr,i,i,d],None),('session_mix',[ptr,d,i,d],None),('session_status_size',[],C.c_uint),
            ('session_timing_size',[],C.c_uint),('session_timing',[ptr,C.POINTER(SessionTiming)],None),
            ('session_frame_states',[ptr,C.POINTER(SessionStatus),C.POINTER(Routes),C.POINTER(Status),C.POINTER(Status)],None),
            ('session_status',[ptr,C.POINTER(SessionStatus)],None),('session_error',[ptr,i,ptr,i],None)):
            fn=getattr(self.lib,name);fn.argtypes=args;fn.restype=result
        self._try_frame=C.PYFUNCTYPE(i,*self.lib.session_frame_states.argtypes)(
            ('session_try_frame_states',self.lib))
        if self.lib.session_cue_status_size()!=C.sizeof(CueStatus):raise RuntimeError('Cue status ABI mismatch')
        if self.lib.session_status_size()!=C.sizeof(SessionStatus):raise RuntimeError('Session status ABI mismatch')
        if self.lib.session_timing_size()!=C.sizeof(SessionTiming):raise RuntimeError('Session timing ABI mismatch')
        self.handle=self.lib.session_open_performance(p['history_frames_per_deck'],Audio.device('analog'),Audio.device('usb'))
        if not self.handle:raise RuntimeError('Cannot allocate the two-deck session or load audio support')
        self.mix=0.;self.sharp=False;self.lag=1.;self.decks=()
        try:self.decks=(Audio('analog',_session=self,_deck=0),Audio('usb',_session=self,_deck=1))
        except BaseException:self.close();raise
    def set_diagnostics(self,enabled):
        self.lib.session_diagnostics(self.handle,int(enabled))
    def set_cue_profile(self,profile):
        if not self.lib.session_cue_profile(self.handle,profile):raise ValueError('Invalid headphone buffering profile')
    def set_cue(self,device,source,gain):
        if not self.lib.session_cue_config(self.handle,device.encode(),source,gain):raise ValueError('Invalid headphone route')
    def cue_status(self):
        value=CueStatus();self.lib.session_cue_status(self.handle,C.byref(value))
        return {key:getattr(value,key) for key,_ in value._fields_}
    def start(self):
        if not self.lib.session_start(self.handle):raise RuntimeError('Cannot start the shared audio workers')
    def close(self):
        with self.lock:
            if self.handle:
                for deck in self.decks:deck.close()
                self.lib.session_close(self.handle);self.handle=None
    def status(self):
        value=SessionStatus();self.lib.session_status(self.handle,C.byref(value));return value
    def frame_states(self,sampled=None):
        shared=SessionStatus();routes=Routes()
        if sampled is None:
            left,right=Status(),Status()
            args=(self.handle,C.byref(shared),C.byref(routes),C.byref(left),C.byref(right))
        else:
            left,right=sampled
            args=(self.handle,C.byref(shared),C.byref(routes),None,None)
        # Release the interpreter before waiting on any busy audio lock.
        if not self._try_frame(*args):self.lib.session_frame_states(*args)
        self.decorate_status(left,0,shared=shared,routes=routes)
        self.decorate_status(right,1,shared=shared,routes=routes)
        return left,right
    def timing(self):
        value=SessionTiming();self.lib.session_timing(self.handle,C.byref(value))
        return {key:getattr(value,key) for key,_ in value._fields_}
    def routes(self):
        value=Routes();self.lib.session_routes(self.handle,C.byref(value));return value
    def capture(self,index,source,jump_live=False):
        if type(index) is not int or index not in (0,1) or source not in SOURCES:raise ValueError('Invalid deck input')
        with self.lock:
            if not self.lib.session_capture_source_flags(self.handle,index,SOURCES.index(source),bool(jump_live)):
                raise ValueError('Both LIVE decks cannot record each other')
            self.decks[index].source=source
    def restore_routes(self,sources,files):
        if len(sources)!=2 or len(files)!=2 or any(source not in SOURCES for source in sources) or any(type(v) is not bool for v in files):raise ValueError('Invalid deck routes')
        value=Routes((C.c_int*2)(*(SOURCES.index(s) for s in sources)),(C.c_int*2)(*files))
        with self.lock:
            if not self.lib.session_restore(self.handle,C.byref(value)):raise ValueError('Unsafe or unavailable deck routes')
            for deck,source in zip(self.decks,sources):deck.source=source
    def set_hf_limiter(self,value):
        if math.isfinite(value):self.lib.session_hf_limiter(self.handle,int(bool(value)))
    def set_eq_key(self,index,key,value):
        if math.isfinite(value):self.lib.session_eq(self.handle,index,key-32,value)
    def set_mix_key(self,key,value):
        if not math.isfinite(value):return
        with self.lock:
            if key==19:self.mix=max(0.,min(1.,value))
            elif key==23:self.sharp=int(value) if value in (0,1,2,3) else 0
            elif key==24:self.lag=max(0.,min(5.,value))
            else:raise ValueError('Invalid shared mixer parameter')
            self.lib.session_mix(self.handle,self.mix,self.sharp,self.lag)
    def decorate_status(self,state,index,*,shared=None,routes=None):
        if shared is None:shared=self.status()
        if routes is None:routes=self.routes()
        source=routes.capture[index]
        capture=shared.stream[1+source] if source<2 else None;output=shared.stream[0]
        state.mix=shared.mix;state.fader_live=shared.deck1_gain;state.fader_vinyl=shared.deck2_gain
        state.fader_curve=self.sharp;state.fader_lag=self.lag
        state.clipped=shared.clipped;state.clipping=shared.clipping;state.limited=shared.limited;state.limiting=shared.limiting
        state.hf_reduction_db=-20*math.log10(max(shared.hf_gain,1e-12))
        state.reduction_db=-20*math.log10(max(shared.gain,1e-12))
        state.xruns=output.xruns+(capture.xruns if capture is not None else 0)
        state.recording=(capture.active if capture is not None else output.active)
        # The two status structures have different field names. Keep the
        # per-frame mapping explicit and clear stale capture data on OTHER.
        state.output_buffer_frames=output.buffer
        state.output_period_frames=output.period
        state.output_avail_frames=output.avail
        state.output_delay_frames=output.delay
        state.output_delay_valid=output.valid
        if capture is None:
            state.capture_buffer_frames=state.capture_period_frames=0
            state.capture_avail_frames=state.capture_delay_frames=state.capture_delay_valid=0
        else:
            state.capture_buffer_frames=capture.buffer
            state.capture_period_frames=capture.period
            state.capture_avail_frames=capture.avail
            state.capture_delay_frames=capture.delay
            state.capture_delay_valid=capture.valid
        if not output.error and (capture is None or not capture.error):return
        error=C.create_string_buffer(256)
        if output.error:self.lib.session_error(self.handle,0,error,len(error))
        elif capture is not None and capture.error:self.lib.session_error(self.handle,source+1,error,len(error))
        if error.value:state.error=error.value
