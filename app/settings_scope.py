# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Setting ownership, one canonical global model and saved-schema projection."""
from copy import deepcopy
from device_lights import LIGHT_RANGES

ATTRIBUTES=dict(cue_profile='cue_profile',cue_device='cue_device',cue_source='cue_source',screen_saver_leds='screen_saver_leds',screen_saver_type='screen_saver_type',screen_saver='screen_saver',popup_time='popup_time',last_setting='last_setting',marker_position='marker_position',visual_quality='visual_quality',scratch_prediction='scratch_prediction',hf_limiter='hf_limiter',latency='output_latency_us',theme='theme',black_vinyl='black_vinyl',
    transport_bar='transport_bar',fader_bar='fader_bar',fader_cut_cue='fader_cut_cue',marker_style='marker_style',
    scratch_guide='scratch_guide',encoder_overlay='encoder_overlay',button_popups='button_popups',
    monitors='monitor_layout',scope_style='scope_style',beats='beats',end_warning='end_warning',
    ask_load='ask_load',invert_pan='invert_pan',
    repeat='repeat',order='order',track_action='track_action',camera_family='camera_family',eq_type='eq_type',
    fader_curve='fader_curve',visuals_linked='visuals_linked',link_scope_gain='link_scope_gain',
    link_scope_window='link_scope_window',encoder_bank='encoder_bank')
VALUES=('record_lines','scope_opacity','warning_lead','cut_lag')
GEOMETRY=('width_mm','height_mm')
CAMERA_KEYS=tuple('camera_'+deck+'_'+field for deck in ('both','d1','d2') for field in ('zoom','pan_x','pan_y','reset','actual'))
GLOBAL_KEYS=frozenset((*CAMERA_KEYS,*ATTRIBUTES,*VALUES,*LIGHT_RANGES,'playback_policy','audio_advanced','screen_saver_settings','calibration','width_mm','height_mm','reset_all','mix'))
LEGACY_ATTRIBUTES=('scratch_guide','theme','button_popups','eq_type','encoder_bank','black_vinyl','invert_pan','ask_load','fader_curve','output_latency_us','visuals_linked','scope_style','link_scope_layout','link_scope_gain','link_scope_window')
LEGACY_GLOBAL=frozenset(k for k,v in ATTRIBUTES.items() if v in LEGACY_ATTRIBUTES)|frozenset(('mix','cut_lag','scope_opacity','calibration','width_mm','height_mm','reset_all',*LIGHT_RANGES))

def scope(key,controller=None):
    if key.startswith('camera_d'):return 'DECK '+key[8]+' CAMERA'
    if key.startswith('camera_both_'):return 'BOTH CAMERAS'
    keys=GLOBAL_KEYS if controller is None or getattr(controller,'global_scope',True) else LEGACY_GLOBAL
    return 'GLOBAL' if key in keys else 'DECK '+str(getattr(controller,'deck_index',0)+1)

def snapshot(c):
    # Shared fields are scalars except the flat last-setting binding.
    # This runs on the input thread for every panel turn.
    data={name:getattr(c,name) for name in ATTRIBUTES.values()}
    data['last_setting']=dict(data['last_setting'])
    data['values']={k:c.values[k] for k in VALUES}
    data['geometry']={k:getattr(c.geometry,k) for k in GEOMETRY}
    return data

def hydrate(deck,settings):
    """Feed the existing validated readers; global values always own their fields."""
    result=deepcopy(deck)
    for key in ATTRIBUTES.values():
        result.pop(key,None)
        if key in settings:result[key]=deepcopy(settings[key])
    result.pop('link_scope_layout',None)
    values=result.get('values');values=deepcopy(values) if isinstance(values,dict) else {};result['values']=values
    shared_values=settings.get('values',{});shared_values=shared_values if isinstance(shared_values,dict) else {}
    for key in VALUES:
        values.pop(key,None)
        if key in shared_values:values[key]=shared_values[key]
    geometry=result.get('geometry');geometry=deepcopy(geometry) if isinstance(geometry,dict) else {};result['geometry']=geometry
    shared_geometry=settings.get('geometry',{});shared_geometry=shared_geometry if isinstance(shared_geometry,dict) else {}
    for key in GEOMETRY:
        geometry.pop(key,None)
        if key in shared_geometry:
            geometry[key]=shared_geometry[key]
    return result

def strip(deck):
    result=deepcopy(deck)
    for key in (*ATTRIBUTES.values(),'link_scope_layout','scratch_interpolation'):result.pop(key,None)
    for key in (*VALUES,'mix'):result['values'].pop(key,None)
    for key in GEOMETRY:result['geometry'].pop(key,None)
    return result

class GlobalSettings:
    def __init__(self,source):self.data=snapshot(source)
    def capture(self,source):self.data=snapshot(source)
    def apply(self,target):
        from controls import KEYS
        data=self.data
        changed=False
        for name,value in data.items():
            if name in ('values','geometry') or getattr(target,name)==value:continue
            changed=True
            if name=='monitor_layout':target.set_monitor_layout(value)
            else:
                if name=='encoder_bank':target.acceleration.history.clear()
                setattr(target,name,dict(value) if name=='last_setting' else value)
                code=dict(eq_type=36,hf_limiter=39,scratch_prediction=40).get(name)
                if code is not None:target.audio.set(code,value if name in ('hf_limiter','scratch_prediction') else value=='ISOLATOR')
        for key,value in data['values'].items():
            if target.values[key]==value:continue
            changed=True;target.values[key]=value
            if key in KEYS:target.audio.set(KEYS[key],value)
        geometry=data['geometry']
        if any(getattr(target.geometry,k)!=v for k,v in geometry.items()):
            changed=True;target.cancel_record_contacts()
            for k,v in geometry.items():setattr(target.geometry,k,v)
        if not target.button_popups:target.button_popup=None
        if changed:target.preferences_dirty=True
