# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Persistent two-deck performance session and display/event lifecycle."""
from copy import deepcopy
from popup_time import duration as popup_duration
import hashlib
import tempfile
import json
import math
import os
from pathlib import Path
import signal
import threading
import time
from controls import Controls,Feed
from file_browser import FileBrowser,Bookmarks
from file_deck import FileDeck,NativeFileSource,PrefetchBudget
from geometry import Geometry
from audio import Status
from session import DualAudio,SOURCES,INPUT_CHOICES
from session_controls import SessionControls
from settings_scope import hydrate,strip
from settings_migration import Migration
from vinyl_config import capture_config,apply_config,config_busy,review_config
from capture_health import CaptureHealth
from state_writer import JsonStateWriter
from device_lights import LIGHT_RANGES,LIGHT_DEFAULTS
from crossfader import curve_code
from palette import THEMES
from processing_layout import ProcessingLayout
from source_tempo import SourceBeatCounters as DeckBeatCounters
from input_trace import write_metadata

def deck_view_stats(frames,run):
    # The first interval begins on the previous screen. The current
    # menu frame has not yet been added to the existing timing history.
    from itertools import islice
    count=min(len(frames.frames),run-1)
    if count<30:return None
    periods=[row[0] for row in islice(reversed(frames.frames),count)]
    total=sum(periods)
    if total<=0:return None
    return count/total,sum(period>.020 for period in periods),count


def paths_from(value):
    paths=value.get('playlist_paths',[])
    return paths if isinstance(paths,list) and all(isinstance(p,str) for p in paths) else []

def normalize_preferences(value):
    value=deepcopy(value) if isinstance(value,dict) else {}
    modern=value.get('session_schema') in (2,3,4)
    decks=value.get('decks')
    if not modern or not isinstance(decks,list) or len(decks)!=2 or not all(isinstance(d,dict) for d in decks):
        modern=False;first=deepcopy(value);first.pop('decks',None)
        second=dict(source='analog' if first.get('source')=='usb' else 'usb',geometry=deepcopy(first.get('geometry',{})))
        decks=[first,second]
    if modern and value.get('session_schema') in (2,3):
        # FILE policy is now global. Preserve track identity when old deck
        # orders differ; cursor indices are positions within the shown order.
        from file_timeline import remap_cursors,REPEATS,ORDERS
        chosen=value.get('selected_deck',0);chosen=chosen if chosen in (0,1) else 0
        shared={key:decks[chosen].get(key,default) for key,default in (('repeat','OFF'),('order','FORWARD'))}
        if shared['repeat'] not in REPEATS:shared['repeat']='OFF'
        if shared['order'] not in ORDERS:shared['order']='FORWARD'
        for deck in decks:
            count=len(paths_from(deck));seed=deck.get('shuffle_seed',0)
            if type(seed) is not int or not 0<=seed<2**32:seed=0
            keys=('selected_track','current_track','queued_track')
            positions=remap_cursors(count,deck.get('order','FORWARD'),seed,shared['order'],seed,
                                    tuple(deck.get(k) for k in keys))
            for key,index in zip(keys,positions):
                if key in deck:deck[key]=index
            deck.update(shared)
        settings=value.get('global_settings')
        if isinstance(settings,dict):
            for key,number in shared.items():settings.setdefault(key,number)
    if value.get('session_schema') in (3,4):
        settings=value.get('global_settings',{})
        settings=settings if isinstance(settings,dict) else {}
        chosen=value.get('selected_deck',0);chosen=chosen if chosen in (0,1) else 0
        for key,default in (('repeat','OFF'),('order','FORWARD')):
            if key not in settings:settings[key]=decks[chosen].get(key,default)
        value['global_settings']=settings
        decks=[hydrate(deck,settings) for deck in decks]
        value['output_latency_us']=settings.get('output_latency_us')
    for i,deck in enumerate(decks):
        if deck.get('source') not in SOURCES:deck['source']=SOURCES[i]
        if not isinstance(deck.get('values'),dict):deck['values']={}
        deck['values'].pop('mix',None)
        deck['mix_schema']=1
    selected=value.get('selected_deck',0) if modern else 0
    selected=selected if type(selected) is int and selected in (0,1) else 0
    theme=next((decks[i].get('theme') for i in (selected,1-selected) if decks[i].get('theme') in THEMES),'SILVER')
    for deck in decks:deck['theme']=theme
    mix=value.get('session_mix',0) if modern else 0
    mix=mix if type(mix) in (float,int) and math.isfinite(mix) else 0
    return value,decks,selected,max(0,min(1,mix))

def resolve_cursors(snapshot,remaps):
    """Finish the detached save without reading mutable deck settings."""
    from file_timeline import remap_cursors
    # Both decks can request the same shuffle. Retain newly computed
    # permutations only for this save, never across sessions or edits.
    shuffles={}
    for i,args in remaps:
        deck=snapshot['decks'][i]
        deck['selected_track'],deck['current_track'],deck['queued_track']=remap_cursors(*args,shuffles=shuffles)
    return snapshot


