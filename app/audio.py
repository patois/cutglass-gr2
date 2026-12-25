# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
import os
import math
import time
import ctypes as C
from collections import namedtuple
from pathlib import Path
from memory import history_policy
from scratch_markers import MARKER_STYLES

PanelState=namedtuple('PanelState','playing cue_valid')
PANEL_STATES=tuple(PanelState(bool(i&1),bool(i&2)) for i in range(4))

class Status(C.Structure):
    _fields_=[(k,C.c_double) for k in ('position','velocity','seconds','rotation','motor_velocity','capacity_seconds','lag_seconds','platter_rotation','live_lag_seconds','live_rate','mix','reduction_db','phono_wet','touch_sigma','fader_live','fader_vinyl','fader_lag','nudge_pressure','nudge_load','push_pressure','scratch_prediction_offset')]+[(k,C.c_uint64) for k in ('captured','played','xruns','clipped','limited','trajectory_replans','trajectory_resumes','tracked_nodes','tracking_replans','tracking_failures','terminal_brakes','flat_holds','motion_extensions','motion_added_frames','motion_max_extension')]+[(k,C.c_int) for k in ('recording','playing','held','boundary','cue_valid','clipping','limiting','tracking_enabled','tracking_active','fader_curve','platter_held','scratch_prediction_enabled','scratch_prediction_active','hand_follow_enabled','hand_follow_active','interpolation_previous','interpolation_active_previous','output_buffer_frames','output_period_frames','capture_buffer_frames','capture_period_frames','output_delay_frames','capture_delay_frames','output_avail_frames','capture_avail_frames','output_delay_valid','capture_delay_valid','output_latency_us')]+[('error',C.c_char*256),('live_requested_rate',C.c_double),('live_effective_rate',C.c_double),('live_guard_enabled',C.c_int),('live_guard_active',C.c_int)]

class WaveInfo(C.Structure):
    _fields_=[(key,C.c_double) for key in ('oldest','written','live_head','vinyl_head','cue_position')]+[('file_epoch',C.c_uint64),('cue_valid',C.c_int),('file_mode',C.c_int)]

class DiagnosticFrame(C.Structure):
    _fields_=[('position',C.c_double)]+[(k,C.c_float) for k in ('velocity','gain','raw_left','raw_right')]+[('left',C.c_int16),('right',C.c_int16),('reserved',C.c_uint32)]

class SourceTransition(C.Structure):
    _fields_=[('id',C.c_uint64),('old',DiagnosticFrame*64)]

def input_motion_functions(library):
    # These bounded enqueue calls never call Python. Retain the GIL so input
    # does not yield to rendering between submitting consecutive source nodes.
    motion=C.PYFUNCTYPE(None,C.c_void_p,*([C.c_double]*6))
    platter=C.PYFUNCTYPE(None,C.c_void_p,*([C.c_double]*3))
    return motion(('deck_stream_motion_delivery',library)),platter(('deck_platter_drag',library))

def scope_geometry_functions(library):
    # Pure UI geometry over at most 258 bars, with no locks or I/O. Avoid a
    # worker handoff here. Peak extraction and SDL still release the GIL.
    draw=C.PYFUNCTYPE(C.c_int,C.c_void_p,*([C.c_int]*4),C.c_double,
                      *([C.c_int]*4),C.c_void_p,C.c_int)
    standard=draw(('deck_scope_grid',library))
    if not hasattr(library,'deck_scope_grid_software'):return standard,standard
    return standard,draw(('deck_scope_grid_software',library))

