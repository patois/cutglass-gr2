# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from deck_scene import geometries,pitch_rect
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
        self.r=SessionControls(self.cs);self.r.choose_view(2)
    def touch(self,phase,ident,p):
        self.r.message(dict(type='touch_contact',event=[phase,ident,*p],timestamp=10))
    def test_drag_endpoints_center_and_deck_ownership(self):
        scene=geometries(self.cs,0)
        for i,g in enumerate(scene):
            self.assertIsNotNone(pitch_rect(g,self.cs[0]))
            self.cs[i].set_pitch_range(10 if i else 8)
            self.touch('down',i,g.overview_project(221,108))
            self.assertAlmostEqual(self.cs[i].values['pitch'],0)
        self.assertEqual(self.r.selected,0)
        for i,g in enumerate(scene):
            self.touch('move',i,g.overview_project(221,82))
            self.assertAlmostEqual(self.cs[i].values['pitch'],self.cs[i].pitch_range/100)
        self.touch('cancel',0,scene[0].overview_project(221,82))
        self.assertIn(1,self.r.pitch_contacts)
        self.touch('move',1,scene[1].overview_project(221,150))
        self.assertAlmostEqual(self.cs[1].values['pitch'],-.1)
        self.r.reset_input();self.assertFalse(self.r.pitch_contacts)
        self.assertFalse(any(key==10 and value==1 for c in self.cs for key,value in c.audio.calls))
    def test_camera_and_range_changes_block_existing_contact(self):
        for change in ('camera','range'):
            g=geometries(self.cs,0)[0];p=g.overview_project(221,108)
            self.touch('down',10,p)
            if change=='camera':self.cs[0].combined_pan_x+=10
            else:self.cs[0].set_pitch_range(10)
            self.r.sync_shared(0)
            self.touch('move',10,g.overview_project(221,82))
            self.assertAlmostEqual(self.cs[0].values['pitch'],0)
            self.touch('up',10,p);self.assertFalse(self.r.pitch_contacts)
    def test_limits_restore_and_visual_linking(self):
        c=self.cs[0];c.set('pitch',.1);self.assertEqual(c.values['pitch'],.08)
        c.set_pitch_range(10);self.assertEqual(c.values['pitch'],.1)
        c.set('pitch',.099);c.set_pitch_range(8);self.assertAlmostEqual(c.values['pitch'],.0792)
        c.restore({'pitch_range':10,'values':{'pitch':-.099}})
        self.assertEqual(c.values['pitch'],-.099)
        c.visuals_linked=True;self.r.sync_shared(0)
        self.assertEqual(self.cs[1].pitch_range,8)
        c.restore({'pitch_range':9,'values':{'pitch':-.1}})
        self.assertEqual(c.pitch_range,8);self.assertEqual(c.values['pitch'],-.08)
    def test_target_respects_camera_clip_and_monitor_dock(self):
        for layout in ('HORIZONTAL','LEFT','RIGHT'):
            self.cs[0].monitor_layout=layout
            for g in geometries(self.cs,0):
                rect=pitch_rect(g,self.cs[0])
                if rect:
                    x,y,w,h=rect;sx,sy,sw,sh=g.scene_clip
                    self.assertGreaterEqual(x,sx);self.assertGreaterEqual(y,sy)
                    self.assertLessEqual(x+w,sx+sw);self.assertLessEqual(y+h,sy+sh)
        self.cs[0].combined_pan_x=-2000
        self.assertIsNone(pitch_rect(geometries(self.cs,0)[0],self.cs[0]))

    def test_range_change_preserves_fader_fraction_and_updates_native_parameter(self):
        c=self.cs[0];other=self.cs[1];other.set('pitch',-.03)
        for pitch in (-.08,-.06,-.04,0,.04,.06,.08):
            c.set_pitch_range(8);c.set('pitch',pitch);c.audio.calls.clear()
            c.set_pitch_range(10)
            self.assertAlmostEqual(c.values['pitch'],pitch*1.25)
            self.assertAlmostEqual(c.values['pitch']/.1,pitch/.08)
            if pitch:self.assertAlmostEqual([v for key,v in c.audio.calls if key==2][-1],pitch*1.25)
            c.set_pitch_range(8);self.assertAlmostEqual(c.values['pitch'],pitch)
        self.r.sync_shared(0)
        self.assertEqual(other.pitch_range,8);self.assertEqual(other.values['pitch'],-.03)
    def test_settings_touch_changes_only_affected_deck_proportionally(self):
        from geometry import settings_rows
        c=self.cs[0];c.set('pitch',.04);self.cs[1].set('pitch',-.06)
        c.change_view(2);c.settings_category(1)
        x,y,w,h=dict(settings_rows(1))['pitch_range'];p=(x+w/2,y+h/2)
        self.touch('down',12,p);self.touch('up',12,p)
        self.assertEqual(c.pitch_range,10);self.assertAlmostEqual(c.values['pitch'],.05)
        self.assertEqual(self.cs[1].pitch_range,8);self.assertEqual(self.cs[1].values['pitch'],-.06)
