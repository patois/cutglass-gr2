# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Remember an adjustable Settings item and reuse its normal editing path."""
from copy import copy
from popup_time import duration as popup_duration
import time
from geometry import SETTINGS_KEYS
from settings_scope import scope

HOLD_DELAY=.4

ACTIONS=frozenset(('screen_saver_settings','vinyl_advanced','audio_advanced','calibration','copy_vinyl','reset_all'))
ELIGIBLE=frozenset(key for page in SETTINGS_KEYS for key in page
                   if key not in ACTIONS and not key.endswith(('_reset','_actual')))
ELIGIBLE=ELIGIBLE|frozenset('camera_'+deck+'_'+field for deck in ('both','d1','d2') for field in ('zoom','pan_x','pan_y'))
TOGGLES=frozenset(('live_guard','scratch_prediction','hf_limiter','transport_bar','fader_bar',
    'encoder_overlay','button_popups','scratch_guide','fader_cut_cue','radius_lock',
    'tracking','zoom_compensation','black_vinyl','source_to_live','visuals_linked',
    'end_warning','ask_load','invert_pan','beats','link_scope_gain','link_scope_window'))
BINARY_CHOICES=frozenset(('track_action','camera_family','eq_type','pitch_range','visual_quality'))
CYCLES=frozenset(('cartridge','cue_device','cue_source','cue_profile','screen_saver_leds','screen_saver_type','popup_time','theme','monitors','marker_style','marker_position','size',
                 'playback_policy','latency','scratch_response','fader_curve'))


def validate(value):
    if isinstance(value,dict) and isinstance(value.get('key'),str):
        value=dict(value);value['key']={'scope_style':'monitors','cut':'level','repeat':'playback_policy','order':'playback_policy','travel':'scratch_response'}.get(value.get('key'),value.get('key'))
    if not isinstance(value,dict) or not isinstance(value.get('key'),str) or value['key'] not in ELIGIBLE:return dict(key='theme',deck=0,camera_family='SINGLE')
    deck=value.get('deck');deck=deck if type(deck) is int and deck in (0,1) else 0
    family='TWO DECKS' if value.get('camera_family')=='TWO DECKS' else 'SINGLE'
    return dict(key=value['key'],deck=deck,camera_family=family)


def remember(c,key):
    if c.view!=2 or c.calibrating or getattr(c,'quick_setting_edit',False) or key not in ELIGIBLE:return
    binding=dict(key=key,deck=getattr(c,'deck_index',0),camera_family=c.camera_family)
    for controller in getattr(c,'theme_decks',(c,)):
        controller.last_setting=dict(binding);controller.quick_setting_popup=None;controller.preferences_dirty=True


def target(c,binding):
    from settings_scope import GLOBAL_KEYS
    decks=getattr(c,'theme_decks',(c,))
    return c if binding['key'] in GLOBAL_KEYS else decks[min(binding['deck'],len(decks)-1)]


def kind(key):
    return 'TOGGLE' if key in TOGGLES else 'CHOICE' if key in BINARY_CHOICES|CYCLES or key=='source' else 'VALUE'


def publish(c,binding,delay=0):
    start=time.monotonic()+delay
    popup=dict(binding,deadline=start+popup_duration(c,'detail'))
    for controller in getattr(c,'theme_decks',(c,)):
        controller.quick_setting_popup=dict(popup);controller.settings_popup_after=start if delay else 0



def begin(c,binding):
    if c.view==2:clear(c);return
    if binding['key']!='source':publish(c,binding,HOLD_DELAY);return
    # Opening starts at the active route; a stale preview must not advance it.
    edited=target(c,binding);edited.cancel_manual_source()
    edited.source_pending=edited.source_cursor=None;edited.source_preview_error=''
    clear(c)
    start=time.monotonic()+HOLD_DELAY
    popup=('DECK'+str(getattr(edited,'deck_index',0)+1),'source',start+popup_duration(c,'detail'))
    for controller in getattr(c,'theme_decks',(c,)):
        controller.encoder_popup=popup;controller.settings_popup_after=start


def clear(c):
    for controller in getattr(c,'theme_decks',(c,)):
        controller.quick_setting_popup=None;controller.settings_popup_after=0
        popup=controller.encoder_popup
        if popup and popup[1]=='source' and popup[0] and popup[0].startswith('DECK'):controller.encoder_popup=None


