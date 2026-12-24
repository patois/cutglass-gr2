# SPDX-License-Identifier: MIT
from pathlib import Path
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from geometry import performance_bounds,performance_bottom,monitor_rects,OVERVIEW_TOP
from deck_scene import geometries,BASE,record_hit,badge_rect,pad_rects
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.c=[Controls(Audio(),lambda _:None) for _ in range(2)]
        self.r=SessionControls(self.c)
    def press(self,name):
        for down in (True,False):self.r.message(dict(type='panel',event=['button',name,down]))
        if self.r.view_slide:self.r.advance_view_slide(self.r.view_slide.started+1)
    def test_view_buttons_and_independent_focus_in_combined_view(self):
        self.press('FIL');self.assertEqual((self.r.selected,self.r.scene_view),(1,1))
        self.press('MIX');self.assertEqual((self.r.selected,self.r.scene_view),(1,2))
        self.r.select(0);self.assertEqual(self.r.scene_view,2)
        self.assertEqual([self.r.led_state()[name] for name in ('WIN','FIL','MIX')],[True,False,True])
        self.press('SETTINGS');self.assertTrue(self.r.led_state()['SETTINGS'])
        self.press('WIN');self.assertEqual((self.r.selected,self.r.scene_view,self.r.current.view),(0,0,0))
        self.assertFalse(self.r.led_state()['SETTINGS'])
    def test_shift_view_buttons_select_and_reset_their_own_deck_in_single_views(self):
        for start in (0,1):
            for name,index in (('WIN',0),('FIL',1)):
                self.r.choose_view(start)
                self.c[0].geometry.pan_x=20;self.c[1].geometry.pan_x=-30
                self.r.message(dict(type='panel',event=['button','SHIFT',True]))
                self.press(name)
                self.r.message(dict(type='panel',event=['button','SHIFT',False]))
                self.assertEqual((self.r.selected,self.r.scene_view),(index,index))
                self.assertEqual(self.c[index].geometry.pan_x,0)
                self.assertEqual(self.c[1-index].geometry.pan_x,20 if index==1 else -30)

    def test_mix_deck_focus_preserves_combined_view_camera_and_held_contacts(self):
        self.press('MIX');self.c[0].geometry.pan_x=20;self.c[1].geometry.pan_x=-30
        scene=geometries(self.c,0);points=[g.overview_project(100,0) for g in scene]
        for i,point in enumerate(points):
            self.r.message(dict(type='touch_contact',event=['down',40+i,*point],timestamp=10))
        self.r.message(dict(type='panel',event=['button','MIX',True]))
        for name,selected in (('FIL',1),('WIN',0)):
            self.r.message(dict(type='panel',event=['button',name,True]))
            self.assertEqual((self.r.selected,self.r.scene_view),(selected,2))
            self.assertEqual([self.r.led_state()[key] for key in ('WIN','FIL','MIX')],[selected==0,selected==1,True])
            self.assertEqual(self.r.contact_owners,{40:0,41:1})
            self.assertEqual([c.geometry.pan_x for c in self.c],[20,-30])
            # Releasing MIX before the deck button must not select a single view.
            self.r.message(dict(type='panel',event=['button','MIX',False]))
            self.r.message(dict(type='panel',event=['button',name,True]))
            self.r.message(dict(type='panel',event=['button',name,False]))
            self.assertEqual((self.r.selected,self.r.scene_view),(selected,2))
            self.r.message(dict(type='panel',event=['button','MIX',True]))
        self.r.reset_input();self.assertFalse(self.r.contacts)

    def test_combined_chassis_fit_order_and_inverse_touch_for_all_layouts(self):
        self.press('MIX')
        for layout in ('HORIZONTAL','HORIZONTAL STACKED','VERTICAL LEFT','VERTICAL RIGHT','VERTICAL L/R','OFF'):
            for selected in (0,1):
                self.r.select(selected);c=self.r.current;c.monitor_layout=layout
                for sizes in ((7,12),(12,7),(10,10)):
                    for ctrl,size in zip(self.c,sizes):ctrl.geometry.size=size
                    scene=geometries(self.c,selected)
                    self.assertLess(scene[0].overview_project(0,0)[0],scene[1].overview_project(0,0)[0])
                    for index,g in enumerate(scene):
                        left,right=index*512,(index+1)*512
                        corners=[g.overview_project(x,y) for x in (BASE[0],BASE[0]+BASE[2]) for y in (BASE[1],BASE[1]+BASE[3])]
                        self.assertGreaterEqual(min(x for x,y in corners),left)
                        self.assertLessEqual(max(x for x,y in corners),right)
                        self.assertGreaterEqual(min(y for x,y in corners),OVERVIEW_TOP)
                        self.assertLessEqual(max(y for x,y in corners),performance_bottom(layout))
                        p=g.overview_project(g.radius*.6,0)
                        self.assertTrue(record_hit(g,*p));self.assertAlmostEqual(g.contact(*p,0)[0],0)
                        self.assertIsNotNone(badge_rect(g,c))
    def test_focus_corners_stay_inside_visible_half_and_clear_monitors(self):
        from cutglass import mix_focus,focus_rectangles
        from palette import THEMES,deck_palette
        from geometry import MONITOR_LAYOUTS
        class Draw:
            def rect(self,x,y,w,h,color):rects.append((x,y,w,h,color))
        for theme in THEMES:
            for index in (0,1):
                t=deck_palette(theme,index)
                for layout in MONITOR_LAYOUTS:
                    left,right=performance_bounds(layout)
                    x0=max(left,512*index);x1=min(right,512*(index+1))
                    for fader,motor in ((True,True),(True,False),(False,True),(False,False)):
                        bottom=performance_bottom(layout,fader,motor)
                        rects=[]
                        mix_focus(Draw(),index,left,right,bottom,t)
                        self.assertTrue(rects)
                        for x,y,w,h,color in rects:
                            self.assertTrue(x0<=x<x+w<=x1)
                            self.assertTrue(OVERVIEW_TOP<=y<y+h<=bottom)
                        for px in (x0+2,x1-3):
                            for py in (OVERVIEW_TOP+2,bottom-3):
                                self.assertEqual([ink for x,y,w,h,ink in rects
                                    if x<=px<x+w and y<=py<y+h][-1],t['accent'])
        self.assertLessEqual(focus_rectangles.cache_info().currsize,64)

    def test_combined_overlays_leave_badges_and_pads_clear_at_fit(self):
        from palette import THEMES
        from geometry import MONITOR_LAYOUTS
        from tempo_ui import badge_rect as tempo
        from deck_scene import pitch_rect
        from dj_eq import bank_rect
        def separate(a,b):
            x,y,w,h=a;u,v,s,t=b
            return x+w<=u or u+s<=x or y+h<=v or v+t<=y
        self.press('MIX')
        for theme in THEMES:
            for deck in self.c:deck.theme=theme;deck.beats=True
            for layout in MONITOR_LAYOUTS:
                for fader,motor in ((True,True),(True,False),(False,True),(False,False)):
                    for deck in self.c:
                        deck.monitor_layout=layout;deck.fader_bar=fader;deck.transport_bar=motor
                    for selected in (0,1):
                        self.r.select(selected);c=self.r.current
                        scene=geometries(self.c,selected)
                        badges=[badge_rect(g,c) for g in scene]
                        if not selected:first=badges
                        else:self.assertEqual(first,badges)
                        for g,badge in zip(scene,badges):
                            self.assertIsNotNone(badge)
                            for rect in [badge,pitch_rect(g,c),*(r for _,r in pad_rects(g,c))]:
                                if rect:
                                    for panel in (tempo(c),bank_rect(c)):
                                        self.assertTrue(separate(rect,panel),(theme,layout,rect,panel))

    def test_combined_badge_tap_keeps_tempo_closed_and_selects_on_release(self):
        self.press('MIX')
        for layout in ('HORIZONTAL','VERTICAL LEFT','VERTICAL RIGHT','VERTICAL L/R'):
            for deck in self.c:deck.monitor_layout=layout;deck.beats=True
            for target in (1,0):
                c=self.r.current
                x,y,w,h=badge_rect(geometries(self.c,self.r.selected)[target],c)
                for phase in ('down','up'):
                    self.r.message(dict(type='touch_contact',event=[phase,7,x+2,y+h/2],timestamp=10))
                    self.assertEqual(self.r.selected,1-target if phase=='down' else target)
                    self.assertFalse(any(deck.tempo_popup for deck in self.c))

    def test_lines_are_integer_clamped_persisted_and_linked(self):
        c=self.c[0]
        for value,wanted in ((-1,0),(3.1,3),(100,8)):
            c.set('record_lines',value);self.assertEqual(c.values['record_lines'],wanted)
        c.restore(dict(values=dict(record_lines=5)));self.assertEqual(c.values['record_lines'],5)
        c.change_view(2);c.settings_level='EDIT';c.focus='record_lines';c.turn('OP',-1,10);self.assertEqual(c.values['record_lines'],6)
        c.visuals_linked=True;self.r.sync_shared(0);self.assertEqual(self.c[1].values['record_lines'],6)
    def test_monitors_stop_before_bars_and_after_top_menu(self):
        for fader in (False,True):
            for transport in (False,True):
                for layout in ('VERTICAL LEFT','VERTICAL RIGHT','VERTICAL L/R'):
                    for x,y,w,h in monitor_rects(layout,fader,transport):
                        self.assertEqual(y,OVERVIEW_TOP)
                        self.assertEqual(y+h,performance_bottom(layout,fader,transport))

if __name__=='__main__':unittest.main()
