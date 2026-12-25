# SPDX-License-Identifier: MIT
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from crossfader import FADER_CURVES,crossfade_gains,curve_code,curve_lines,curve_plot_rect,gain_cue,draw_gain_lane
from controls import Controls
from test_controls import Audio
from session_controls import SessionControls

class Tests(unittest.TestCase):
    def test_laws_endpoints_symmetry_and_center(self):
        centers=(1,1,math.sqrt(.5),.5)
        for curve,center in zip(FADER_CURVES,centers):
            self.assertEqual(crossfade_gains(0,curve),(1,0));self.assertEqual(crossfade_gains(1,curve),(0,1))
            for x in (0,.01,.04,.2,.5,.75,.98,1):
                a,b=crossfade_gains(x,curve);ra,rb=crossfade_gains(1-x,curve)
                self.assertAlmostEqual(a,rb);self.assertAlmostEqual(b,ra)
                if curve=='EQUAL POWER':self.assertAlmostEqual(a*a+b*b,1)
                if curve=='LINEAR':self.assertAlmostEqual(a+b,1)
            for value in crossfade_gains(.5,curve):self.assertAlmostEqual(value,center)
    def test_plot_coordinates_are_actual_gain_laws_including_sharp_corners(self):
        for curve in FADER_CURVES:
            for lag in (0,1,5):
                channels=curve_lines(curve,lag,10,20,90,25)
                for channel,points in enumerate(channels):
                    for x,y in points:self.assertAlmostEqual(1-(y-20)/24,crossfade_gains((x-10)/89,curve,lag)[channel])
                if curve=='SHARP':self.assertIn((10+lag/100*89,44),channels[1])
    def test_curve_previews_keep_the_same_plot_aspect_in_every_container(self):
        for width,height in ((300,16),(112,55),(90,39),(94,27),(380,100)):
            x,y,w,h=curve_plot_rect(10,20,width,height)
            self.assertAlmostEqual((w-1)/(h-1),2)
            self.assertGreaterEqual(x-2,10);self.assertGreaterEqual(y-2,20)
            self.assertLessEqual(x+w+2,10+width);self.assertLessEqual(y+h+2,20+height)
    def test_right2_is_discrete_shared_and_saved_names_restore(self):
        a,b=Controls(Audio(),lambda _:None),Controls(Audio(),lambda _:None)
        router=SessionControls([a,b])
        for curve in FADER_CURVES:
            a.restore(dict(fader_curve=curve));router.sync_shared(0)
            self.assertEqual(b.fader_curve,curve);self.assertIn((23,curve_code(curve)),a.audio.calls)
        a.shift=True;a.turn('RIGHT2',1,10);router.sync_shared(0)
        self.assertEqual(a.fader_curve,'BLEND');self.assertEqual(b.fader_curve,'BLEND')

    def test_gain_cue_warning_colors_exact_cut_and_off_restoration(self):
        color=(220,180,140)
        for gain in (.2,.5,1):self.assertEqual(gain_cue(gain,color)[0],color)
        self.assertEqual(gain_cue(0,color),((255,65,45),'0% CUT'))
        self.assertEqual(gain_cue(.1,color)[0],(255,200,45))
        for i in range(1,201):self.assertNotIn('CUT',gain_cue(i/1000,color)[1])
        self.assertEqual(gain_cue(.001,color)[1],'<1%')
        for gain in (0,.001,.1,1):
            self.assertEqual(gain_cue(gain,color,False),(color,f'{gain*100:.0f}%'))

    def test_bold_lane_expands_last_twenty_percent_and_mirrors_decks(self):
        from types import SimpleNamespace
        rects=[];d=SimpleNamespace(rect=lambda *args:rects.append(args))
        for mirror in (False,True):
            for gain,width in ((0,0),(.05,24),(.1,48),(.2,96),(1,96)):
                rects.clear();draw_gain_lane(d,10,20,100,(220,180,140),gain,True,(11,15,18),mirror=mirror)
                self.assertEqual(rects[:2],[(10,18,100,10,(235,240,235)),(11,19,98,8,(7,11,15))])
                self.assertEqual(len(rects),3 if width else 2)
                if width:self.assertEqual(rects[-1][:4],(108-width if mirror else 12,20,width,6))
        rects.clear();draw_gain_lane(d,10,20,100,(220,180,140),0,False,(11,15,18))
        self.assertEqual(rects,[(10,20,100,2,(88,72,56))])

    def test_fader_track_and_queue_keep_distinct_endings_in_narrow_docks(self):
        from cutglass import fader_lines
        common='ß'*40+' SESSION '
        for columns in range(9,28):
            for queued in (None,4):
                first,second=(fader_lines((1,7,queued,common+suffix+'.wav'),columns)
                              for suffix in ('TAKE 01','TAKE 02'))
                self.assertNotEqual(first,second)
                for heading,title in (first,second):
                    self.assertLessEqual(max(len(heading),len(title)),columns)
                    self.assertTrue(heading.startswith('FILE'))
                    if queued is None:self.assertIn('2/7',heading)
                    else:
                        self.assertIn('NEXT',heading)
                        self.assertIn('5',heading+title)
        self.assertEqual(fader_lines((0,2,None,'one.wav'),26),('FILE 1/2','ONE.WAV'))
        self.assertEqual(fader_lines((0,2,1,'two.wav'),26),('FILE 1/2 / NEXT 2','TWO.WAV'))
        self.assertTrue(all(len(line)<=9 for line in fader_lines('IN FILE / '+'ß'*100,9)))
        self.assertLessEqual(fader_lines.cache_info().currsize,16)

    def test_readout_cue_uses_audio_gain_not_unpicked_physical_position(self):
        from types import SimpleNamespace
        from cutglass import draw_readouts
        from palette import deck_palette,THEMES
        from unittest.mock import patch
        words=[];rects=[]
        d=SimpleNamespace(profile={},text=lambda *args:words.append(args),rect=lambda *args:rects.append(args),line=lambda *args:None)
        c=Controls(Audio(),lambda _:None);c.transport_bar=False;c.values['scope_opacity']=0
        c.previous=32768;c.pickup=True
        status=SimpleNamespace(error=b'',velocity=0,boundary=0,clipping=False,limiting=False)
        for theme in THEMES:
            c.theme=theme;t=deck_palette(theme)
            for curve in FADER_CURVES:
                c.fader_curve=curve
                for mix in (0,.001,.1,.5,.9,.999,1):
                    c.values['mix']=mix
                    for enabled in (False,True):
                        c.fader_cut_cue=enabled;words.clear();rects.clear()
                        with patch('cutglass.draw_position') as position:
                            draw_readouts(d,c,status,t)
                        self.assertEqual(position.call_count,1)
                        gains=crossfade_gains(mix,curve,c.values['cut_lag'])
                        labels=[a for a in words if 'DECK 1 ' in a[2] or 'DECK 2 ' in a[2]]
                        self.assertEqual(len(labels),2)
                        for item,gain,color in zip(labels,gains,(t['live'],t['vinyl'])):
                            shade,label=gain_cue(gain,color,enabled)
                            self.assertIn(label,item[2]);self.assertEqual(item[3],(7,11,15) if enabled and gain==0 else (255,255,245) if enabled and gain<.2 else shade)
                        headers=sorted([a for a in words if a[1]==565],key=lambda a:a[0])
                        for a,b in zip(headers,headers[1:]):self.assertLessEqual(a[0]+len(a[2])*6,b[0])
                        self.assertFalse(any(k==15 for k,v in c.audio.calls))