def popup_content(c,binding):
    from settings_ui import NAMES,value
    edited=target(c,binding);key=binding['key'];reader=edited
    if key.startswith('camera_') and key!='camera_family':
        reader=copy(edited);reader.camera_family=binding['camera_family']
    name=NAMES.get(key)
    if name is None and key.startswith('camera_'):
        field=key.split('_',2)[2];name='CAMERA '+dict(zoom='ZOOM',pan_x='PAN X',pan_y='PAN Y')[field]
    return name or key.upper(),value(reader,key),scope(key,edited)+' / '+kind(key)


def cycle(c,key,delta,stamp):
    """One discrete detent, without acceleration or intermediate reverse edits."""
    from palette import THEMES
    from geometry import MONITOR_LAYOUTS
    from scratch_markers import MARKER_POSITIONS
    if key in TOGGLES|BINARY_CHOICES:
        c.setting(key);return
    if key in ('screen_saver_leds','screen_saver_type'):c.edit_setting('OP',key,delta,stamp);return
    if key=='popup_time':
        from popup_time import CHOICES
        c.popup_time=CHOICES[(CHOICES.index(c.popup_time)+delta)%3];c.action('geometry');return
    if key=='theme':c.set_theme(THEMES[(THEMES.index(c.theme)+delta)%len(THEMES)]);c.action('geometry');return
    if key=='monitors':c.set_monitor_layout(MONITOR_LAYOUTS[(MONITOR_LAYOUTS.index(c.monitor_layout)+delta)%len(MONITOR_LAYOUTS)]);return
    if key=='marker_position':c.marker_position=MARKER_POSITIONS[(MARKER_POSITIONS.index(c.marker_position)+delta)%3];c.action('geometry');return
    if key=='latency':
        choices=(6000,12000,20000);c.output_latency_us=choices[(choices.index(c.output_latency_us)+delta)%3];c.action('geometry');return
    # These branches already cycle discretely through the normal Settings API.
    c.edit_setting('OP',key,delta,stamp)


def adjust(c,delta,stamp):
    binding=validate(c.settings_hold_target);key=binding['key'];edited=target(c,binding)
    context=(edited.view,edited.settings_level,edited.settings_page,edited.settings_index,
             edited.focus,edited.marker_picker,edited.camera_family,edited.quick_setting_edit)
    try:
        edited.view=2;edited.settings_level='EDIT';edited.quick_setting_edit=True
        if key.startswith('camera_') and key!='camera_family':edited.camera_family=binding['camera_family']
        if key in TOGGLES|BINARY_CHOICES|CYCLES:
            steps=int(delta)
            if not steps:return
            from palette import THEMES
            from geometry import MONITOR_LAYOUTS,SCRATCH_RESPONSES
            from file_timeline import TRACK_MODES
            from scratch_markers import MARKER_STYLES
            from crossfader import FADER_CURVES
            from pickup_names import PICKUPS
            periods=dict(cartridge=len(PICKUPS),screen_saver_leds=4,screen_saver_type=3,popup_time=3,theme=len(THEMES),monitors=len(MONITOR_LAYOUTS),marker_style=len(MARKER_STYLES),
                         marker_position=3,size=3,playback_policy=len(TRACK_MODES),latency=3,
                         scratch_response=len(SCRATCH_RESPONSES),fader_curve=len(FADER_CURVES))
            for _ in range(abs(steps)%periods.get(key,2)):cycle(edited,key,1 if steps>0 else -1,stamp)
        else:
            edit_key='camera_both_'+key.split('_',2)[2] if key.startswith(('camera_d1_','camera_d2_')) and edited.visuals_linked else key
            edited.edit_setting('OP',edit_key,delta,stamp)
        link=dict(scope_gain='link_scope_gain',scope_time='link_scope_window').get(key)
        if link and getattr(edited,link):
            for controller in getattr(c,'theme_decks',(c,)):
                controller.values[key]=edited.values[key];controller.preferences_dirty=True
    finally:
        family=edited.camera_family if key=='camera_family' else context[6]
        (edited.view,edited.settings_level,edited.settings_page,edited.settings_index,
         edited.focus,edited.marker_picker,edited.camera_family,edited.quick_setting_edit)=context
        edited.camera_family=family
    if key=='source':
        # Preserve the route chooser's ACTIVE/PREVIEW and timed application rules.
        clear(c)
        popup=edited.encoder_popup
        if popup and popup[1]=='source':
            for controller in getattr(c,'theme_decks',(c,)):
                controller.encoder_popup=('DECK'+str(getattr(edited,'deck_index',0)+1),'source',popup[2])
    else:publish(c,binding)