class PerformanceSession:
    def __init__(self,preferences,root,*,audio=None):
        self.cue_control=None;self.state_writer=None;self.exports=[None,None]
        self.original_preferences=deepcopy(preferences) if isinstance(preferences,dict) else {}
        self.preferences,saved,selected,mix=normalize_preferences(preferences)
        self.root=Path(root);self.audio=audio or DualAudio(self.preferences.get('output_latency_us'))
        self.controllers=[];self.files=[];self.browsers=[];self.router=None;self.source_lock=threading.RLock()
        self.bookmarks=Bookmarks(self.preferences.get('browser_bookmarks',()))
        self.prefetch=PrefetchBudget()
        self.event_lock=threading.RLock();self.pending_reset=False
        self.running=True;self.file_markers=[None,None];self.selection_restored=[False,False];self.deferred_routes=None
        self.selected_restore=[d.get('selected_track',0) for d in saved]
        self.current_restore=[d.get('current_track',d.get('selected_track',0)) for d in saved]
        self.queued_restore=[d.get('queued_track') for d in saved]
        try:
            for i,(a,prefs) in enumerate(zip(self.audio.decks,saved)):
                try:g=Geometry.from_preferences(prefs.get('geometry'))
                except (ValueError,TypeError):g=Geometry()
                c=Controls(a,lambda name,index=i:self.action(index,name),g);c.deck_index=i
                self.controllers.append(c);c.apply_record_model();c.restore(prefs)
                c.view=2 if prefs.get('view')==2 else 0
                file=FileDeck(NativeFileSource(a),media_root=self.bookmarks.root);file.prefetch=self.prefetch;self.files.append(file);c.file_deck=file
                repeat_identity=prefs.get('repeat_identity',0)
                file.configure(c.repeat,c.order,c.shuffle_seed,repeat_identity if type(repeat_identity) is int and repeat_identity>=0 else 0)
                paths=paths_from(prefs);folder=prefs.get('browser_path')
                browser=FileBrowser(folder if isinstance(folder,str) else Path(paths[0]).parent if paths else None,bookmarks=self.bookmarks)
                self.browsers.append(browser);c.browser=browser
                c.focus='pitch';c.beat_values=((None,0),(None,0))
            # The physical display calibration belongs to the panel, not a deck.
            self.copy_calibration(0)
            migration=Migration(self.controllers,selected,self.accept_scope)
            pending=self.preferences.get('session_schema')==2 and bool(migration.rows)
            self.router=SessionControls(self.controllers,selected,scene_view=self.preferences.get('scene_view'),global_ready=not pending)
            if pending:
                self.router.migration=migration
                for c in self.controllers:c.settings_migration=migration
            self.router.lights.restore(self.preferences.get('hardware_brightness'))
            try:self.audio.restore_routes(tuple(p.get('source') for p in saved),(False,False))
            except ValueError:
                self.audio.restore_routes(('analog','usb'),(False,False))
                if all(p.get('source')=='other' for p in saved) and any(p.get('vinyl_source')=='FILE' and paths_from(p) for p in saved):
                    self.deferred_routes=('other','other')
                    for c in self.controllers:c.notice='RESTORING FILE INPUT ROUTES'
                else:
                    for c in self.controllers:c.notice='UNSAFE SAVED INPUT ROUTES / ANALOG AND USB RESTORED'
            for c,a in zip(self.controllers,self.audio.decks):c.source=a.source
            # Restore shared settings once, after independent deck parameters.
            first=self.controllers[selected]
            first.audio.set(36,first.eq_type=='ISOLATOR')
            first.audio.set(39,first.hf_limiter)
            for controller in self.controllers:controller.audio.set(40,first.scratch_prediction)
            self.audio.set_mix_key(23,curve_code(first.fader_curve));self.audio.set_mix_key(24,first.values['cut_lag'])
            first.set('mix',mix);self.router.sync_shared(selected)
            for i,prefs in enumerate(saved):
                paths=paths_from(prefs);pending=prefs.get('vinyl_source')=='FILE' and bool(paths)
                self.audio.decks[i].set(25,pending)
                remembered=prefs.get('current_track',prefs.get('selected_track',0))
                self.files[i].restore_track=remembered if type(remembered) is int and remembered>=0 else 0
                if paths:self.files[i].load(paths,activate=pending,restore=True)
            self.poll_files()
            if hasattr(self.audio,'set_cue'):
                from usb_cue import CueControl
                self.cue_control=CueControl(self.audio)
        except BaseException:self.close();raise
    def reset_settings(self):
        """Restore app parameters in place; keep captured audio and playlists."""
        self.router.reset_input()
        for a in self.audio.decks:a.set(0,0);a.set(26,0)
        self.audio.restore_routes(('analog','usb'),(False,False))
        self.deferred_routes=None;self.preferences={};self.selected_restore=[0,0];self.current_restore=[0,0];self.queued_restore=[None,None];self.selection_restored=[True,True]
        for index,(c,a,file,browser) in enumerate(zip(self.controllers,self.audio.decks,self.files,self.browsers)):
            file.set_mode(False)
            fresh=Controls(a,c.action,Geometry())
            fresh.diagnostics_enabled=c.diagnostics_enabled
            c.__dict__.clear();c.__dict__.update(fresh.__dict__)
            c.deck_index=index;c.file_deck=file;c.browser=browser;c.theme_decks=self.controllers
            c.guide_navigate=self.router.guide_navigate;c.lights=self.router.lights;c.beat_values=((None,0),(None,0))
            c.apply_record_model()
            c.restore(dict(output_latency_us=6000,mix_schema=1,values={k:v for k,v in c.values.items() if k not in LIGHT_RANGES and k!='mix'}))
            c.source=a.source;file.configure(c.repeat,c.order,c.shuffle_seed)
            file.select(-file.snapshot()['selected']);c.file_info=file.snapshot()
            c.notice='ALL SETTINGS RESET / DEFAULTS RESTORED';c.preferences_dirty=True
        self.router.selected=0;self.router.scene_view=0;self.router.publish_view()
        self.controllers[0].set('mix',0);self.router.sync_shared(0)
        self.router.lights.saved.clear()
        for key,value in LIGHT_DEFAULTS.items():self.router.lights.change(key,value)
        for c in self.controllers:c.values.update(self.router.lights.values)
        self.file_markers=[None,None];self.pending_reset=False
        self.save_preferences()
    def copy_calibration(self,index):
        c=self.controllers[index]
        for other in self.controllers:
            if other is c:continue
            if (other.geometry.width_mm,other.geometry.height_mm)!=(c.geometry.width_mm,c.geometry.height_mm):
                other.geometry.width_mm=c.geometry.width_mm;other.geometry.height_mm=c.geometry.height_mm
                other.reanchor_camera_contacts()
    def cancel_source_preview(self,index):
        c=self.controllers[index]
        with self.source_lock:
            c.source_pending=c.source_cursor=None;c.source_preview_error='';c.source_manual=False;c.op_source_press=None
            if c.encoder_popup and c.encoder_popup[1]=='source':c.encoder_popup=None
    def preview_source(self,index,direction,manual=False):
        with self.source_lock:
            c=self.controllers[index];info=self.files[index].snapshot()
            if c.op_track_pending is not None:c.cancel_manual_source()
            current=c.source_cursor or ('file' if info['desired'] else self.audio.decks[index].source)
            choice=INPUT_CHOICES[(INPUT_CHOICES.index(current)+int(direction))%len(INPUT_CHOICES)]
            c.source_cursor=c.source_pending=choice;c.source_manual=manual;c.op_source_press=None
            c.source_preview_error='FEEDBACK LOOP' if choice=='other' and self.audio.decks[1-index].source=='other' and not self.files[1-index].snapshot()['mode'] else ''
            c.encoder_popup=('OP' if manual else 'RIGHT1','source',float('inf') if manual else time.monotonic()+1.4)
    def activate_source(self,index,source):
        self.deferred_routes=None
        c=self.controllers[index];a=self.audio.decks[index];file=self.files[index]
        try:
            if source=='file':
                if file.playlist is None:
                    if c.view!=3:c.open_browser()
                    return
                file.set_mode(True);c.notice='VINYL SOURCE / FILE'
            else:
                if source=='other' and self.audio.decks[1-index].source=='other' and not self.files[1-index].snapshot()['mode']:
                    raise ValueError('Both LIVE decks cannot record each other')
                same_capture=source==a.source
                prior_source=a.source
                a.switch(source,c.source_to_live)
                try:file.set_mode(False)
                except (OSError,ValueError,RuntimeError):
                    if a.source!=prior_source:a.switch(prior_source,False)
                    c.source=a.source;raise
                c.source=a.source
                if c.source_to_live and same_capture:a.set(27,1)
                c.notice='INPUT / '+('DECK '+str(2-index) if source=='other' else source.upper())+(' / TO LIVE WHEN READY' if c.source_to_live else '')
            c.preferences_dirty=True;c.source_preview_error=''
        except (OSError,ValueError) as error:
            c.route_error='FEEDBACK LOOP' if 'record each other' in str(error) else str(error).upper()[:80]
            c.source_preview_error=c.route_error;c.notice=c.route_error+' / INPUT UNCHANGED'
    def poll_sources(self,now=None):
        if getattr(self,'cue_control',None):self.cue_control.sync(self.router.current,self.controllers)
        now=time.monotonic() if now is None else now
        with self.source_lock:
            for index,c in enumerate(self.controllers):
                c.expire_track_preview(now)
                if c.source_pending is None or c.source_manual:continue
                popup=c.encoder_popup
                if popup and popup[1]=='source' and (index==self.router.selected or popup[0]=='DECK'+str(index+1)) and now<popup[2]:continue
                choice=c.source_pending;c.source_pending=None
                if popup and popup[1]=='source':c.encoder_popup=None
                self.activate_source(index,choice)
    def action(self,index,name):
        c=self.controllers[index];a=self.audio.decks[index]
        try:
            if name=='input_manual':self.preview_source(index,c.source_steps,manual=True)
            elif name=='input_hold':
                with self.source_lock:
                    if not c.operator_input_popup:return None
                    owned=(c.source_pending,)
                    if c.source_pending is not None:
                        c.source_manual=True;c.encoder_popup=('OP','source',float('inf'))
                    return owned
            elif name=='input_confirm':
                with self.source_lock:
                    if c.source_manual and c.source_pending is not None:
                        choice=c.source_pending;self.activate_source(index,choice)
                        if not c.source_preview_error:self.cancel_source_preview(index)
                        else:
                            c.source_manual=True;c.source_cursor=c.source_pending=choice;c.op_source_press=None
                            c.encoder_popup=('OP','source',float('inf'))
            elif name in ('input','input_next','input_prev','input_step'):
                direction=c.source_steps if name=='input_step' else -1 if name=='input_prev' else 1
                self.preview_source(index,direction)
            elif name=='file_start':
                self.cancel_source_preview(index)
                if self.files[index].seek_start():c.notice='FILE / START OF RECORD'
            elif name=='playlist_policy':
                self.router.globals.capture(c)
                for target,file in zip(self.controllers,self.files):
                    target.repeat=c.repeat;target.order=c.order;target.preferences_dirty=True
                    file.configure(c.repeat,c.order,target.shuffle_seed)
                c.notice='PLAYLIST / '+c.repeat+' / '+c.order;c.preferences_dirty=True
            elif name=='file_clear':
                self.cancel_source_preview(index);self.files[index].clear();c.preferences_dirty=True;c.notice='PLAYLIST CLEARED'
            elif name=='file_load':
                self.cancel_source_preview(index)
                paths=c.load_paths if c.load_paths is not None else self.browsers[index].snapshot()['selected']
                if c.load_append:self.files[index].append(paths)
                else:self.files[index].load(paths)
                c.notice='PREPARING DECK '+str(index+1)+' PLAYLIST'
            elif name in ('file_mode','file_on','file_off','live'):
                self.deferred_routes=None
                self.cancel_source_preview(index)
                file=self.files[index];enabled=not file.snapshot()['desired'] if name=='file_mode' else name=='file_on'
                if enabled and file.playlist is None:c.open_browser();return
                file.set_mode(enabled);c.preferences_dirty=True;c.notice='VINYL SOURCE / '+('FILE' if enabled else 'LIVE');return True
            elif name=='vinyl_copy_review':
                target=self.controllers[1-index];config=capture_config(c)
                c.vinyl_copy_review=dict(target=1-index,config=config,rows=review_config(target,config),error='')
                c.load_question=();c.load_yes=False;c.question_kind='vinyl_copy'
            elif name=='vinyl_copy_apply':
                review=c.vinyl_copy_review
                if review is None or review['target']!=1-index:return False
                target=self.controllers[review['target']]
                if config_busy(target):
                    review['error']='RELEASE DECK '+str(2-index)+' BEFORE COPYING';return False
                apply_config(target,review['config']);target.preferences_dirty=True
                c.notice='VINYL SETUP COPIED TO DECK '+str(2-index)
            elif name=='reset_all':
                self.pending_reset=True
            elif name=='geometry':
                c.preferences_dirty=True
                if self.router:self.copy_calibration(index)
            elif name=='save':
                return self.export_capture(index)
        except (OSError,ValueError) as error:
            c.notice=str(error).upper()[:80]
            if name in ('input','input_next','input_prev','input_step','input_manual','input_confirm','file_mode','file_on','file_off','live'):
                c.route_error='FEEDBACK LOOP' if 'record each other' in str(error) else c.notice
                c.encoder_popup=(None,'route_error',time.monotonic()+popup_duration(c,'error'))
            return False
    def export_capture(self,index):
        # The input router owns admission. Each deck has one destination
        # and at most one writer, even during a slow filesystem operation.
        audio=self.audio.decks[index]
        path=self.root/f'capture-deck{index+1}.wav'
        def feedback(label,kind='feedback'):
            title=f'DECK {index+1} / EXPORT'
            self.controllers[index].notice=title+' / '+label
            popup=(title,label,time.monotonic()+popup_duration(self.controllers[index],kind))
            for controller in self.controllers:controller.button_popup=popup
        def write(end):
            try:audio.save(path,end=end)
            except ValueError:label,kind='CAPTURE EXPIRED','error'
            except (OSError,MemoryError,OverflowError):label,kind='WAV SAVE FAILED','error'
            else:label,kind=path.name.upper()+' SAVED','detail'
            with self.event_lock:feedback(label,kind)
        with self.event_lock:
            prior=self.exports[index]
            if prior and prior.is_alive():
                feedback('ALREADY SAVING')
                return False
            end=audio.capture_end()
            if not end:
                feedback('NO CAPTURE YET','error')
                return False
            worker=threading.Thread(target=write,args=(end,),name=f'capture-{index+1}')
            try:worker.start()
            except (RuntimeError,MemoryError):
                feedback('WAV SAVE FAILED','error')
                return False
            self.exports[index]=worker
            feedback('SAVING WAV')
            return True

    def frame_states(self,beats=None,profile=None):
        # The restored playlist may have finished while preparing artwork.
        # Sample it for the first visible frame just as for every later one.
        if profile is not None:start=time.perf_counter()
        frame=Status(),Status()
        self.poll_files(beats,frame)
        if profile is not None:split=time.perf_counter()
        states=self.audio.frame_states(frame)
        if profile is not None:
            profile.update(poll_files_ms=(split-start)*1000,
                           poll_states_ms=(time.perf_counter()-split)*1000)
        for controller in self.controllers:
            controller.monitor_decks=self.controllers;controller.deck_states=states
        return states

    def poll_files(self,beats=None,frame=None):
        for i,(c,file) in enumerate(zip(self.controllers,self.files)):
            previous=c.file_info
            c.file_info=file.snapshot() if frame is None else file.snapshot(frame[i])
            info=c.file_info
            if beats is not None and (bool(previous.get('mode'))!=bool(info['mode']) or
                    info['mode'] and (previous.get('epoch')!=info['epoch'] or previous.get('current')!=info['current'])):
                beats.file_changed(i)
            marker=(info['paths'],info['mode'],info['selected'],info['phase'],info['repeat'],info['order'],info['seed'],info['repeat_identity'],info['error'],info.get('queued_track'),info.get('current'))
            prior=self.file_markers[i]
            if marker!=prior:
                if info['error'] and (prior is None or prior[8]!=info['error']):
                    c.notice=info['error'].upper()[:80];c.encoder_popup=(None,'file_error',time.monotonic()+popup_duration(c,'error'))
                elif not info['error'] and c.encoder_popup and c.encoder_popup[1]=='file_error':c.encoder_popup=None
                if prior is not None and prior[1]!=info['mode']:c.cancel_record_contacts();c.cancel_track_preview()
                if info['names'] and not self.selection_restored[i]:
                    selected=self.selected_restore[i]
                    selected=max(0,min(len(info['names'])-1,selected)) if type(selected) is int else info['selected']
                    file.select(selected-info['selected'])
                    self.selection_restored[i]=True
                    queued=getattr(self,'queued_restore',[None,None])[i]
                    if type(queued) is int and 0<=queued<len(info['names']):
                        file.select(queued-selected);file.confirm_selected('QUEUE NEXT');file.select(selected-queued)
                    if hasattr(self,'queued_restore'):self.queued_restore[i]=None
                    c.file_info=file.snapshot() if frame is None else file.snapshot(frame[i])
                self.file_markers[i]=marker;c.preferences_dirty=True
        if self.deferred_routes is not None:
            states=[file.snapshot() for file in self.files]
            if any(info['mode'] for info in states):
                try:self.audio.restore_routes(self.deferred_routes,tuple(bool(info['mode']) for info in states))
                except ValueError:return
                self.deferred_routes=None
                for c,a in zip(self.controllers,self.audio.decks):
                    c.source=a.source;c.preferences_dirty=True;c.notice='FILE INPUT ROUTES RESTORED'
            elif not any(info['phase']=='LOADING' for info in states):
                self.deferred_routes=None
                for c in self.controllers:c.notice='FILE INPUT NOT READY / SAFE INPUT ROUTES KEPT'
    def preference_value(self):
        return resolve_cursors(*self._preference_snapshot())
    def _preference_snapshot(self):
        values=[];remaps=[]
        for i,(c,browser) in enumerate(zip(self.controllers,self.browsers)):
            info=c.file_info
            if getattr(self,'selection_restored',(True,True))[i]:
                positions=(info['selected'],info.get('current',info['selected']),info.get('queued_track'))
                selected,current,queued=positions
                # A pending shuffle can require two full playlist sorts.
                # Capture only the inputs here, while input is locked.
                remaps.append((i,(len(info['paths']),info.get('order',c.order),
                    info.get('seed',c.shuffle_seed),c.order,c.shuffle_seed,positions,info.get('indices'))))
            else:
                selected,current,queued=self.selected_restore[i],self.current_restore[i],self.queued_restore[i]
            # Global fields are saved once below. Only project deck-owned
            # settings here, including values shared with older schemas.
            geometry={k:v for k,v in c.geometry.__dict__.items() if k!='record_angle'}
            if c.pending_zoom_compensation is not None:
                geometry['zoom_compensation']=c.pending_zoom_compensation
            deck=strip(dict(
                hand_follow=c.hand_follow,tracking=c.tracking,cartridge=c.cartridge,
                settings_page=c.settings_page,source_to_live=c.source_to_live,live_guard=c.live_guard,
                shuffle_seed=c.shuffle_seed,repeat_identity=info.get('repeat_identity',0),
                radius_lock=c.radius_lock,pitch_range=c.pitch_range,mix_schema=1,
                source=self.deferred_routes[c.deck_index] if self.deferred_routes else c.source,
                combined_camera=dict(zoom=c.combined_zoom,pan_x=c.combined_pan_x,pan_y=c.combined_pan_y),
                fader_mode='MIX',values={k:v for k,v in c.values.items() if k not in LIGHT_RANGES},
                geometry=geometry,record_angle=c.geometry.record_angle,performance_view=0,
                view=c.browser_return if c.view==3 else c.view,vinyl_source='FILE' if info['desired'] else 'LIVE',
                browser_path=str(browser.saved_path()),selected_track=selected,
                current_track=current,queued_track=queued))
            # The paths are immutable strings. Copy their container once,
            # after projecting the deck settings, while input is locked.
            deck['playlist_paths']=list(info['paths'] or info.get('requested_paths',()))
            values.append(deck)
        return dict(session_schema=4,global_settings=deepcopy(self.router.globals.data),browser_bookmarks=self.bookmarks.value() if hasattr(self,'bookmarks') else [],
            decks=values,selected_deck=self.router.selected,scene_view=self.router.scene_view,
            session_mix=self.audio.mix,hardware_brightness=dict(self.router.lights.saved)),remaps
    def backup_scope_preferences(self):
        if not self.original_preferences or self.original_preferences.get('session_schema')==4:return
        data=(json.dumps(self.original_preferences,sort_keys=True,indent=2)+'\n').encode()
        path=self.root/('geometry-before-global-files-'+hashlib.sha256(data).hexdigest()[:12]+'.json')
        if path.exists():
            if path.read_bytes()!=data:raise OSError('Migration backup differs')
            return
        temporary=None
        try:
            with tempfile.NamedTemporaryFile(dir=self.root,prefix='.global-settings-',delete=False) as out:
                temporary=Path(out.name);out.write(data);out.flush();os.fsync(out.fileno())
            os.replace(temporary,path)
        finally:
            if temporary is not None:temporary.unlink(missing_ok=True)
    def accept_scope(self,index):
        migration=self.router.migration
        if migration is None:return
        try:self.backup_scope_preferences()
        except OSError:
            migration.error='BACKUP FAILED / ORIGINAL SETTINGS KEPT';return
        self.router.adopt_globals(deepcopy(migration.candidates[index]))
    def start_persistence(self):
        if self.state_writer is None:self.state_writer=JsonStateWriter(self.root)
    def poll_persistence(self):
        writer=getattr(self,'state_writer',None)
        if writer is None:return
        failures=writer.poll_errors()
        if failures:
            with self.event_lock:
                if 'preferences' in failures:
                    for c in self.controllers:c.preferences_dirty=True
                self.router.current.notice=('SAVE FAILED / '+next(iter(failures.values()))).upper()[:80]
    def save_preferences(self,*,background=False):
        if not self.router.global_ready:return
        try:
            # Capture once under the input lock; never hold it across I/O or a
            # synchronous flush. Later input edits retain their own dirty flag.
            with self.event_lock:
                value,remaps=self._preference_snapshot()
                for c in self.controllers:c.preferences_dirty=False
            def prepare():
                resolve_cursors(value,remaps)
                self.backup_scope_preferences()
            writer=getattr(self,'state_writer',None)
            if writer is None:
                prepare()
                from state_writer import atomic_json
                atomic_json(self.root/'geometry.json',value)
            else:
                generation=writer.submit_preferences(value,before=prepare)
                if not background:writer.flush('preferences',generation)
            return True
        except (OSError,ValueError,TypeError,RuntimeError) as error:
            for c in self.controllers:c.preferences_dirty=True
            self.router.current.notice=('SAVE FAILED / '+str(error)).upper()[:80]
            return False
    def close(self):
        self.running=False
        if self.router:self.router.reset_input()
        for export in getattr(self,'exports',()):
            if export:export.join()
        for file in self.files:file.close()
        for browser in self.browsers:browser.close()
        if getattr(self,'cue_control',None):self.cue_control.close()
        self.audio.close()
        writer=getattr(self,'state_writer',None)
        if writer is not None:writer.close();self.poll_persistence()