class Audio:
    def __init__(self,source='analog',output_latency_us=None,file_pending=False,*,_session=None,_deck=0):
        if type(output_latency_us) is int and 6000<=output_latency_us<=40000:os.environ['GR2_OUTPUT_LATENCY_US']=str(output_latency_us)
        self.source=source;self.owner=_session;self.deck_index=_deck
        self.policy=dict(_session.deck_policy) if _session else history_policy()
        self._scope_rects=(C.c_int32*2048)()
        self.lib=_session.lib if _session else C.CDLL(str(Path(__file__).with_name('libcutglass.so')))
        for name,args,result in [('deck_status_size',[],C.c_uint),('deck_scope_points_vertical',[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_double,C.c_int,C.c_int,C.c_void_p],None),('deck_scope_points',[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_double,C.c_int,C.c_int,C.c_void_p],None),('deck_metal',[C.c_void_p,C.c_int,C.c_int],None),('deck_artwork',[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_double,C.c_double,C.c_double,C.c_double,C.c_double],None),('deck_vinyl',[C.c_void_p,C.c_int,C.c_double],None),('deck_label',[C.c_void_p,C.c_int],None),('deck_label_style',[C.c_void_p,C.c_int,C.c_int],None),('deck_tempo',[C.c_void_p,C.c_int,C.POINTER(C.c_double)],C.c_double),('deck_waveforms',[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.POINTER(WaveInfo)],C.c_int),('deck_beat_features',[C.c_void_p,C.c_int,C.c_void_p,C.c_int],C.c_int),('deck_diagnostic_frame_size',[],C.c_uint),('deck_diagnostics',[C.c_void_p,C.c_void_p,C.c_int],C.c_int),('deck_diagnostics_range',[C.c_void_p,C.c_void_p,C.c_int,C.POINTER(C.c_uint64)],C.c_int),('deck_playback_history',[C.c_void_p,C.c_void_p],None),('deck_platter_drag',[C.c_void_p]+[C.c_double]*3,None),('deck_stream_drag',[C.c_void_p,C.c_double,C.c_double,C.c_double],None),('deck_stream_motion',[C.c_void_p]+[C.c_double]*5,None),('deck_stream_motion_delivery',[C.c_void_p]+[C.c_double]*6,None),('deck_source',[C.c_void_p,C.c_char_p],None),('deck_snapshot',[C.c_void_p,C.c_void_p,C.c_int],C.c_int),('deck_open_flags',[C.c_char_p,C.c_int,C.c_int],C.c_void_p),('deck_close',[C.c_void_p],None),('deck_set',[C.c_void_p,C.c_int,C.c_double],None),('deck_status',[C.c_void_p,C.POINTER(Status),C.c_void_p],None)]:
            fn=getattr(self.lib,name);fn.argtypes=args;fn.restype=result
        self.mono_waveforms_ready=hasattr(self.lib,'deck_waveform_mono') and hasattr(self.lib,'deck_scope_mono')
        if self.mono_waveforms_ready:
            self.lib.deck_waveform_mono.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.POINTER(WaveInfo)];self.lib.deck_waveform_mono.restype=C.c_int
            self.lib.deck_scope_mono.argtypes=[C.c_void_p]+[C.c_int]*5+[C.c_double,C.c_int,C.c_void_p];self.lib.deck_scope_mono.restype=C.c_int
            self._mono_peaks=(C.c_int32*256)();self._mono_info=WaveInfo();self._mono_rects=(C.c_int32*1024)()
        self.stable_waveforms_ready=hasattr(self.lib,'deck_waveform_grid') and hasattr(self.lib,'deck_scope_grid')
        if self.stable_waveforms_ready:
            self.lib.deck_waveform_grid_size.argtypes=[];self.lib.deck_waveform_grid_size.restype=C.c_uint
            self.lib.deck_waveform_grid.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.POINTER(WaveInfo)];self.lib.deck_waveform_grid.restype=C.c_int
            self._monitor_revision=None
            self._monitor_geometry=None
            self._update_grid=getattr(self.lib,'deck_waveform_revision',None)
            if self._update_grid:
                self._update_grid.argtypes=self.lib.deck_waveform_grid.argtypes
                self._update_grid.restype=C.c_uint64
            self._frame_grid=getattr(self.lib,'deck_waveform_frame',None)
            if self._frame_grid:
                self._frame_grid.argtypes=[*self.lib.deck_waveform_grid.argtypes,C.c_uint64,C.c_double]
                self._frame_grid.restype=C.c_uint64
            self.scope_grid,self.software_grid=scope_geometry_functions(self.lib)
            self.monitor_cache_bytes=self.lib.deck_waveform_grid_size()
            self._monitor_grid=C.create_string_buffer(self.monitor_cache_bytes);self._monitor_info=WaveInfo()
            self._monitor_vertices=C.create_string_buffer(6400*20)
        if self.lib.deck_status_size()!=C.sizeof(Status):raise RuntimeError('Audio status ABI mismatch')
        self.lib.deck_wave_info.argtypes=[C.c_void_p,C.POINTER(WaveInfo)];self.lib.deck_wave_info.restype=None
        self.lib.deck_wave_info_size.restype=C.c_uint;self.lib.deck_wave_info_size.argtypes=[]
        if self.lib.deck_wave_info_size()!=C.sizeof(WaveInfo):raise RuntimeError('Waveform info ABI mismatch')
        if self.lib.deck_diagnostic_frame_size()!=C.sizeof(DiagnosticFrame):raise RuntimeError('Audio diagnostic ABI mismatch')
        self.lib.deck_transition_size.argtypes=[];self.lib.deck_transition_size.restype=C.c_uint
        self.lib.deck_transition_snapshot.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int];self.lib.deck_transition_snapshot.restype=C.c_int
        if self.lib.deck_transition_size()!=C.sizeof(SourceTransition):raise RuntimeError('Source transition ABI mismatch')
        self.handle=self.lib.session_deck(_session.handle,_deck) if _session else self.lib.deck_open_flags(self.device(source),self.policy['frames'],int(file_pending))
        if not self.handle:raise RuntimeError('Cannot allocate configured RAM history or open audio engine')
        self._input_motion,self._input_platter=input_motion_functions(self.lib)
        self._panel_bits=C.PYFUNCTYPE(C.c_uint,C.c_void_p)(('deck_panel_bits',self.lib))
        self.history=(C.c_int16*131072)();self.playback_history=(C.c_int16*131072)()
        self.output_latency_us=self.status().output_latency_us
    @staticmethod
    def device(source):
        return os.environ.get('GR2_USB_CAPTURE_DEVICE' if source=='usb' else 'GR2_ANALOG_CAPTURE_DEVICE','plughw:UAC2Gadget' if source=='usb' else 'hw:audioinjectorpi').encode()
    def drag(self,frames,seconds,velocity,sigma=0,half=0,*,source_time=None):
        valid=type(source_time) in (float,int) and math.isfinite(source_time)
        age=max(0,time.monotonic()-source_time) if valid else 0
        self._input_motion(self.handle,frames,seconds,velocity,sigma,half,age)
    def platter_drag(self,radians,seconds,velocity):self._input_platter(self.handle,radians,seconds,velocity)
    def set(self,key,value):
        if self.owner and key in (32,33,34,35,36):self.owner.set_eq_key(self.deck_index,key,value)
        elif self.owner and key==39:self.owner.set_hf_limiter(value)
        elif self.owner and key in (19,23,24):self.owner.set_mix_key(key,value)
        else:self.lib.deck_set(self.handle,key,value)
    def panel_status(self):
        # Read both lamps in one native load, independent of display polling.
        return PANEL_STATES[self._panel_bits(self.handle)]
    def status(self,history=False,*,_shared=None,_routes=None):
        state=Status();self.lib.deck_status(self.handle,C.byref(state),self.history if history else None)
        if history:self.lib.deck_playback_history(self.handle,self.playback_history)
        if self.owner:self.owner.decorate_status(state,self.deck_index,shared=_shared,routes=_routes)
        return state
    def close(self):
        self.close_tempo()
        if self.handle:
            if not self.owner:self.lib.deck_close(self.handle)
            self.handle=None
    def switch(self,source,jump_live=False):
        if self.owner:self.owner.capture(self.deck_index,source,jump_live)
        else:self.lib.deck_source(self.handle,self.device(source));self.source=source
    def capture_end(self):
        fn=self.lib.deck_snapshot_end
        fn.argtypes=[C.c_void_p];fn.restype=C.c_uint64
        return fn(self.handle)

    def save(self,path,*,end=None):
        import mmap
        import tempfile
        import wave
        if end is None:end=self.capture_end()
        if not end:raise ValueError('No valid history to save')
        frames=min(end,48000*30)
        fn=self.lib.deck_snapshot_at
        fn.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_uint64];fn.restype=C.c_int
        # Commit pages during the native copy, without zero-filling or
        # converting a multi-megabyte Python bytes object under the GIL.
        with mmap.mmap(-1,frames*4) as data:
            address=C.addressof(C.c_char.from_buffer(data))
            count=fn(self.handle,address,frames,end)
            if count<=0:raise ValueError('Capture expired')
            tmp=None
            try:
                with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.'+path.name+'-',delete=False) as stream:
                    tmp=Path(stream.name)
                    with wave.open(stream,'wb') as out:
                        out.setnchannels(2);out.setsampwidth(2);out.setframerate(48000)
                        with memoryview(data)[:count*4] as pcm:out.writeframes(pcm)
                tmp.replace(path)
            finally:
                if tmp is not None:tmp.unlink(missing_ok=True)

    def diagnostics(self,directory):
        data=(DiagnosticFrame*(48000*4))()
        first=C.c_uint64()
        count=self.lib.deck_diagnostics_range(self.handle,data,48000*4,C.byref(first))
        if count==-2:raise ValueError('Diagnostic history overwritten during snapshot; retry capture')
        if count<=0:raise ValueError('No diagnostic output available')
        transitions=(SourceTransition*64)()
        events=self.lib.deck_transition_snapshot(self.handle,data,count,transitions,64)
        if events<0:raise ValueError('Source transition history missing or overwritten; retry a shorter capture')
        directory.mkdir(parents=True,exist_ok=False)
        (directory/'playback.frames').write_bytes(C.string_at(data,count*C.sizeof(DiagnosticFrame)))
        import json
        history=dict(format=1,frames=64,id_bits=25,events=[dict(id=t.id,old=[(f.position,f.velocity,f.gain,f.reserved) for f in t.old]) for t in transitions[:events]])
        (directory/'transitions.json').write_text(json.dumps(history)+'\n')
        return dict(frames=count,frame_bytes=C.sizeof(DiagnosticFrame),sample_rate=48000,first_output_frame=first.value,end_output_frame=first.value+count,diagnostic_format=2,source_transitions=events)

    def beat_features(self,vinyl):
        data=(C.c_float*800)();count=self.lib.deck_beat_features(self.handle,int(vinyl),data,800)
        return list(data[:max(0,count)])

    def wave_info(self):
        info=WaveInfo()
        self.lib.deck_wave_info(self.handle,C.byref(info))
        return info

    def scopes(self,frames,columns=480,*,include_live=True):
        live=(C.c_int16*(columns*4))() if include_live else None
        vinyl=(C.c_int16*(columns*4))();info=WaveInfo()
        if not self.lib.deck_waveforms(self.handle,int(frames),columns,live,vinyl,C.byref(info)):raise ValueError('Invalid waveform window')
        return live,vinyl,info

    def mono_scopes(self,frames,columns):
        if not self.lib.deck_waveform_mono(self.handle,int(frames),int(columns),self._mono_peaks,C.byref(self._mono_info)):
            raise ValueError('Invalid mono waveform window')
        return self._mono_peaks,self._mono_info
    def stable_scopes(self,frames,columns,file=None):
        if file and self._frame_grid:
            result=self._frame_grid(self.handle,int(frames),int(columns),self._monitor_grid,
                                    C.byref(self._monitor_info),file['epoch'],file['position'])
            self._monitor_revision=result
        else:
            update=self._update_grid or self.lib.deck_waveform_grid
            result=update(self.handle,int(frames),int(columns),self._monitor_grid,C.byref(self._monitor_info))
            self._monitor_revision=result if self._update_grid else None
        if not result:raise ValueError('Invalid source-aligned waveform window')
        return self._monitor_grid,self._monitor_info
    def stable_scope_vertices(self,grid,left,top,width,height,gain,color,vertical=False):
        # One UI-owned output per audio handle. Reuse only its last successful
        # draw, including backend and all layout/style inputs in the key.
        key=None
        if grid is self._monitor_grid and self._monitor_revision:
            key=(self._monitor_revision,self.scope_grid,left,top,width,height,gain,*color,vertical)
            if key==self._monitor_geometry:return self._monitor_vertices,self._monitor_count
        self._monitor_geometry=None
        count=self.scope_grid(grid,int(left),int(top),int(width),int(height),gain,int(vertical),*color,self._monitor_vertices,6400)
        if count<0:raise ValueError('Invalid source-aligned waveform geometry')
        self._monitor_geometry=key
        self._monitor_count=count
        return self._monitor_vertices,count
    def mono_scope_rects(self,peaks,left,top,width,height,gain,vertical=False):
        columns=int(height if vertical else width)
        n=self.lib.deck_scope_mono(peaks,columns,int(left),int(top),int(width),int(height),gain,int(vertical),self._mono_rects)
        return self._mono_rects,n

    def tempo_analyzer(self,*,file_frames=None):
        from tempo_analysis import Analyzer
        return Analyzer(self.lib,budget=getattr(self,"analysis_budget",None),file_frames=file_frames)
    def close_tempo(self):
        analyzer=getattr(self,'_source_analyzer',None)
        if analyzer:analyzer.close();self._source_analyzer=None
    def discard_tempo(self):
        if not getattr(self,'_source_analyzer',None):self._source_analyzer=self.tempo_analyzer()
        self._source_analyzer.discard(self.handle);self.tempo_epoch=self._source_analyzer.epoch;self.tempo_evidence=None
    def tempo(self,vinyl):
        if not vinyl:
            if not getattr(self,'_source_analyzer',None):self._source_analyzer=self.tempo_analyzer()
            captured=self._source_analyzer.capture(self.handle);self.tempo_epoch=self._source_analyzer.epoch
            if not captured:self.tempo_evidence=None;return None,0.
            result=self._source_analyzer.result();self.tempo_evidence=result
            return result['bpm'],result['confidence']
        confidence=C.c_double();bpm=self.lib.deck_tempo(self.handle,int(vinyl),C.byref(confidence))
        return (bpm if bpm>0 else None),confidence.value
    def estimate_tempo(self,samples):
        if len(samples)%2:raise ValueError('Expected stereo source samples')
        pcm=(C.c_float*len(samples)).from_buffer(samples);confidence=C.c_double()
        fn=self.lib.deck_pcm_tempo;fn.argtypes=[C.c_void_p,C.c_int,C.POINTER(C.c_double)];fn.restype=C.c_double
        bpm=fn(pcm,len(samples)//2,C.byref(confidence))
        return (bpm if bpm>0 else None),confidence.value
    def artwork(self,geometry=None):
        pixels=(C.c_uint32*(1024*600))()
        px,py,cx,cy,radius=(geometry.px,geometry.py,*geometry.center,geometry.radius) if geometry else (1,1,0,0,0)
        self.lib.deck_artwork(pixels,1024,600,int(geometry is not None),px,py,cx,cy,radius)
        return pixels
    def strobe_vertices(self,geometry,angle,bottom,overview=True):
        if not hasattr(self,'strobe_buffer'):
            if self.lib.deck_strobe_vertex_size()!=20:raise RuntimeError('Graphics vertex ABI mismatch')
            self.strobe_buffer=C.create_string_buffer(5280*20)
            self.strobe_native=self.lib.deck_strobe_vertices
            self.strobe_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*5+[C.c_int,C.c_int];self.strobe_native.restype=C.c_int
        project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        n=self.strobe_native(self.strobe_buffer,5280,cx,cy,geometry.px*zoom,geometry.py*zoom,angle,34,int(bottom))
        return self.strobe_buffer,n
    def world_artwork(self,radius,size=2048):
        pixels=(C.c_uint32*(size*size))()
        self.lib.deck_artwork(pixels,size,size,2,size/360,size/360,180,180,radius)
        return pixels
    def chassis_vertices(self,geometry,overview=True):
        if not hasattr(self,'chassis_buffer'):
            self.chassis_buffer=C.create_string_buffer(216*20)
            self.chassis_native=self.lib.deck_chassis_vertices
            self.chassis_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*4;self.chassis_native.restype=C.c_int
        project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        count=self.chassis_native(self.chassis_buffer,216,cx,cy,geometry.px*zoom,geometry.py*zoom)
        return self.chassis_buffer,count
    def prepare_theme_chassis(self):
        if hasattr(self,'theme_chassis_buffer'):return
        from theme_layouts import REFERENCE_LAYOUTS
        # Each visible side keeps its own projected mesh. Alternating decks
        # must never overwrite one another's cached vertices.
        self.theme_chassis_buffer=[C.create_string_buffer(228*20) for _ in range(2)]
        self.theme_chassis_keys=[None,None]
        prep=self.lib.deck_prepare_theme_chassis;prep.argtypes=[C.c_int]+[C.c_double]*4;prep.restype=C.c_int
        for theme_index,pair in enumerate(REFERENCE_LAYOUTS.values()):
            for index,record in enumerate(pair):
                if not prep(theme_index*2+index,*record['box']):raise ValueError('Invalid reference chassis bounds')
        from theme_layouts import LEGACY_THEMES,THEME_LAYOUT_IDS
        from deck_scene import BASE
        for theme in LEGACY_THEMES:
            if not prep(THEME_LAYOUT_IDS[theme,0],*BASE):raise ValueError('Invalid retained chassis bounds')
        self.theme_chassis_native=self.lib.deck_theme_chassis_controls_vertices
        self.theme_chassis_native.argtypes=[C.c_void_p,C.c_int,C.c_int]+[C.c_double]*4+[C.c_int];self.theme_chassis_native.restype=C.c_int
    def prepare_theme_controls(self,theme,index,spec):
        from theme_layouts import THEME_LAYOUT_IDS
        fn=self.lib.deck_prepare_theme_controls;fn.argtypes=[C.c_int,C.c_void_p,C.c_int];fn.restype=C.c_int
        data=(C.c_double*24)(*spec)
        if not fn(THEME_LAYOUT_IDS[theme,index],data,24):raise ValueError('Invalid theme control mesh')
        self.theme_chassis_keys=[None,None]
    def custom_chassis_vertices(self,geometry,theme,index,overview=True,held=0):
        from theme_layouts import THEME_LAYOUT_IDS
        self.prepare_theme_chassis()
        project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        key=(THEME_LAYOUT_IDS[theme,index],cx,cy,geometry.px*zoom,geometry.py*zoom,int(held))
        buffer=self.theme_chassis_buffer[index]
        if self.theme_chassis_keys[index]==key:return buffer,228
        count=self.theme_chassis_native(buffer,228,*key)
        self.theme_chassis_keys[index]=key if count==228 else None
        return buffer,count
    def prepare_scratch_markers(self):
        if hasattr(self,'marker_buffer'):return
        self.marker_buffer=C.create_string_buffer(1024*20)
        self.marker_native=self.lib.deck_scratch_marker_vertices
        self.marker_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int,C.c_int]
        self.marker_native.restype=C.c_int
        self.marker_position_native=self.lib.deck_scratch_marker_position_vertices
        self.marker_position_native.argtypes=self.marker_native.argtypes+[C.c_double,C.c_double];self.marker_position_native.restype=C.c_int
    def positioned_scratch_marker_vertices(self,cx,cy,sx,sy,radius,angle,count,style,inner,outer):
        self.prepare_scratch_markers()
        length=self.marker_position_native(self.marker_buffer,1024,cx,cy,sx,sy,radius,angle,int(count),MARKER_STYLES.index(style),inner,outer)
        return self.marker_buffer,length
    def scratch_marker_vertices(self,cx,cy,sx,sy,radius,angle,count,style):
        self.prepare_scratch_markers()
        length=self.marker_native(self.marker_buffer,1024,cx,cy,sx,sy,radius,angle,int(count),MARKER_STYLES.index(style))
        return self.marker_buffer,length
    def record_atlas(self,radius,size=2048):
        if type(size) is not int or not 1<=size<=2048:raise ValueError('Invalid record texture size')
        from theme_art import load,REFERENCE_MATERIAL_SIZE
        if not hasattr(self,'heritage_grain'):self.heritage_grain=load('RISOGRAPH','material')
        fn=self.lib.deck_risograph_record_atlas;fn.argtypes=[C.c_void_p,C.c_int,C.c_double,C.c_void_p,C.c_int];fn.restype=C.c_int
        pixels=(C.c_uint32*(size*size*2))()
        if not fn(pixels,size,radius,self.heritage_grain,REFERENCE_MATERIAL_SIZE):raise RuntimeError('Cannot prepare record surface')
        return pixels
    def prepare_record_surface(self):
        if hasattr(self,'record_surface_buffer'):return
        self.record_surface_buffer=C.create_string_buffer(54*20)
        self.record_surface_native=self.lib.deck_record_surface_vertices
        self.record_surface_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*5+[C.c_int]*5
        self.record_surface_native.restype=C.c_int
        self.heritage_native=self.lib.deck_heritage_surface_vertices
        self.heritage_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int]*5;self.heritage_native.restype=C.c_int
        self.heritage_buffer=C.create_string_buffer(9246*20)
    def heritage_surface_vertices(self,geometry,tint,angle,slot,overview=True,full=False):
        self.prepare_record_surface()
        project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        count=self.heritage_native(self.heritage_buffer,9246,cx,cy,geometry.px*zoom,geometry.py*zoom,geometry.radius,float(angle),slot,*(tint or (42,45,43)),int(full))
        return self.heritage_buffer,count
    def record_surface_vertices(self,geometry,tint,overview=True):
        self.prepare_record_surface()
        project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        count=self.record_surface_native(self.record_surface_buffer,54,cx,cy,geometry.px*zoom,geometry.py*zoom,
                                         geometry.radius,2048,*(tint or (255,255,255)),int(tint is not None))
        return self.record_surface_buffer,count
    def pixel_material(self,size=512):
        fn=self.lib.deck_pixel_material;fn.argtypes=[C.c_void_p,C.c_int];fn.restype=C.c_int
        pixels=(C.c_uint32*(size*size*2))()
        if not fn(pixels,size):raise RuntimeError('Cannot prepare pixel pressing')
        return pixels
    def print_material(self,size=1024):
        fn=self.lib.deck_print_material;fn.argtypes=[C.c_void_p,C.c_int];fn.restype=C.c_int
        pixels=(C.c_uint32*(size*size*2))()
        if not fn(pixels,size):raise RuntimeError('Cannot prepare printed pressing')
        return pixels
    def orbital_material(self):
        fn=self.lib.deck_orbital_material;fn.argtypes=[C.c_void_p,C.c_int];fn.restype=C.c_int
        pixels=(C.c_uint32*(2048*1024))()
        if not fn(pixels,1024):raise ValueError('Invalid observatory material')
        return pixels

    def prepare_print_surface(self):
        self.prepare_pixel_surface()
        self.print_surface_native=self.lib.deck_print_surface_vertices
        self.print_surface_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*5+[C.c_int]*3;self.print_surface_native.restype=C.c_int
    def print_surface_vertices(self,geometry,tint,overview=True):
        project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        count=self.print_surface_native(self.pixel_surface_buffer,222,cx,cy,geometry.px*zoom,geometry.py*zoom,geometry.radius,*tint)
        return self.pixel_surface_buffer,count
    def prepare_reference_surface(self):
        self.prepare_pixel_surface()
        self.lib.deck_prepare_vinyl_sheen.restype=C.c_int
        self.lib.deck_prepare_vinyl_sheen()
        self.vinyl_sheen_native=self.lib.deck_vinyl_sheen_vertices
        self.vinyl_sheen_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*6
        self.vinyl_sheen_native.restype=C.c_int
        self.vinyl_sheen_buffer=C.create_string_buffer(3072*20)
        self.reference_surface_native=self.lib.deck_reference_motion_vertices
        self.reference_surface_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*5+[C.c_int,C.c_double];self.reference_surface_native.restype=C.c_int
        self.reference_lit_native=self.lib.deck_reference_lit_vertices
        self.reference_lit_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int];self.reference_lit_native.restype=C.c_int
        self.reference_relief_native=self.lib.deck_reference_relief_vertices
        self.reference_relief_native.argtypes=self.reference_lit_native.argtypes;self.reference_relief_native.restype=C.c_int
        self.reference_surface_buffer=C.create_string_buffer(9246*20)
        self.reference_fast_native=self.lib.deck_reference_fast_vertices
        self.reference_fast_native.argtypes=self.reference_lit_native.argtypes;self.reference_fast_native.restype=C.c_int
    def vinyl_sheen_vertices(self,geometry,angle,overview=True):
        project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        count=self.vinyl_sheen_native(self.vinyl_sheen_buffer,3072,cx,cy,geometry.px*zoom,geometry.py*zoom,geometry.radius,float(angle))
        return self.vinyl_sheen_buffer,count
    def prepare_reference_lighting(self,light):
        fn=self.lib.deck_reference_prepare_lighting;fn.argtypes=[C.c_void_p,C.c_int];fn.restype=C.c_int
        from theme_art import LIGHTING_HEIGHT
        if not fn(light,LIGHTING_HEIGHT):raise ValueError('Invalid reference lighting cache')
    def apply_reference_lighting(self,material,light,slot):
        fn=self.lib.deck_reference_apply_lighting_slots;fn.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int];fn.restype=C.c_int
        from theme_art import LIGHTING_SLOTS
        if not fn(material,light,352,slot,len(LIGHTING_SLOTS)):raise ValueError('Invalid reference lighting cache')
    def reference_preview_vertices(self,x,y,size,slot,performance=False):
        fn=self.reference_fast_native if performance else self.reference_lit_native
        count=fn(self.reference_surface_buffer,9246,x+size/2,y+size/2,size/360,size/360,150.8,0,slot)
        return self.reference_surface_buffer,count
    def reference_surface_vertices(self,geometry,black=False,overview=True,angle=0,light_slot=-1,relief=False,performance=False):
        project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        if light_slot>=0:
            fn=self.reference_fast_native if performance else self.reference_relief_native if relief else self.reference_lit_native
            count=fn(self.reference_surface_buffer,9246,cx,cy,geometry.px*zoom,geometry.py*zoom,geometry.radius,float(angle),light_slot)
        else:count=self.reference_surface_native(self.reference_surface_buffer,9246,cx,cy,geometry.px*zoom,geometry.py*zoom,geometry.radius,int(black),float(angle))
        return self.reference_surface_buffer,count
    def prepare_pixel_surface(self):
        if hasattr(self,'pixel_surface_buffer'):return
        self.pixel_surface_buffer=C.create_string_buffer(222*20)
        self.pixel_surface_native=self.lib.deck_pixel_surface_vertices
        self.pixel_surface_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*5;self.pixel_surface_native.restype=C.c_int
    def pixel_surface_vertices(self,geometry,overview=True):
        self.prepare_pixel_surface();project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        count=self.pixel_surface_native(self.pixel_surface_buffer,222,cx,cy,geometry.px*zoom,geometry.py*zoom,geometry.radius)
        return self.pixel_surface_buffer,count
    def prepare_pixel_strobes(self):
        if hasattr(self,'pixel_strobe_buffer'):return
        self.pixel_strobe_buffer=C.create_string_buffer(768*20)
        self.pixel_strobe_native=self.lib.deck_pixel_strobe_vertices
        self.pixel_strobe_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*5+[C.c_int,C.c_int];self.pixel_strobe_native.restype=C.c_int
        self.pixel_strobe_native(self.pixel_strobe_buffer,768,0,0,1,1,0,34,600)
    def pixel_strobe_vertices(self,geometry,angle,bottom,overview=True):
        self.prepare_pixel_strobes();project=geometry.overview_project if overview else geometry.project
        cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
        count=self.pixel_strobe_native(self.pixel_strobe_buffer,768,cx,cy,geometry.px*zoom,geometry.py*zoom,angle,34,int(bottom))
        return self.pixel_strobe_buffer,count
    def vinyl_artwork(self,radius,size=2048):
        pixels=(C.c_uint32*(size*size))();self.lib.deck_vinyl(pixels,size,radius);return pixels
    def metal_artwork(self):
        pixels=(C.c_uint32*(1024*600))();self.lib.deck_metal(pixels,1024,600);return pixels
    def chassis_palette(self,master,color):
        if not hasattr(self,'_chassis_palette'):
            self._chassis_palette=self.lib.deck_chassis_palette
            self._chassis_palette.argtypes=[C.c_void_p,C.c_void_p]+[C.c_int]*5
            self._chassis_palette.restype=None
        pixels=(C.c_uint32*(1024*600))()
        self._chassis_palette(pixels,master,1024,600,*color);return pixels
    def chassis_finish(self,master,color,finish):
        fn=self.lib.deck_chassis_finish
        fn.argtypes=[C.c_void_p,C.c_void_p]+[C.c_int]*6;fn.restype=None
        pixels=(C.c_uint32*(1024*600))()
        fn(pixels,master,1024,600,*color,finish);return pixels
    def chassis_control(self,pixels,sprite,size,rect,bounds=None,clip=None):
        fn=self.lib.deck_chassis_control_clip if clip is not None else self.lib.deck_chassis_control_bounds if bounds is not None else self.lib.deck_chassis_control
        fn.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int,C.c_int]+[C.c_double]*(12 if clip is not None else 8 if bounds is not None else 4);fn.restype=C.c_int
        if not fn(pixels,1024,600,sprite,*size,*rect,*(bounds or ()),*(clip or ())):raise ValueError('Invalid control sprite')
    def chassis_fasteners(self,pixels,master):
        fn=self.lib.deck_chassis_fasteners
        fn.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int];fn.restype=None
        fn(pixels,master,1024,600)
    def pitch_track(self,pixels,light):
        fn=self.lib.deck_chassis_pitch_track
        fn.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int];fn.restype=None
        fn(pixels,1024,600,int(light))
    def label(self,size,style=0):
        pixels=(C.c_uint32*(size*size))();self.lib.deck_label_style(pixels,size,style);return pixels
    def scope_solid(self,peaks,left,top,width,height,gain,vertical=False):
        columns=len(peaks)//4;capacity=((columns+3)//4)*4
        if not hasattr(self,'_scope_rects') or len(self._scope_rects)<capacity:self._scope_rects=(C.c_int32*max(2048,capacity))()
        if not hasattr(self,'_scope_solid'):
            self._scope_solid=self.lib.deck_scope_solid
            self._scope_solid.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_int,C.c_double,C.c_int,C.c_void_p];self._scope_solid.restype=C.c_int
        count=self._scope_solid(peaks,columns,left,top,width,height,gain,int(vertical),self._scope_rects)
        return self._scope_rects,count
    def scope_rects(self,peaks,channel,left,baseline,gain,minimum,maximum,vertical=False):
        columns=len(peaks)//4;capacity=((columns+1)//2)*4
        if not hasattr(self,'_scope_rects') or len(self._scope_rects)<capacity:self._scope_rects=(C.c_int32*max(2048,capacity))()
        if not hasattr(self,'_scope_envelopes'):
            self._scope_envelopes=self.lib.deck_scope_envelopes
            self._scope_envelopes.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_double,C.c_int,C.c_int,C.c_int,C.c_void_p];self._scope_envelopes.restype=C.c_int
        fn=self._scope_envelopes
        count=fn(peaks,columns,channel,left,baseline,gain,minimum,maximum,int(vertical),self._scope_rects)
        return self._scope_rects,count
    def scope_points(self,peaks,channel,left,baseline,gain,minimum,maximum,vertical=False):
        columns=len(peaks)//4
        if not hasattr(self,'_scope_points') or len(self._scope_points)!=columns*4:self._scope_points=(C.c_int32*(columns*4))()
        function=self.lib.deck_scope_points_vertical if vertical else self.lib.deck_scope_points
        function(peaks,columns,channel,left,baseline,gain,minimum,maximum,self._scope_points)
        return self._scope_points
