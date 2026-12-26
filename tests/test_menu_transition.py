# SPDX-License-Identifier: MIT
"""Menu trajectories, contact ownership and exact SDL translation pixels."""
import ctypes as C
import ctypes.util
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from menu_transition import MenuMotion,MenuPresentation,SIZE,GUIDE,MENUS,panel

class MotionTests(unittest.TestCase):
    def test_entry_axes_slide_then_land_exactly(self):
        for view in MENUS:
            m=MenuMotion();m.sync(view,10)
            self.assertEqual(dict(m.snapshot(10)[1])[view],1)
            self.assertGreater(dict(m.snapshot(10.10)[1])[view],0)
            self.assertEqual(m.snapshot(10.41)[1],tuple((v,float(v!=view)) for v in m.order))
            self.assertFalse(m.snapshot(10.41)[2])
            self.assertEqual(SIZE[view],{2:(1024,0),3:(0,-600),GUIDE:(-1024,0)}[view])
    def test_entry_is_quick_monotone_and_settles_without_overshoot(self):
        from menu_transition import ENTER_SECONDS,EXIT_SECONDS
        for view in MENUS:
            motion=MenuMotion();motion.sync(view,10)
            step=ENTER_SECONDS/10000
            positions=[dict(motion.snapshot(10+i*step)[1])[view] for i in range(10001)]
            width=max(abs(v) for v in SIZE[view])
            self.assertLess((1-positions[1])*width/step,1)
            self.assertLess(abs(positions[-2])*width/step,1)
            self.assertLess(abs(positions[2]-2*positions[1]+positions[0])/step**2,1)
            self.assertLess(abs(positions[-1]-2*positions[-2]+positions[-3])/step**2,1)
            self.assertEqual(positions,sorted(positions,reverse=True))
            self.assertTrue(all(0<=p<=1 for p in positions))
            self.assertLessEqual(ENTER_SECONDS,.20)
            self.assertLessEqual(EXIT_SECONDS,.18)
            self.assertFalse(motion.snapshot(10.21)[2])
            motion.sync(0,11)
            self.assertFalse(motion.snapshot(11+EXIT_SECONDS+.001)[2])

    def test_exit_is_monotone_and_ends_offscreen(self):
        for view in MENUS:
            m=MenuMotion(view);m.sync(0,20)
            values=[dict(m.snapshot(20+i*.01)[1])[view] for i in range(26)]
            self.assertEqual(values[0],0);self.assertEqual(values[-1],1)
            self.assertEqual(values,sorted(values))
    def test_rapid_reversal_keeps_position(self):
        m=MenuMotion();m.sync(2,10)
        for now,target in ((10.08,0),(10.12,2),(10.36,0),(10.40,2)):
            before=m.snapshot(now)[1];m.sync(target,now)
            self.assertEqual(dict(m.snapshot(now)[1]),dict(before))
    def test_cross_menu_transition_and_same_menu_focus(self):
        m=MenuMotion(2);m.sync(3,10)
        self.assertEqual(m.order[-1],3);self.assertEqual(set(m.tweens),{2,3})
        before=dict(m.tweens);m.sync(3,10.05);self.assertEqual(m.tweens,before)
    def test_five_moving_contacts_stay_blocked_until_individual_release(self):
        m=MenuMotion();m.sync(2,10)
        for ident in range(5):self.assertTrue(m.gate(('down',ident,100,100),now=10.05))
        self.assertTrue(m.gate(('up',2,100,100),now=10.5))
        self.assertEqual(m.blocked,{0,1,3,4})
        for ident in (0,1,3,4):
            self.assertTrue(m.gate(('move',ident,100,100),now=10.6))
            self.assertTrue(m.gate(('cancel',ident,100,100),now=10.6))
        self.assertFalse(m.gate(('down',6,100,100),now=10.6))
    def test_gate_checks_only_the_requested_contact_during_a_slide(self):
        motion=MenuMotion()
        queries=[]
        def held(ident):
            queries.append(ident)
            return ident==4
        self.assertFalse(motion.gate(('move',4,0,0),held,10))
        self.assertFalse(queries)
        motion.sync(2,10)
        self.assertFalse(motion.gate(('move',4,0,0),held,10.05))
        self.assertTrue(motion.gate(('move',5,0,0),held,10.05))
        self.assertTrue(motion.gate(('down',6,0,0),held,10.05))
        self.assertTrue(motion.gate(('up',6,0,0),held,11))
        self.assertEqual(queries,[4,5])

    def test_existing_release_and_reset_and_disabled_fallback(self):
        m=MenuMotion();m.sync(2,10)
        self.assertFalse(m.gate(('up',42,100,100),existing={42},now=10.05))
        m.gate(('down',1,100,100),now=10.05);m.reset()
        self.assertFalse(m.blocked);self.assertFalse(m.tweens)
        m.disable();m.sync(3,11)
        self.assertFalse(m.gate(('down',2,100,100),now=11.01))
        self.assertEqual(dict(m.snapshot(11.01)[1]),{2:1,3:0,GUIDE:1})

    def test_background_fade_is_monotone_and_stays_black_between_panels(self):
        for view in MENUS:
            m=MenuMotion();m.sync(view,10)
            shades=[m.snapshot(10+i*.01)[3] for i in range(42)]
            self.assertEqual(shades[0],0);self.assertEqual(shades[-1],1)
            self.assertEqual(shades,sorted(shades));self.assertTrue(all(0<=v<=1 for v in shades))
            m.sync(next(v for v in MENUS if v!=view),11)
            self.assertEqual([m.snapshot(11+i*.01)[3] for i in range(42)],[1]*42)
            m.sync(0,12);shades=[m.snapshot(12+i*.01)[3] for i in range(26)]
            self.assertEqual(shades[0],1);self.assertEqual(shades[-1],0)
            self.assertEqual(shades,sorted(shades,reverse=True))
    def test_fade_reversal_preserves_brightness_and_panel_handoff_continues_dimming(self):
        m=MenuMotion();m.sync(GUIDE,10);shade=m.snapshot(10.08)[3]
        m.sync(0,10.08);self.assertEqual(m.snapshot(10.08)[3],shade)
        shade=m.snapshot(10.12)[3];m.sync(2,10.12)
        self.assertEqual(m.snapshot(10.12)[3],shade)
        m.sync(3,10.17)
        shades=[m.snapshot(10.17+i*.01)[3] for i in range(45)]
        self.assertEqual(shades,sorted(shades));self.assertEqual(shades[-1],1)

