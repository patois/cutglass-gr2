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
    def test_compact_stacked_content_fits_each_lane_with_all_feedback(self):
        class Drawing:
            def __init__(self):self.profile={};self.lane=None;self.headers=[];self.words=[];self.scopes=0
            def bounds(self,x,y,w,h):
                left,top,width,height=self.lane
                assert w>=0 and h>=0,(w,h)
                assert left<=x<=x+w<=left+width,(x,w,self.lane)
                assert top<=y<=y+h<=top+height,(y,h,self.lane)
            def rect(self,x,y,w,h,color):
                if w==1008 and h in (38,39):self.lane=(x,y,w,h)
                self.bounds(x,y,w,h)
            def alpha_rect(self,x,y,w,h,*args):self.bounds(x,y,w,h)
            def line(self,points,color):
                for x,y in points:self.bounds(x,y,0,0)
            def text(self,x,y,text,color,scale=2):
                self.bounds(x,y,len(text)*6*scale,7*scale);self.words.append(text)
                if y==self.lane[1]+5:self.headers.append((y,x,x+len(text)*6*scale))
            def scope(self,audio,peaks,ch,left,baseline,gain,minimum,maximum,color):
                assert minimum<baseline<maximum and gain>0
                self.bounds(left,minimum,len(peaks)//2,maximum-minimum);self.scopes+=1
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)]
        for i,c in enumerate(decks):
            c.deck_index=i;c.audio.scopes=lambda count,columns,**kw:(None,[0,0]*columns,SimpleNamespace(written=9999,vinyl_head=5000))
        c=decks[0];c.monitor_decks=decks;c.monitor_layout='HORIZONTAL STACKED';c.beats=True;c.beat_values=((123.4,1),(98.7,1))
        for fader in (False,True):
            for transport in (False,True):
                c.fader_bar=fader;c.transport_bar=transport
                for cue in (None,dict(tag='END',text='00:01',pulse=True,warning=True)):
                    with self.subTest(fader=fader,transport=transport,cue=cue):
                        d=Drawing()
                        with patch('monitors.waiting_source',return_value=True),patch('monitors.track_warning',return_value=cue):
                            draw_monitors(d,c,deck_palette(c.theme))
                        self.assertEqual(d.scopes,4)
                        self.assertIn('123.4 BPM',d.words);self.assertIn('98.7 BPM',d.words)
                        self.assertIn('END 00:01' if cue else 'WAIT',d.words)
                        for a,b in zip(sorted(d.headers),sorted(d.headers)[1:]):
                            if a[0]==b[0]:self.assertLessEqual(a[2],b[1])
                        lanes=monitor_rects(c.monitor_layout,fader,transport)
                        self.assertEqual(sum(r[3] for r in lanes),77)
                        self.assertLess(lanes[-1][1]+lanes[-1][3],lower_bars_top(fader,transport))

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
        c.restore(dict(scope_style='invalid'));self.assertEqual(c.scope_style,'DETAILED')

    def test_performance_preserves_stereo_style_gain_and_live_waveform_updates(self):
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)];calls=[]
        for deck in decks:deck.audio.scopes=lambda frames,columns,**kw:(None,[0]*columns*4,SimpleNamespace(written=5000,vinyl_head=5000))
        c=decks[0];c.monitor_decks=decks;c.beats=False;c.scope_style='DETAILED';c.beat_values=((None,0),(None,0))
        d=SimpleNamespace(profile={},rect=lambda *a:None,line=lambda *a:None,alpha_rect=lambda *a:None,text=lambda *a:None,
            scope=lambda *a,**kw:calls.append(('full',a[2])),fast_scope=lambda *a,**kw:calls.append(('fast',a[2])))
        for mode,kind in (('PERFORMANCE','fast'),('FULL','full')):
            calls.clear();c.visual_quality=mode
            with patch('monitors.waiting_source',return_value=False),patch('monitors.track_warning',return_value=None):draw_monitors(d,c,deck_palette(c.theme))
            self.assertEqual(calls,[(kind,0),(kind,1),(kind,0),(kind,1)])
            self.assertEqual(c.scope_style,'DETAILED')