def file_state(info):
    value={key:info.get(key) for key in ('mode','phase','loading','error','selected','current','position','last_position','frames','first','end','capacity','track_start','track_end','has_next','repeat','order','seed','repeat_identity','requested_repeat','requested_order','logical_position','queued_track','queued_ready','queued_name','work','publication_batch_frames','publish_batches')}
    value['tracks']=len(info['names']);return value

def browser_navigation(c):
    if c.view!=3 or not c.browser:return None
    state=c.browser.snapshot()
    return dict(cursor=state['cursor'],action=state['action'],entries=len(state['entries']),selected=len(state['selected']),loading=state['loading'],depth=len(state['path'].parts),favourites=state['favourites'],bookmarks=state['bookmark_count'],bookmarked=state['bookmarked'],error=state['error'])

def deck_state(c,s):
    from cue_marker import snapshot
    wave=snapshot(c.audio)
    # The controller replaces this record on lift. Its timestamp lets a
    # diagnostic reader distinguish a new handoff from the previous one.
    release=c.last_release if c.diagnostics_enabled else None
    return dict(last_release=dict(release) if release else None,
        manual_tempo=c.tap_tempo.snapshot(),tempo_popup=c.tempo_popup,cue=dict(valid=bool(wave.cue_valid),position=wave.cue_position,head=wave.vinyl_head,oldest=getattr(wave,'oldest',0),written=getattr(wave,'written',0),last_action=c.last_cue_action),scratch_prediction_offset=getattr(s,'scratch_prediction_offset',0),scratch_prediction_active=bool(getattr(s,'scratch_prediction_active',False)),hf_reduction_db=getattr(s,'hf_reduction_db',0),cartridge=c.cartridge,tracking=c.tracking,scratch_guide=c.scratch_guide,radius_lock=c.radius_lock,locked_radius_mm=c.locked_radius_mm,operator_motion=dict(events=c.operator_events,steps=c.operator_steps,travel=c.operator_travel),hand_follow=c.hand_follow,hand_follow_active=('OBSERVER' if getattr(s,'hand_follow_active',False) else 'CURRENT'),motion_profile=c.hand_follow,deck=c.deck_index+1,eq_type=c.eq_type,scratch_prediction=c.scratch_prediction,hf_limiter=c.hf_limiter,encoder_bank=c.encoder_bank,source=c.source,source_preview=c.source_pending,source_preview_manual=c.source_manual,source_cursor=c.source_cursor,source_preview_error=c.source_preview_error,operator_track_pending=c.op_track_pending,label=c.label,vinyl_color=c.vinyl_color,marker_style=c.marker_style,marker_position=c.marker_position,scope_style=c.scope_style,hardware_brightness=dict(c.lights.values) if c.lights else {},hardware_brightness_errors=dict(c.lights.errors) if c.lights else {},marker_picker=c.marker_picker,visual_quality=c.visual_quality,black_vinyl=c.black_vinyl,end_warning=c.end_warning,source_to_live=c.source_to_live,visuals_linked=c.visuals_linked,link_scope_layout=c.link_scope_layout,link_scope_gain=c.link_scope_gain,link_scope_window=c.link_scope_window,file=file_state(c.file_info),playing=bool(s.playing),held=bool(s.held),
        position=s.position,velocity=s.velocity,rotation=s.rotation,motor_velocity=s.motor_velocity,nudge_pressure=s.nudge_pressure,nudge_load=s.nudge_load,push_pressure=s.push_pressure,platter_held=bool(s.platter_held),
        motion_recovery={key:getattr(s,key,0) for key in ('motion_extensions','motion_added_frames','motion_max_extension')},
        live_edge=dict(enabled=bool(getattr(s,'live_guard_enabled',False)),active=bool(getattr(s,'live_guard_active',False)),requested_rate=getattr(s,'live_requested_rate',0),effective_rate=getattr(s,'live_effective_rate',0)),
        captured=s.captured,played=s.played,xruns=s.xruns,error=s.error.decode(errors='replace'),boundary=s.boundary,
        capacity_seconds=s.capacity_seconds,seconds=s.seconds,lag_seconds=s.lag_seconds,
        contacts=len(c.contacts),values=dict(c.values),last_setting=dict(c.last_setting),quick_setting_popup=c.quick_setting_popup,view=c.view,settings_page=c.settings_page,settings_level=c.settings_level,settings_index=c.settings_index,settings_focus=c.focus,encoder_overlay=c.encoder_overlay,button_popups=c.button_popups,popup_time=c.popup_time,screen_saver=c.screen_saver,screen_saver_type=c.screen_saver_type,screen_saver_leds=c.screen_saver_leds,button_popup=c.button_popup,load_question=c.load_question is not None,question_kind=c.question_kind,vinyl_copy_review=c.vinyl_copy_review,load_yes=c.load_yes,ask_load=c.ask_load,invert_pan=c.invert_pan,browser_navigation=browser_navigation(c),
        control_guide=dict(open=bool(c.help and c.view==0),live=bool(c.help and c.view==0 and c.guide_live),selection=c.guide_selected,shift=bool(c.shift or c.guide_shift)),
        pitch_range=c.pitch_range,pending_zoom_compensation=c.pending_zoom_compensation,camera_family=c.camera_family,combined_camera=dict(zoom=c.combined_zoom,pan_x=c.combined_pan_x,pan_y=c.combined_pan_y),geometry=dict(c.geometry.__dict__,zoom=c.zoom_value,physical_zoom=c.geometry.zoom))

