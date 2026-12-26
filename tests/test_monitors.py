# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import monitor_rects,lower_bars_top
from monitors import draw_monitors
from palette import deck_palette
from test_controls import Audio


class Tests(unittest.TestCase):
    def test_source_aligned_windows_keep_deck_and_orientation_ownership(self):
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)];reads=[];draws=[]
        for index,deck in enumerate(decks):
            deck.audio.stable_waveforms_ready=True;deck.values['scope_time']=(512,8192)[index];deck.beats=False
            def window(frames,columns,index=index):
                reads.append((index,frames,columns))
                return ('grid',index),SimpleNamespace(written=5000,vinyl_head=4000)
            deck.audio.stable_scopes=window
            deck.audio.scopes=lambda *a,**k:self.fail('Unexpected legacy waveform read')
        d=SimpleNamespace(profile={},rect=lambda *a:None,line=lambda *a:None,text=lambda *a:None,
                          fast_stable_scope=lambda *a:draws.append(a))
        c=decks[0];c.monitor_decks=decks;c.beats=False
        for layout in ('HORIZONTAL L/R','HORIZONTAL STACKED','VERTICAL LEFT','VERTICAL RIGHT','VERTICAL L/R'):
            c.monitor_layout=layout;reads.clear();draws.clear()
            with patch('monitors.waiting_source',return_value=False),patch('monitors.track_warning',return_value=None):
                draw_monitors(d,c,deck_palette(c.theme))
            self.assertEqual([r[:2] for r in reads],[(0,512),(1,8192)])
            self.assertEqual([r[1] for r in draws],[('grid',0),('grid',1)])
            self.assertEqual([r[0] for r in draws],[deck.audio for deck in decks])
            self.assertEqual([r[-1] for r in draws],[True,True] if layout.startswith('VERTICAL') else [deck_palette(c.theme)['live'],deck_palette(c.theme)['vinyl']])

    def test_source_switch_during_peak_read_suppresses_stale_route_and_wait(self):
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)]
        for i,deck in enumerate(decks):
            deck.deck_index=i
            deck.source='usb'
            deck.capture_health={'usb':{'waiting':True}}
            deck.file_info.update(mode=bool(i),epoch=7)
            deck.audio.stable_waveforms_ready=True
            def window(*args,index=i):
                return None,SimpleNamespace(written=0,vinyl_head=70000,file_epoch=8,file_mode=not index)
            deck.audio.stable_scopes=window
        c=decks[0];c.monitor_decks=decks;c.beat_values=((120,1),(90,1))
        words=[]
        d=SimpleNamespace(profile=None,rect=lambda *args:None,line=lambda *args:None,
                          text=lambda x,y,word,*a:words.append(word),fast_stable_scope=lambda *a:None)
        for layout in ('HORIZONTAL L/R','VERTICAL LEFT'):
            words.clear();c.monitor_layout=layout
            draw_monitors(d,c,deck_palette(c.theme))
            self.assertIn('FILE' if layout.startswith('V') else 'DECK1 / FILE',words)
            self.assertIn('LIVE' if layout.startswith('V') else 'DECK2 / LIVE',words)
            self.assertNotIn('WAIT',words)
            self.assertNotIn('USB',' '.join(words))
            self.assertEqual(words.count('-- BPM'),2)

    def test_new_file_peaks_never_inherit_previous_end_mask_or_countdown(self):
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)]
        reads=[];words=[];fills=[]
        def window(frames,columns,info):
            reads.append((info['epoch'],info['position']))
            return None,SimpleNamespace(written=0,vinyl_head=70000,file_epoch=20,file_mode=True)
        for i,deck in enumerate(decks):
            deck.audio.stable_waveforms_ready=True;deck.audio.stable_scopes=window
            deck.file_info.update(mode=True,epoch=10+i,position=100+i,end=200,track_end=200)
            deck.beats=False
        c=decks[0];c.monitor_decks=decks
        d=SimpleNamespace(profile={},rect=lambda *args:fills.append(args),line=lambda *a:None,
                          text=lambda x,y,word,*a:words.append(word),fast_stable_scope=lambda *a:None)
        for layout in ('HORIZONTAL L/R','VERTICAL LEFT'):
            c.monitor_layout=layout;reads.clear();fills.clear()
            with patch('monitors.waiting_source',return_value=False),patch('monitors.track_warning') as warning:
                draw_monitors(d,c,deck_palette(c.theme))
            self.assertEqual(reads,[(10,100),(11,101)])
            warning.assert_not_called()
            # Only the two panel backgrounds and their top strips.
            self.assertEqual(len(fills),4)

    def test_linked_edit_during_first_peak_read_applies_to_both_lanes_next_frame(self):
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)]
        reads=[];gains=[];words=[]
        def window(frames,columns):
            reads.append(frames)
            for deck in decks:deck.values.update(scope_time=9600,scope_gain=2.)
            return None,SimpleNamespace(written=50000,vinyl_head=20000)
        for deck in decks:
            deck.values.update(scope_time=4800,scope_gain=.5)
            deck.audio.stable_waveforms_ready=True;deck.audio.stable_scopes=window
            deck.beats=False
        c=decks[0];c.monitor_decks=decks;c.monitor_layout='VERTICAL LEFT'
        d=SimpleNamespace(profile={},rect=lambda *a:None,line=lambda *a:None,
                          text=lambda x,y,word,*a:words.append(word),
                          fast_stable_scope=lambda *a:gains.append(a[6]))
        with patch('monitors.draw_marks') as marks,patch('monitors.waiting_source',return_value=False):
            for _ in range(2):draw_monitors(d,c,deck_palette(c.theme))
        self.assertEqual(reads,[4800,4800,9600,9600])
        self.assertEqual([call.args[3] for call in marks.call_args_list],reads)
        self.assertEqual(gains,[.5,.5,2.,2.])
        for word in ('100.0MS','200.0MS','0.50X','2.00X'):self.assertEqual(words.count(word),2)

    def test_compact_stacked_content_fits_each_lane_with_all_feedback(self):
        class Drawing:
            def __init__(self):self.profile={};self.lane=None;self.headers=[];self.words=[];self.scopes=0
            def bounds(self,x,y,w,h):
                left,top,width,height=self.lane
                assert w>=0 and h>=0,(w,h)
                assert left<=x<=x+w<=left+width,(x,w,self.lane)
                assert top<=y<=y+h<=top+height,(y,h,self.lane)
            def rect(self,x,y,w,h,color):
                if w==496 and h in (38,39):self.lane=(x,y,w,h)
                self.bounds(x,y,w,h)
            def alpha_rect(self,x,y,w,h,*args):self.bounds(x,y,w,h)
            def line(self,points,color):
                for x,y in points:self.bounds(x,y,0,0)
            def text(self,x,y,text,color,scale=2):
                self.bounds(x,y,len(text)*6*scale,7*scale);self.words.append(text)
                if y==self.lane[1]+5:self.headers.append((y,x,x+len(text)*6*scale))
            def fast_simple_scope(self,audio,peaks,left,top,width,height,gain,color):
                self.bounds(left,top,width,height);self.scopes+=1
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)]
        for i,c in enumerate(decks):
            c.deck_index=i;c.audio.scopes=lambda count,columns,**kw:(None,[0]*columns*4,SimpleNamespace(written=9999,vinyl_head=5000))
        c=decks[0];c.monitor_decks=decks;c.monitor_layout='HORIZONTAL STACKED';c.beats=True;c.beat_values=((123.4,1),(98.7,1))
        for fader in (False,True):
            for transport in (False,True):
                c.fader_bar=fader;c.transport_bar=transport
                for cue in (None,dict(tag='END',text='00:01',pulse=True,warning=True)):
                    with self.subTest(fader=fader,transport=transport,cue=cue):
                        d=Drawing()
                        with patch('monitors.waiting_source',return_value=True),patch('monitors.track_warning',return_value=cue):
                            draw_monitors(d,c,deck_palette(c.theme))
                        self.assertEqual(d.scopes,2)
                        self.assertIn('123.4 BPM',d.words);self.assertIn('98.7 BPM',d.words)
                        self.assertIn('END 00:01' if cue else 'WAIT',d.words)
                        for a,b in zip(sorted(d.headers),sorted(d.headers)[1:]):
                            if a[0]==b[0]:self.assertLessEqual(a[2],b[1])
                        lanes=monitor_rects(c.monitor_layout,fader,transport)
                        self.assertEqual(sum(r[3] for r in lanes),77)
                        self.assertLess(lanes[-1][1]+lanes[-1][3],lower_bars_top(fader,transport))

    def test_each_lane_explains_missing_tempo_without_changing_focus(self):
        from geometry import MONITOR_LAYOUTS
        from tempo_ui import AUTO_HELP
        from monitors import TEMPO_LABELS
        self.assertEqual(set(AUTO_HELP),set(TEMPO_LABELS))
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)]
        labels=[]
        d=SimpleNamespace(profile=None,rect=lambda *a:None,line=lambda *a:None,alpha_rect=lambda *a:None,
            text=lambda x,y,s,*a:labels.append((x,y,s)),fast_simple_scope=lambda *a:None)
        for i,c in enumerate(decks):
            c.deck_index=i;c.monitor_decks=decks;c.beats=True
            c.beat_values=((None,0),(None,0))
            c.audio.scopes=lambda *a,**kw:(None,[],SimpleNamespace(written=5000,vinyl_head=4000,file_mode=False))
        pairs=[('LISTENING','TOO SHORT','LISTENING','TOO SHORT'),('CHECK INPUT','NO ESTIMATE','NO FEED','NO BPM'),
               ('SCANNING','WAITING','SCANNING','WAITING'),
               ('RETRYING','SCANNING','RETRYING','SCANNING')]
        for c in decks:
            for layout in MONITOR_LAYOUTS:
                c.monitor_layout=layout
                lanes=monitor_rects(layout,c.fader_bar,c.transport_bar)
                for first,second,a,b in pairs:
                    decks[0].tempo_hint=first;decks[1].tempo_hint=second
                    labels.clear();draw_monitors(d,c,deck_palette(c.theme))
                    found=[item for item in labels if item[2] in (a,b)]
                    self.assertEqual([s for x,y,s in found],[a,b] if lanes else [])
                    for (left,top,w,h),(x,y,s) in zip(lanes,found):
                        self.assertTrue(left<=x and x+len(s)*6<=left+w and top<=y and y+7<=top+h)
        c.monitor_layout='HORIZONTAL';c.beat_values=((123.,1),(126.,1))
        decks[0].file_info.update(mode=True,epoch=5)
        decks[1].beats=False
        labels.clear();draw_monitors(d,c,deck_palette(c.theme))
        words=[s for x,y,s in labels]
        self.assertEqual(words.count('-- BPM'),1)
        for text in ('RETRYING','SCANNING','WAITING','123.0 BPM','126.0 BPM'):self.assertNotIn(text,words)

    def test_each_lane_uses_its_own_gain_window_and_counter_visibility(self):
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)]
        calls=[];words=[]
        for i,c in enumerate(decks):
            c.deck_index=i;c.values.update(scope_gain=(.5,3)[i],scope_time=(512,8192)[i]);c.beats=bool(i)
            def scopes(count,columns,*,include_live,index=i):
                calls.append((index,count));return None,[0]*(columns*4),SimpleNamespace(written=9999,vinyl_head=5000)
            c.audio.scopes=scopes
        d=SimpleNamespace(profile={},rect=lambda *a:None,line=lambda *a:None,alpha_rect=lambda *a:None,text=lambda x,y,s,*a:words.append(s))
        for selected in (0,1):
            c=decks[selected];c.monitor_decks=decks;c.scope_style='SIMPLE';c.beat_values=((123.4,1),(98.7,1))
            calls.clear();words.clear()
            with patch('monitors.simple_waveform') as waveform,patch('monitors.waiting_source',return_value=False),patch('monitors.track_warning',return_value=None):
                draw_monitors(d,c,deck_palette(c.theme))
            self.assertEqual(calls,[(0,512),(1,8192)])
            self.assertEqual([call.args[6] for call in waveform.call_args_list],[.5,3])
            self.assertNotIn('123.4 BPM',words);self.assertIn('98.7 BPM',words)

    def test_simple_scope_has_solid_shapes_and_preserves_a_transient_in_either_channel(self):
        from monitors import simple_waveform
        from geometry import MONITOR_LAYOUTS
        runs=[]
        class Drawing:
            profile={}
            def rect(self,x,y,w,h,color):
                assert w>=0 and h>=0 and 0<=x<=x+w<=1024 and 0<=y<=y+h<=600,(x,y,w,h)
                runs.append((x,y,w,h,color))
            def text(self,*args):pass
            def line(self,*args):pass
            def alpha_rect(self,*args):raise AssertionError('Simple style must use opaque primitives')
            def scope(self,*args,**kwargs):raise AssertionError('Simple style must not draw detailed stereo traces')
        d=Drawing();peaks=[0]*32;peaks[15]=-32768
        simple_waveform(d,peaks,0,0,8,20,1,(100,200,150))
        self.assertEqual(runs[0][:4],(0,0,4,20));self.assertEqual(runs[1][:4],(4,9.5,4,1))
        controllers=[Controls(Audio(),lambda _:None) for _ in range(2)]
        for index,c in enumerate(controllers):
            c.deck_index=index;c.audio.scopes=lambda count,columns,**kw:(None,[0,10000,-20000,0]*columns,SimpleNamespace(written=5000,vinyl_head=5000))
        c=controllers[0];c.monitor_decks=controllers;c.scope_style='SIMPLE';c.beat_values=((None,0),(None,0))
        for layout in MONITOR_LAYOUTS:
            c.monitor_layout=layout
            for fader in (False,True):
                for transport in (False,True):
                    c.fader_bar=fader;c.transport_bar=transport
                    with patch('monitors.waiting_source',return_value=False):draw_monitors(d,c,deck_palette(c.theme))
        c.scope_style='DETAILED';c.setting('scope_style');self.assertEqual(c.scope_style,'SIMPLE')
        c.restore(dict(scope_style='SIMPLE'));self.assertEqual(c.scope_style,'SIMPLE')
        c.restore(dict(scope_style='invalid'));self.assertEqual(c.scope_style,'SIMPLE')

    def test_both_qualities_use_native_envelopes_and_fresh_per_deck_windows(self):
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)];calls=[];reads=[]
        for index,deck in enumerate(decks):
            def scopes(frames,columns,*,include_live,index=index):
                reads.append((index,frames,include_live))
                return None,[index+len(reads)]*columns*4,SimpleNamespace(written=5000,vinyl_head=5000)
            deck.audio.scopes=scopes
        c=decks[0];c.monitor_decks=decks;c.beats=False;c.beat_values=((None,0),(None,0))
        d=SimpleNamespace(profile={},rect=lambda *a:None,line=lambda *a:None,text=lambda *a:None,
            fast_simple_scope=lambda *a,**kw:calls.append(a))
        for mode in ('PERFORMANCE','FULL'):
            calls.clear();c.visual_quality=mode
            with patch('monitors.waiting_source',return_value=False),patch('monitors.track_warning',return_value=None):
                draw_monitors(d,c,deck_palette(c.theme))
            self.assertEqual([a[0] for a in calls],[deck.audio for deck in decks])
            self.assertNotEqual(calls[0][1],calls[1][1])
        self.assertEqual(len(reads),4)
        self.assertTrue(all(not live for _,_,live in reads))

    def test_legacy_style_is_canonical_and_removed_shortcut_migrates(self):
        from geometry import SETTINGS_KEYS
        from last_setting import validate
        c=Controls(Audio(),lambda _:None)
        for legacy in ('DETAILED','SIMPLE','invalid',None):
            c.restore(dict(scope_style=legacy));self.assertEqual(c.scope_style,'SIMPLE')
            c.scope_style=legacy;self.assertEqual(c.scope_style,'SIMPLE')
        self.assertFalse(any('scope_style' in page for page in SETTINGS_KEYS))
        self.assertEqual(validate(dict(key='scope_style',deck=1))['key'],'monitors')

    def test_file_rail_tracks_signed_motion_and_ignores_stale_metadata(self):
        from monitors import track_progress
        t=deck_palette('PAPER')
        calls=[]
        d=SimpleNamespace(rect=lambda *args:calls.append(args))
        origin=1<<40
        info=dict(mode=True,epoch=9,track_start=origin,track_end=origin+1000)
        wave=SimpleNamespace(file_mode=True,file_epoch=9,cue_valid=True,cue_position=origin+250)
        for offset,expected in ((750,74),(500,49),(0,0),(999,98)):
            wave.vinyl_head=origin+offset
            calls.clear()
            track_progress(d,info,wave,10,20,101,t['live'],t)
            self.assertEqual(calls[-1],(10+expected,19,3,4,t['text']))
            self.assertIn((35,18,1,6,t['accent']),calls)
        for offset,epoch in ((-1,9),(1000,9),(500,8)):
            calls.clear()
            wave.vinyl_head=origin+offset
            wave.file_epoch=epoch
            track_progress(d,info,wave,10,20,101,t['live'],t)
            self.assertFalse(calls)

    def test_file_clock_uses_logical_time_and_fits_long_records(self):
        from cutglass import file_clock
        for seconds,expected in ((0,'0:00.0'),(65.5,'1:05.5'),(3599.9,'59:59.9'),
                                 (3600,'1:00:00'),(36000000,'>9999H')):
            label=file_clock(dict(position=1<<40,logical_position=round(seconds*48000)))
            self.assertEqual(label,'FILE '+expected)
            self.assertLessEqual(len(label),16)