class RouterTests(unittest.TestCase):
    def test_moving_tab_touch_cannot_activate_after_landing(self):
        from controls import Controls
        from session_controls import SessionControls
        from test_controls import Audio
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls(cs)
        r.menu_motion.enabled=True;cs[0].change_view(2)
        with patch('menu_transition.time.monotonic',return_value=10):
            r.message(dict(type='touch_contact',event=['down',10,450,30]))
        self.assertEqual(cs[0].settings_page,0)
        with patch('menu_transition.time.monotonic',return_value=10.41):
            r.message(dict(type='touch_contact',event=['up',10,450,30]))
            self.assertEqual(cs[0].settings_page,0)
            r.message(dict(type='touch_contact',event=['down',11,450,30]))
            r.message(dict(type='touch_contact',event=['up',11,450,30]))
        self.assertEqual(cs[0].settings_page,3)
        r.reset_input();self.assertFalse(r.menu_motion.blocked)

    def test_guide_uses_left_panel_while_remaining_in_performance_view(self):
        from controls import Controls
        from session_controls import SessionControls
        from control_guide import CLOSE
        from test_controls import Audio
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls(cs)
        r.menu_motion.enabled=True
        with patch('menu_transition.time.monotonic',return_value=10):
            for name,down in (('SHIFT',True),('MIX',True),('MIX',False),('SHIFT',False)):
                r.message(dict(type='panel',event=['button',name,down]))
        self.assertTrue(cs[0].help);self.assertEqual(cs[0].view,0)
        self.assertEqual(r.menu_motion.target,GUIDE)
        x,y,w,h=CLOSE
        with patch('menu_transition.time.monotonic',return_value=10.41):
            for phase in ('down','up'):r.message(dict(type='touch_contact',event=[phase,15,x+w/2,y+h/2]))
        self.assertFalse(cs[0].help);self.assertEqual(r.menu_motion.target,0)
        self.assertIn(GUIDE,r.menu_motion.tweens)

class PixelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        library=ctypes.util.find_library('SDL2-2.0')
        if not library:raise unittest.SkipTest('SDL2 unavailable')
        cls.env=patch.dict(os.environ,dict(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',GR2_SDL_LIBRARY=library));cls.env.start()
    @classmethod
    def tearDownClass(cls):cls.env.stop()
    def setUp(self):
        from display import Display
        self.d=Display();self.addCleanup(self.d.close)
        self.motion=MenuMotion();self.p=MenuPresentation(self.d,self.motion)
        if not self.p.available:self.skipTest('SDL target textures unavailable')
        self.c=SimpleNamespace(view=0)
    def paint(self,color):
        self.d.palette['background']=color;self.d.clear()
    def frame(self,view,now):
        self.c.view=0 if view==GUIDE else view;self.c.help=view==GUIDE
        with patch('menu_transition.time.monotonic',return_value=now):
            done=self.p.draw(self.c,lambda target=self.c:self.paint((210,30,40) if panel(target)==2 else (30,190,70)),lambda target=None:self.paint((20,40,180)))
            if not done:self.paint((20,40,180))
        self.d.flush();pixels=(C.c_uint32*(1024*600))()
        self.assertEqual(self.d.s.SDL_RenderReadPixels(self.d.renderer,None,0x16362004,pixels,4096),0)
        return bytes(pixels)
    def pixel(self,pixels,x,y):return pixels[(y*1024+x)*4:(y*1024+x+1)*4]
    def test_horizontal_and_vertical_translation_and_settled_pixels(self):
        blue=self.frame(0,9)
        for view in MENUS:
            self.motion.sync(view,10)
            self.assertEqual(self.frame(view,10),blue)
            mid=self.frame(view,10.08);fraction=dict(self.motion.snapshot(10.08)[1])[view]
            self.assertNotEqual(mid,blue)
            if view==2:
                x=round(1024*fraction)
                self.assertEqual(self.pixel(mid,x-1,300),self.pixel(mid,0,300))
                self.assertLess(sum(self.pixel(mid,0,300)[:3]),sum(self.pixel(blue,0,300)[:3]))
                self.assertNotEqual(self.pixel(mid,x,300),self.pixel(blue,x,300))
            elif view==GUIDE:
                x=round(-1024*fraction)+1024
                self.assertNotEqual(self.pixel(mid,x-1,300),self.pixel(blue,x-1,300))
                self.assertEqual(self.pixel(mid,x,300),self.pixel(mid,1023,300))
                self.assertLess(sum(self.pixel(mid,1023,300)[:3]),sum(self.pixel(blue,1023,300)[:3]))
            else:
                y=round(-600*fraction)+600
                self.assertNotEqual(self.pixel(mid,500,y-1),self.pixel(blue,500,y-1))
                self.assertEqual(self.pixel(mid,500,y),self.pixel(mid,500,599))
                self.assertLess(sum(self.pixel(mid,500,599)[:3]),sum(self.pixel(blue,500,599)[:3]))
            landed=self.frame(view,10.41)
            point={2:(1023,300),3:(500,0),GUIDE:(0,300)}[view]
            self.assertEqual(self.pixel(mid,*point),self.pixel(landed,*point),'Panel brightness changed during DJ fade')
            self.paint((210,30,40) if view==2 else (30,190,70));self.d.flush()
            raw=(C.c_uint32*(1024*600))();self.d.s.SDL_RenderReadPixels(self.d.renderer,None,0x16362004,raw,4096)
            self.assertEqual(landed,bytes(raw))
            self.motion.sync(0,11);self.assertEqual(self.frame(0,11),landed)
            self.assertEqual(self.frame(0,11.25),blue)
    def test_settled_performance_uses_no_compositor_and_failures_restore_target(self):
        self.assertFalse(self.p.draw(self.c,lambda target=None:None,lambda target=None:None))
        self.motion.sync(2,10);self.c.view=2
        previous=self.d.s.SDL_GetRenderTarget(self.d.renderer)
        def fail(target=None):raise ValueError('paint failure')
        with patch('menu_transition.time.monotonic',return_value=10.1),self.assertRaises(ValueError):
            self.p.draw(self.c,fail,lambda target=None:self.paint((0,0,0)))
        self.assertEqual(self.d.s.SDL_GetRenderTarget(self.d.renderer),previous)
    def test_live_backdrop_only_renders_during_motion_and_storage_is_bounded(self):
        self.assertEqual(len(self.p.textures),3)
        self.assertEqual(self.d.renderer_info['menu_transition_bytes'],7372800)
        self.motion.sync(2,10);self.c.view=2;calls=[]
        for now in (10.05,10.10,10.41):
            with patch('menu_transition.time.monotonic',return_value=now):
                self.p.draw(self.c,lambda target:self.paint((210,30,40)),lambda target:(calls.append(now),self.paint((20,40,180))))
        self.assertEqual(calls,[10.05,10.10])
    def test_renderer_without_targets_keeps_instant_menus_and_touch(self):
        motion=MenuMotion();display=SimpleNamespace(renderer_info={'flags':0})
        presenter=MenuPresentation(display,motion)
        self.assertFalse(presenter.available);self.assertFalse(motion.enabled)
        motion.sync(2,10)
        self.assertFalse(motion.gate(('down',1,10,10),now=10.01))

    def test_black_handoff_skips_deck_drawing_and_keeps_panel_colors(self):
        self.motion.sync(2,10);self.frame(2,10.41)
        self.motion.sync(3,11);self.c.view=3;self.c.help=False
        def fail(target):raise AssertionError('Invisible DJ backdrop drawn')
        with patch('menu_transition.time.monotonic',return_value=11.1):
            self.assertTrue(self.p.draw(self.c,lambda target:self.paint((210,30,40) if target.view==2 else (30,190,70)),fail))
    def test_moving_guide_reuses_content_and_redraws_when_its_signature_changes(self):
        self.motion.sync(GUIDE,10);self.c.view=0;self.c.help=True;self.c.value='A';calls=[]
        def paint(target):calls.append(target.value);self.paint((210,30,40))
        for now,value in ((10.05,'A'),(10.1,'A'),(10.15,'B'),(10.41,'B'),(10.5,'C'),(10.6,'C')):
            self.c.value=value
            with patch('menu_transition.time.monotonic',return_value=now):
                self.p.draw(self.c,paint,lambda target:self.paint((20,40,180)),guide_key=lambda target:target.value)
        self.motion.sync(0,11);self.c.help=False
        with patch('menu_transition.time.monotonic',return_value=11.05):
            self.p.draw(self.c,lambda target:self.paint((20,40,180)) if not target.help else paint(target),
                        lambda target:self.fail('unexpected backdrop'),guide_key=lambda target:target.value)
        self.assertEqual(calls,['A','B','C'])
        self.assertEqual(self.d.renderer_info['guide_transition_cache_hits'],3)
        self.assertEqual(self.d.renderer_info['guide_transition_cache_misses'],3)
        self.assertEqual((self.p.frame_panel,self.p.frame_transition),(0,True))

    def test_failed_guide_window_copy_keeps_changed_content_and_direct_drawing(self):
        self.motion.sync(GUIDE,10);self.motion.reset();self.c.help=True;self.c.value='A'
        calls=[];self.p.capture=lambda texture:False
        def paint(target):calls.append(target.value);self.paint((210,30,40))
        with patch.dict(self.d.renderer_info,name='opengles2'):
            for value in ('A','A','B'):
                self.c.value=value
                self.assertTrue(self.p.draw(self.c,paint,self.fail,guide_key=lambda target:target.value))
                self.assertNotIn(GUIDE,self.p.ready)
        self.assertEqual(calls,['A','A','B'])
        self.assertIsNone(self.p.capture)
        self.assertEqual((self.p.frame_panel,self.p.frame_transition),(GUIDE,False))
        self.assertTrue(self.p.available)

    def test_guide_repaint_failure_drops_incomplete_target(self):
        self.motion.sync(GUIDE,10);self.motion.reset();self.c.help=True
        def fail(target):raise ValueError('paint failure')
        self.p.draw(self.c,lambda _:self.paint((10,20,30)),self.fail,guide_key=lambda _:'A')
        with self.assertRaises(ValueError):self.p.draw(self.c,fail,self.fail,guide_key=lambda _:'B')
        self.assertNotIn(GUIDE,self.p.ready)
        self.assertFalse(self.d.s.SDL_GetRenderTarget(self.d.renderer))

    def test_failed_composition_disables_motion_and_new_touch_gate(self):
        self.motion.sync(2,10);self.c.view=2
        with patch.object(self.p,'_paint',return_value=False),patch('menu_transition.time.monotonic',return_value=10.1):
            self.assertFalse(self.p.draw(self.c,lambda target=None:None,lambda target=None:None))
        self.assertFalse(self.motion.enabled);self.assertFalse(self.motion.tweens)

if __name__=='__main__':unittest.main()

class FrameLayoutTests(unittest.TestCase):
    def test_frame_copy_preserves_dynamic_fields_and_ownership(self):
        from copy import copy
        from controls import Controls
        from test_controls import Audio
        c=Controls(Audio(),lambda _:None)
        c.deck_states=(object(),object())
        frame=copy(c)
        self.assertIsNot(c.__dict__,frame.__dict__)
        self.assertEqual(frame.__dict__.keys(),c.__dict__.keys())
        for key,value in vars(c).items():self.assertIs(vars(frame)[key],value)
        frame.view=2
        self.assertEqual(c.view,0)

    def test_grip_and_nudge_feedback_survive_input_during_paint(self):
        from geometry import Geometry
        from record_angle import draw_guide
        g=Geometry(record_angle=True,overview_zoom=.3)
        motion=SimpleNamespace(suspended=False,guard_radius_mm=6.)
        x,y=g.overview_project(50,0)
        left=SimpleNamespace(contacts={1:('disk',motion,x,y),2:('nudge',4),3:('rim',)},
                             scratch_guide=True,locked_radius_mm=64.)
        right=SimpleNamespace(contacts={4:('nudge',5),5:('nudge',5)},scratch_guide=True)
        c=SimpleNamespace(view=0,help=False,monitor_decks=(left,right))
        calls=[]
        d=SimpleNamespace(renderer_info={'flags':0},
            line=lambda pts,color:calls.append(('line',tuple(pts))),
            rect=lambda *args:calls.append(('rect',args)))
        presenter=MenuPresentation(d,MenuMotion())
        def paint(frame):
            motion.suspended=True;motion.guard_radius_mm=10.
            left.locked_radius_mm=None;left.contacts.clear();right.contacts.pop(4)
            first,second=frame.deck_feedback
            self.assertEqual((first.pads,first.rim,second.pads),(16,True,32))
            draw_guide(d,left,g,(180,150,90),first)
        presenter.draw(c,paint,None,direct=True)
        self.assertEqual([kind for kind,_ in calls],['line','line','line','rect'])
        self.assertEqual(calls[0][1],tuple(g.overview_outline(6.,24)))
        self.assertAlmostEqual(calls[1][1][8][0],g.overview_project(64,0)[0])
        self.assertEqual(calls[3][1],(x-2,y-2,4,4,(180,150,90)))
        def following(frame):
            first,second=frame.deck_feedback
            self.assertEqual((first.pads,first.rim,first.points,second.pads),(0,False,(),32))
        presenter.draw(c,following,None,direct=True)

    def test_pitch_camera_and_monitor_edits_wait_until_next_frame(self):
        from controls import Controls
        from deck_scene import geometries
        from test_controls import Audio
        import weakref
        decks=tuple(Controls(Audio(),lambda _:None) for i in range(2))
        for index,c in enumerate(decks):
            c.deck_index=index;c.monitor_decks=decks;c.scene_view=2
            c.theme='EMBER';c.values.update(pitch=.01,scope_gain=1.)
            c.combined_pan_x=0.;c.geometry.width_mm=154.
        presenter=MenuPresentation(SimpleNamespace(renderer_info={'flags':0}),MenuMotion())
        for selected in (0,1):
            c=decks[selected];peer=decks[1-selected]
            def sample(frame):
                a,b=frame.monitor_decks
                projected=geometries((a,b),selected)
                return (frame.theme,frame.values['pitch'],frame.geometry.width_mm,
                        tuple((d.theme,d.values['pitch'],d.values['scope_gain'],g.overview_project(0,0))
                              for d,g in zip((a,b),projected)))
            before=sample(c);refs=[]
            def paint(frame):
                refs.extend(weakref.ref(obj) for obj in (frame,*frame.monitor_decks))
                c.values['pitch']+=.01;c.geometry.width_mm+=1
                peer.combined_pan_x+=12;peer.values['scope_gain']+=1
                for d in decks:d.theme='PAPER' if d.theme=='EMBER' else 'EMBER'
                self.assertEqual(sample(frame),before)
                self.assertIs(frame.theme_decks,frame.monitor_decks)
                self.assertIs(frame.monitor_decks[selected].audio,c.audio)
                self.assertIs(frame.monitor_decks[1-selected].audio,peer.audio)
            presenter.draw(c,paint,None,direct=True)
            self.assertTrue(all(ref() is None for ref in refs))
            after=sample(c)
            self.assertNotEqual(before,after)
            presenter.draw(c,lambda frame:self.assertEqual(sample(frame),after),None,direct=True)

    def test_input_after_selection_changes_only_the_next_frame(self):
        from cutglass import draw
        for available in (False,True):
            for view in MENUS:
                with self.subTest(available=available,view=view):
                    c=SimpleNamespace(view=0,help=False)
                    motion=MenuMotion()
                    d=SimpleNamespace(renderer_info={'flags':0})
                    presenter=d.menu_presentation=MenuPresentation(d,motion)
                    presenter.available=motion.enabled=available
                    class InputLock:
                        held=False
                        entries=0
                        def __enter__(self):
                            self.held=True
                            self.entries+=1
                        def __exit__(self,*args):
                            self.held=False
                            c.help=view==GUIDE
                            c.view=0 if c.help else view
                            motion.sync(view)
                    lock=presenter.state_lock=InputLock()
                    seen=[]
                    def paint(display,frame,*args):
                        self.assertFalse(lock.held)
                        seen.append((panel(frame),presenter.frame_panel,presenter.frame_transition))
                    with patch('cutglass.draw_scene',side_effect=paint):draw(d,c,None,0)
                    self.assertEqual(lock.entries,1)
                    self.assertEqual(seen,[(0,0,False)])
                    self.assertEqual(panel(c),view)
                    motion.reset()
                    presenter.draw(c,lambda frame:seen.append(panel(frame)),self.fail,direct=True)
                    self.assertEqual(seen[-1],view)

    def test_dialog_input_during_performance_keeps_fader_coordinates(self):
        from controls import Controls
        from cutglass import draw,draw_readouts
        from display import Display
        from audio import Status
        from palette import deck_palette
        from test_readout_regions import WaveAudio
        library=ctypes.util.find_library('SDL2-2.0')
        if not library:self.skipTest('SDL2 unavailable')
        with patch.dict(os.environ,dict(SDL_VIDEODRIVER=os.environ.get('CUTGLASS_TEST_VIDEO_DRIVER','dummy'),
                SDL_RENDER_DRIVER=os.environ.get('CUTGLASS_TEST_RENDERER','software'),GR2_SDL_LIBRARY=library)):
            d=Display();self.addCleanup(d.close)
            motion=MenuMotion();d.menu_presentation=MenuPresentation(d,motion)
            c=Controls(WaveAudio(),lambda _:None);c.monitor_layout='VERTICAL LEFT';c.previous=65535;c.beat_values=((None,0),(None,0))
            status=Status();pixels=(C.c_uint32*(1024*600))()
            def image(change):
                c.view=0;c.help=False;motion.reset();seen=[]
                def scene(display,frame,*_):
                    # Input arrives after the frame has chosen its screen, but
                    # before its translucent lower bars have been painted.
                    if change:c.view=change[0];c.help=change[1]
                    seen.append((frame.view,frame.help))
                    display.palette['background']=(71,113,151);display.clear()
                    with display.readout_opacity(.45,frame):draw_readouts(display,frame,status,deck_palette(frame.theme))
                with patch('cutglass.draw_scene',side_effect=scene):draw(d,c,status,0)
                d.flush();self.assertEqual(d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,pixels,4096),0)
                return bytes(pixels),seen
            expected,_=image(None)
            for change in ((2,False),(3,False),(0,True)):
                with self.subTest(dialog=change):
                    actual,seen=image(change)
                    self.assertEqual(actual,expected)
                    self.assertEqual(seen,[(0,False)])
                    self.assertEqual((c.view,c.help),change)