def service_session(session,capture_health,now):
    """Maintain autosave, input warnings and About even without reports."""
    session.poll_persistence()
    if any(c.preferences_dirty for c in session.controllers):session.save_preferences(background=True)
    shared=session.audio.status()
    streams={name:{key:getattr(stream,key) for key,_ in stream._fields_} for name,stream in zip(('output','analog','usb'),shared.stream)}
    health=capture_health.update(streams,now)
    output=shared.stream[0]
    main_stats=(bool(output.active),output.buffer,output.xruns)
    for controller in session.controllers:
        controller.capture_health=health
        controller.main_stats=main_stats
    return shared,streams,health


def configure_diagnostics(session,display,enabled):
    """Stop recording without disturbing the current input or transport."""
    from input_trace import InputTrace
    with session.event_lock:
        session.router.input_trace=InputTrace() if enabled else None
        for controller in session.controllers:
            controller.diagnostics_enabled=enabled
            controller.last_cue_action=controller.last_release=None
            controller.operator_events=controller.operator_steps=controller.operator_travel=0
        for file in session.files:
            file.diagnostics_enabled=enabled
            file.source.diagnostics_enabled=enabled
    session.audio.set_diagnostics(enabled)
    display.profile={} if enabled else None


def main(display=None):
    from loading import report as boot_progress,complete as boot_complete
    boot_progress(.08,'READING THE SAVE GAME')
    from artwork import PhysicalArtwork
    from performance_batch import PerformanceDisplay
    from cutglass import draw
    from screen_saver_visuals import SaverVisuals
    root=Path(os.environ.get('GR2_APP_ROOT',Path.home()/'.local/share/cutglass-gr2'))/'data';root.mkdir(parents=True,exist_ok=True)
    try:preferences=json.loads((root/'geometry.json').read_text())
    except (OSError,ValueError):preferences={}
    boot_progress(.12,'CONNECTING THE DECKS')
    session=PerformanceSession(preferences,root);d=display;beats=None;worker=None;diagnostic_worker=None
    capture=[False];diagnostic=[False];diagnostic_path=[''];previous_present=None
    from frame_profile import FrameProfile,SlowFrameTrace,FramePacer,InputProfile,RuntimeProfile
    runtime_profile=input_profile=None
    pacer=FramePacer();frames=FrameProfile();slow_frames=None;trace_report=0
    try:
        placement=ProcessingLayout()
        session.start_persistence()
        visuals=SaverVisuals()
        if d is None:d=PerformanceDisplay()
        reporting=session.state_writer.reporting
        configure_diagnostics(session,d,reporting)
        if reporting:runtime_profile=RuntimeProfile();input_profile=InputProfile();slow_frames=SlowFrameTrace()
        from performance_batch import prepare as prepare_batch
        prepare_batch(d)
        from menu_cache import MenuCache,OverlayCache
        d.menu_cache=MenuCache(d,session.event_lock)
        from menu_transition import MenuPresentation
        d.menu_presentation=MenuPresentation(d,session.router.menu_motion)
        d.encoder_cache=OverlayCache(d,opaque=True)
        d.fader_cache=OverlayCache(d,name="fader",opaque=True)
        d.header_cache=OverlayCache(d,name="header",opaque=True)
        boot_progress(.16,'WAKING THE SOUND CHIPS')
        d.audio=session.audio.decks[0]
        from saver_art import prepare as prepare_saver_art
        prepare_saver_art(d)
        from record_angle import prepare_guide
        prepare_guide(d)
        for audio in session.audio.decks:
            if audio.stable_waveforms_ready and d.renderer_info['name']=='software':audio.scope_grid=audio.software_grid
            audio.prepare_scratch_markers();audio.prepare_pixel_strobes();audio.prepare_theme_chassis()
            from visual_review import REQUESTED
            if REQUESTED:audio.prepare_reference_surface();audio.prepare_print_surface()
            if d.record_atlas_supported:audio.prepare_record_surface()
        # Cache each record size before starting I/O; deck changes reuse textures.
        d.gpu_initial=tuple((ctrl.label,ctrl.geometry.radius,ctrl.vinyl_color=='BLACK') for ctrl in session.controllers)
        d.artwork_cache={}
        for size in (7,10,12):
            g=Geometry(**session.controllers[0].geometry.__dict__);g.size=size
            d.artwork_cache[size]=PhysicalArtwork(d,g)
        boot_progress(.92,'FRAMING THE STAGE')
        atlas_count=sum(art.atlas is not None for art in d.artwork_cache.values())
        d.renderer_info['record_surface']='atlas' if atlas_count==len(d.artwork_cache) else 'mixed' if atlas_count else 'layered'
        d.physical_artwork=d.artwork_cache[session.router.current.geometry.size]
        # Prepare the first complete scene, including renderer resources,
        # before audio starts. Subsequent label choices reuse cached textures.
        boot_progress(.95,'READYING THE SOUND')
        from tempo_model import AnalysisBudget
        budget=AnalysisBudget(placement.display,diagnostics=reporting)
        beats=DeckBeatCounters(session,analysis_cpu=placement.analysis,budget=budget,autostart=False)
        states=session.frame_states()
        session.prefetch.start_playback(time.monotonic(),session.controllers)
        # Cache-only. No arrivals or worker threads exist before first draw.
        beats.refresh_files()
        values,hints=beats.display()
        session.router.update_tempos(values,hints=hints)
        index=session.router.selected;d.audio=session.audio.decks[index]
        d.menu_presentation.prepare_guide(session.controllers[index],unpublished=True)
        draw(d,session.controllers[index],states[index],(states[index].rotation*math.tau)%math.tau)
        d.present()
        placement.start_workers()
        beats.start();session.audio.start()
        feed=Feed(session.router) if 'GR2_LAUNCHER_INPUT_FD' in os.environ else None
        def input_loop():
            import select
            buffered=False
            try:
                while session.running:
                    ready=buffered or bool(select.select([feed.socket],[],[],session.router.grip_wait())[0])
                    profile=input_profile
                    if profile:started=time.perf_counter();cpu=time.thread_time()
                    buffered=feed.poll(limit=32,event_lock=session.event_lock,readable=ready)
                    if profile and profile is input_profile:
                        profile.add(time.perf_counter()-started,time.thread_time()-cpu,
                            feed.lock_seconds,feed.lights_seconds,feed.read_seconds,
                            feed.decode_seconds,feed.handler_seconds,feed.message_count)
            except (OSError,RuntimeError) as error:
                with session.event_lock:
                    session.router.current.notice=str(error);session.router.reset_input();session.running=False
        worker=threading.Thread(target=input_loop,daemon=True) if feed else None
        if worker:worker.start()
        signal.signal(signal.SIGTERM,lambda *_:setattr(session,'running',False))
        signal.signal(signal.SIGUSR1,lambda *_:capture.__setitem__(0,reporting))
        processing_layout=placement.finish()
        budget.display_cpu=placement.display
        boot_complete()
        signal.signal(signal.SIGUSR2,lambda *_:diagnostic.__setitem__(0,reporting))
        def save_diagnostics(index,trace):
            try:
                directory=root/'work'/'runtime'/'diagnostics'/str(time.monotonic_ns());c=session.controllers[index]
                meta=session.audio.decks[index].diagnostics(directory)
                meta.update(selected_deck=index+1,geometry=dict(c.geometry.__dict__),view=c.view,source=c.source,values=dict(c.values))
                write_metadata(directory/'metadata.json',meta,trace);diagnostic_path[0]=str(directory)
            except (OSError,ValueError) as error:diagnostic_path[0]='ERROR: '+str(error)
        report=0;capture_health=CaptureHealth();deck_run=0
        placement.prioritize_display()
        # Limit the wait behind Python analysis/report work and yield quickly
        # to a new input event even during an expensive frame.
        import sys
        switch_interval=sys.getswitchinterval()
        sys.setswitchinterval(min(switch_interval,.001))
        if reporting:runtime_profile.start()
        first_minute_end=time.monotonic()+60
        while session.running:
            frame_start=time.perf_counter()
            if not d.events():break
            if reporting and not session.state_writer.reporting:
                reporting=False
                budget.diagnostics_enabled=False
                capture[0]=diagnostic[0]=False
                runtime_profile.close()
                runtime_profile=input_profile=slow_frames=None
                configure_diagnostics(session,d,False)
                frames=FrameProfile();deck_run=0
            if reporting:
                d.profile.update(report_ms=0,screenshot_ms=0,deck1_ms=0,deck2_ms=0,artwork_ms=0,
                                 waveform_ms=0,scope_draw_ms=0,surface_prepare_ms=0,surface_submit_ms=0,
                                 gpu_upload_ms=0,chassis_ms=0,pressing_ms=0,strobe_prepare_ms=0,
                                 strobe_submit_ms=0,deck_detail_ms=0)
            if session.pending_reset:
                with session.event_lock:session.reset_settings()
            now=time.monotonic();session.router.advance_view_slide(now)
            if reporting:source_start=time.perf_counter()
            session.poll_sources(now)
            if reporting:files_start=time.perf_counter()
            states=session.frame_states(beats,d.profile if reporting else None)
            if reporting:states_done=time.perf_counter()
            index=session.router.selected;c=session.controllers[index];a=session.audio.decks[index];d.audio=a
            s=states[index]
            # A burst of contact events must not block drawing. Only refresh
            # housekeeping when the router is between input batches.
            sleeping=session.router.saver.active
            if session.event_lock.acquire(blocking=False):
                try:
                    session.router.menu_motion.sync(session.router.presentation_view,now)
                    values,hints=beats.display()
                    session.router.update_tempos(values,hints=hints)
                    sleeping=session.router.saver.update(c.screen_saver,now)
                finally:session.event_lock.release()
            if reporting:
                # Subsets of poll_ms. Wall time includes waits for workers.
                poll_done=time.perf_counter()
                d.profile.update(poll_setup_ms=(source_start-frame_start)*1000,
                                 poll_sources_ms=(files_start-source_start)*1000,
                                 poll_housekeeping_ms=(poll_done-states_done)*1000,
                                 poll_ms=(poll_done-frame_start)*1000)
            if sleeping:visuals.draw(d,c,now,session.router.saver.last_activity)
            else:
                visuals.reset();draw(d,c,s,(s.rotation*math.tau)%math.tau)
            if reporting:draw_finished=time.perf_counter()
            if capture[0]:
                target=root/'work'/'runtime'/'captures'/'screen.ppm';target.parent.mkdir(parents=True,exist_ok=True)
                d.screenshot(target);capture[0]=False
                d.profile['screenshot_ms']=(time.perf_counter()-draw_finished)*1000
            if diagnostic[0] and (diagnostic_worker is None or not diagnostic_worker.is_alive()):
                diagnostic[0]=False;diagnostic_worker=threading.Thread(target=save_diagnostics,args=(index,session.router.input_trace),daemon=True);diagnostic_worker.start()
            if now-report>1:
                if reporting:report_start=time.perf_counter()
                report=now
                shared,streams,health=service_session(session,capture_health,now)
                if reporting:
                    rendering=dict(d.renderer_info,stages=dict(d.profile))
                    deck_snapshots=[deck_state(ctrl,status) for ctrl,status in zip(session.controllers,states)]
                    state=dict(deck_snapshots[index])
                    state.update(usb_cue=session.cue_control.snapshot if session.cue_control else {},screen_saver_lighting=session.router.saver_lighting.state(),screen_saver_visual=visuals.state(),screen_saver_active=session.router.saver.active,panel_leds=dict(feed.leds or {}) if feed else {},processing_layout=processing_layout,input_health=health,scene_view=session.router.scene_view,selected_deck=index+1,decks=deck_snapshots,contacts=len(session.router.contacts),
                        session_schema=4 if session.router.global_ready else 2,settings_migration=dict(choice=session.router.migration.choice,rows=session.router.migration.rows,page=session.router.migration.page) if session.router.migration else None,buffer_bytes=session.audio.policy['total_history_bytes'],total_ram_bytes=session.audio.policy['total_bytes'],
                        audio_io=streams,audio_timing=session.audio.timing(),xruns=sum(stream.xruns for stream in shared.stream),mix_actual=shared.mix,
                        crossfader=dict(physical_position=c.previous,pickup=c.pickup,target=c.values['mix'],curve=c.fader_curve,cut_lag_mm=session.audio.lag,deck1_gain=shared.deck1_gain,deck2_gain=shared.deck2_gain),
                        reduction_db=s.reduction_db,clipped=shared.clipped,clipping=bool(shared.clipping),limited=shared.limited,limiting=bool(shared.limiting),
                        transport_bar=c.transport_bar,fader_bar=c.fader_bar,encoder_overlay=c.encoder_overlay,button_popups=c.button_popups,popup_time=c.popup_time,screen_saver=c.screen_saver,screen_saver_type=c.screen_saver_type,screen_saver_leds=c.screen_saver_leds,monitor_layout=c.monitor_layout,scope_style=c.scope_style,theme=c.theme,cartridge=c.cartridge,
                        output_latency_us=c.output_latency_us,beat_values=c.beat_values,automatic_beat_values=beats.values,tempo_tracking=getattr(beats,'tracking',()),tempo_model=getattr(beats,'model_status',[]),beats_enabled=c.beats,rendering=rendering,diagnostic_path=diagnostic_path[0])
                    state.update(tempo_deferred=budget.reason,snapshot_monotonic=now,state_writer=session.state_writer.snapshot())
                    session.state_writer.submit_status(state,frames)
                    if now-trace_report>=5:
                        trace=slow_frames.take();trace_report=now
                        if trace is not None:session.state_writer.submit_trace(trace)
                    d.profile['report_ms']=(time.perf_counter()-report_start)*1000
            present_start=time.perf_counter();d.present();present_done=time.perf_counter()
            if reporting:runtime_profile.sample(d.profile)
            if not sleeping and d.menu_presentation.frame_panel==0 and not d.menu_presentation.frame_transition:
                deck_run+=1
            elif deck_run:
                last=deck_view_stats(frames,deck_run)
                for controller in session.controllers:controller.last_deck_stats=last
                deck_run=0
            if previous_present is not None:
                interval=present_done-previous_present
                busy=any(ctrl.file_info['loading'] or ctrl.file_info.get('worker_busy',False) for ctrl in session.controllers)
                contact=any(ctrl.contacts for ctrl in session.controllers)
                stamp=time.monotonic()
                pressure=budget.frame(stamp,interval,present_start-frame_start,contact,busy,sum(st.xruns for st in states))
                session.prefetch.frame(stamp,contact,pressure)
                if not reporting:
                    # About only needs the intervals from the last deck view.
                    frames.frames.append((interval,))
                else:
                    if feed:input_profile.sample(d.profile)
                    frames.add(interval,draw_finished-frame_start,present_done-present_start,d.profile)
                    slow_frames.record(interval,draw_finished-frame_start,present_done-present_start,d.profile,
                        lambda:dict(early=now<first_minute_end,file_busy=busy,theme=c.theme,quality=c.visual_quality,view=session.router.scene_view,
                            panel=None if sleeping else d.menu_presentation.frame_panel,
                            transition=not sleeping and d.menu_presentation.frame_transition,saver=sleeping,
                            input_polls=input_profile.polls,input_messages=input_profile.messages,
                            contacts=len(session.router.contacts),xruns=[int(st.xruns) for st in states],
                            writer={key:value for key,value in session.state_writer.snapshot().items() if key!='errors'},
                            files=[dict(work=ctrl.file_info.get('work',{}),batch_frames=ctrl.file_info.get('publication_batch_frames'),
                                        publish_batches=ctrl.file_info.get('publish_batches'),loading=ctrl.file_info['loading'],
                                        lookahead_seconds=(ctrl.file_info['end']-ctrl.file_info['position'])/48000) for ctrl in session.controllers]),time.monotonic())
            previous_present=present_done
            if not d.renderer_info['flags']&4:
                delay=pacer.delay(frame_start,time.perf_counter())
                if delay>0:time.sleep(delay)
    finally:
        if runtime_profile:runtime_profile.close()
        if 'switch_interval' in locals():sys.setswitchinterval(switch_interval)
        session.running=False
        if worker:worker.join()
        if diagnostic_worker:diagnostic_worker.join()
        if beats:beats.close()
        session.poll_files();session.save_preferences();session.close()
        if d and display is None:d.close()
