# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from screen_saver import ScreenSaver,TIMEOUTS
from controls import Controls
from session_controls import SessionControls
from geometry import SETTINGS_PAGES,settings_rows,GLOBAL_PAGES
from settings_scope import snapshot,hydrate
from settings_ui import value
from test_controls import Audio

class Tests(unittest.TestCase):
    def saver(self,timeout=30):
        saver=ScreenSaver();saver.update(timeout,0);return saver
    def test_exact_timeouts_default_and_validated_preference(self):
        self.assertEqual(TIMEOUTS,(0,30,60,180,300,600,900,1200,1800))
        c=Controls(Audio(),lambda _:None)
        for invalid in (None,True,30.,31,'60'):
            c.restore(dict(screen_saver=invalid));self.assertEqual(c.screen_saver,0)
        for timeout in TIMEOUTS:
            c.restore(dict(screen_saver=timeout));self.assertEqual(c.screen_saver,timeout)
            restored=Controls(Audio(),lambda _:None);restored.restore(hydrate({},snapshot(c)))
            self.assertEqual(restored.screen_saver,timeout)
    def test_deadlines_disabled_and_setting_changes(self):
        for timeout in TIMEOUTS[1:]:
            s=self.saver(timeout);self.assertFalse(s.update(timeout,timeout-.001));self.assertTrue(s.update(timeout,timeout))
            self.assertFalse(s.update(0,timeout+1));self.assertFalse(s.update(0,100000))
        s=self.saver();self.assertTrue(s.update(30,30));self.assertFalse(s.update(60,31));self.assertFalse(s.update(60,90));self.assertTrue(s.update(60,91))
    def test_waking_touch_is_consumed_until_its_own_release(self):
        s=self.saver();s.update(30,30)
        for phase in ('down','move','up'):
            self.assertTrue(s.message(dict(type='touch_contact',event=[phase,7,500,300]),31))
        self.assertFalse(s.message(dict(type='touch_contact',event=['down',8,500,300]),32))
        self.assertFalse(s.update(30,100));self.assertFalse(s.message(dict(type='touch_contact',event=['cancel',8,500,300]),101))
        self.assertTrue(s.update(30,131))
    def test_waking_button_and_release_are_consumed_encoder_wakes_once(self):
        s=self.saver();s.update(30,30)
        for down in (True,True,False):self.assertTrue(s.message(dict(type='panel',event=['button','PLAY',down]),31))
        self.assertFalse(s.message(dict(type='panel',event=['button','PLAY',True]),32))
        self.assertFalse(s.update(30,100));s.message(dict(type='panel',event=['button','PLAY',False]),101)
        self.assertTrue(s.update(30,131));self.assertTrue(s.message(dict(type='panel',event=['turn','TOP1',1]),132))
        self.assertFalse(s.message(dict(type='panel',event=['turn','TOP1',1]),133))
    def test_analog_polling_noise_does_not_prevent_sleep_and_slow_motion_wakes(self):
        s=self.saver()
        for now in range(31):
            s.message(dict(type='analog',values={'2':1000+now,'3':2000,'4':3000}),now)
        self.assertTrue(s.update(30,30))
        self.assertTrue(s.message(dict(type='analog',values={'2':1255}),31))
        self.assertTrue(s.active)
        self.assertTrue(s.message(dict(type='analog',values={'2':1256}),32));self.assertFalse(s.active)
    def test_sleeping_fader_holds_mix_and_wake_rearms_both_decks(self):
        for wake,endpoint in ((24,0),(65476,65535),(32800,32800)):
            router=SessionControls([Controls(Audio(),lambda _:None) for _ in range(2)])
            target=32500
            for c in router.controllers:
                c.values['mix']=target/65535
                c.previous=c.applied=target
                c.pickup=False
            def tick(raw):router.message(dict(type='analog',values={'2':raw}))
            tick(target)
            router.saver.update(30,0);router.saver.update(30,30)
            before=[list(c.audio.calls) for c in router.controllers]
            tick(target+120)
            self.assertTrue(router.saver.active)
            # Even a wake within pickup tolerance must not change the mix.
            tick(wake)
            self.assertFalse(router.saver.active)
            for c in router.controllers:
                self.assertEqual((c.previous,c.applied,c.pickup),(endpoint,endpoint,True))
            router.selected=1
            tick(wake)
            self.assertEqual(before,[list(c.audio.calls) for c in router.controllers])
            if wake!=32800:
                tick(5000 if endpoint==0 else 60000)
                self.assertEqual(router.current.values['mix'],target/65535)
            crossed=target+(1000 if endpoint==0 else -1000)
            tick(crossed)
            for c in router.controllers:
                self.assertFalse(c.pickup)
                self.assertEqual(c.values['mix'],crossed/65535)

    def test_fader_wake_is_not_a_guide_selection_or_hidden_pickup_crossing(self):
        router=SessionControls([Controls(Audio(),lambda _:None) for _ in range(2)])
        c=router.current
        c.help=True;c.guide_selected='PLAY'
        def tick(raw):router.message(dict(type='analog',values={'2':raw}))
        tick(8000)
        router.saver.update(30,0);router.saver.update(30,30)
        tick(8120)
        tick(40000)
        tick(40000)
        self.assertEqual(c.guide_selected,'PLAY')
        tick(40200)
        self.assertEqual(c.guide_selected,'FADER')
        c.help=False
        c.set('mix',.5)
        router.saver.update(30,router.saver.last_activity+31)
        self.assertTrue(router.saver.active)
        tick(20000)
        tick(19900)
        self.assertTrue(c.pickup)
        self.assertEqual(c.values['mix'],.5)
        tick(33000)
        self.assertFalse(c.pickup)
        self.assertEqual(c.values['mix'],33000/65535)

    def test_volume_wake_does_not_rearm_stationary_fader(self):
        router=SessionControls([Controls(Audio(),lambda _:None) for _ in range(2)])
        c=router.current
        c.pickup=False;c.previous=c.applied=12345
        for volume in (1000,1500):
            router.message(dict(type='analog',values={'2':12345,'3':volume}))
            if volume==1000:router.saver.update(30,0);router.saver.update(30,30)
        self.assertFalse(router.saver.active)
        self.assertFalse(c.pickup)

    def test_router_wake_does_not_fire_transport_and_input_loss_clears_holds(self):
        router=SessionControls([Controls(Audio(),lambda _:None) for _ in range(2)])
        router.saver.update(30,0);router.saver.update(30,30)
        before=[list(c.audio.calls) for c in router.controllers]
        router.message(dict(type='panel',event=['button','PLAY',True]))
        router.message(dict(type='panel',event=['button','PLAY',False]))
        self.assertEqual(before,[list(c.audio.calls) for c in router.controllers])
        router.saver.buttons.add('SHIFT');router.saver.contacts.add(1);router.reset_input()
        self.assertFalse(router.saver.buttons|router.saver.contacts);self.assertFalse(router.saver.active)
    def test_settings_touch_encoder_bounds_and_global_scope(self):
        controls=[Controls(Audio(),lambda _:None) for _ in range(2)];router=SessionControls(controls);c=router.current
        page=SETTINGS_PAGES.index('SCREEN SAVER');self.assertIn(page,GLOBAL_PAGES)
        c.change_view(2);c.settings_category(page);key,rect=settings_rows(page)[0]
        x,y,w,h=rect
        router.message(dict(type='touch_contact',event=['down',11,x+20,y+40]))
        router.message(dict(type='touch_contact',event=['up',11,x+20,y+40]))
        self.assertEqual([a.screen_saver for a in controls],[30,30]);self.assertEqual(value(c,key),'30 SEC')
        c.turn('OP',-1,12);self.assertEqual(c.screen_saver,60)
        c.turn('OP',1,13);self.assertEqual(c.screen_saver,30)
        c.settings_push();self.assertEqual(c.settings_level,'ITEMS')
        c.settings_push();self.assertEqual(c.settings_level,'EDIT')
        c.edit_setting('OP',key,100,None);self.assertEqual(c.screen_saver,1800)
        c.edit_setting('OP',key,-100,None);self.assertEqual(c.screen_saver,0)

    def test_subpage_touch_entry_and_back_keep_timeout_and_parent_focus(self):
        from geometry import settings_tabs,SETTINGS_SUBPAGE_BAR
        c=Controls(Audio(),lambda _:None);router=SessionControls([c,Controls(Audio(),lambda _:None)])
        c.change_view(2);c.settings_category(3);c.screen_saver=300
        x,y,w,h=SETTINGS_SUBPAGE_BAR
        for phase in ('down','up'):router.message(dict(type='touch_contact',event=[phase,15,x+40,y+14]))
        self.assertEqual((c.settings_page,c.focus,c.screen_saver),(11,'screen_saver',300))
        self.assertNotIn(11,[page for page,rect in settings_tabs(c.settings_page)])
        for phase in ('down','up'):router.message(dict(type='touch_contact',event=[phase,16,x+40,y+14]))
        self.assertEqual((c.settings_page,c.settings_level,c.focus,c.screen_saver),(3,'ITEMS','screen_saver_settings',300))
        self.assertFalse(c.contacts)

    def test_subpage_operator_entry_parent_levels_and_category_navigation(self):
        c=Controls(Audio(),lambda _:None);c.change_view(2);c.settings_category(3)
        c.settings_push();self.assertEqual((c.settings_page,c.settings_level),(11,'ITEMS'))
        c.settings_push();self.assertEqual(c.settings_level,'EDIT')
        c.settings_push(parent=True);self.assertEqual((c.settings_page,c.settings_level),(11,'ITEMS'))
        c.settings_push(parent=True);self.assertEqual((c.settings_page,c.focus),(3,'screen_saver_settings'))
        c.settings_push(parent=True);self.assertEqual(c.settings_level,'CATEGORIES')
        c.turn('OP',-1,12);self.assertEqual(c.settings_page,4)
        c.settings_category(11,level='CATEGORIES');c.turn('OP',-1,13)
        self.assertEqual(c.settings_page,4)

    def test_subpage_navigation_is_not_a_remembered_parameter_and_restore_is_compatible(self):
        from last_setting import ELIGIBLE
        self.assertNotIn('screen_saver_settings',ELIGIBLE)
        c=Controls(Audio(),lambda _:None);c.change_view(2);c.settings_category(3)
        saved=dict(c.last_setting);c.setting('screen_saver_settings')
        self.assertEqual(c.last_setting,saved)
        c.restore(dict(settings_page=11,screen_saver=900))
        self.assertEqual((c.settings_page,c.screen_saver),(11,900))
