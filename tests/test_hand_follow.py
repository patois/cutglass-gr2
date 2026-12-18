# SPDX-License-Identifier: MIT
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from settings_ui import value,HINTS
from geometry import settings_rows
from session_app import normalize_preferences
from test_controls import Audio
from vinyl_config import capture_config,apply_config
import test_settings_scope

class Tests(unittest.TestCase):
    def test_strict_default_restore_next_grab_and_no_pickup_change(self):
        c=Controls(Audio(),lambda _:None)
        for saved,expected in ((None,'CURRENT'),(True,'CURRENT'),('bad','CURRENT'),('CURRENT','CURRENT'),('OBSERVER','OBSERVER')):
            c.restore(dict(hand_follow=saved,cartridge='PHONO II'))
            self.assertEqual(c.hand_follow,expected);self.assertEqual(c.cartridge,'PHONO II')
            self.assertIn((41,expected=='OBSERVER'),c.audio.calls)
        c.setting('hand_follow');self.assertEqual(c.hand_follow,'CURRENT')
        c.focus='hand_follow';c.settings_level='EDIT';c.edit_setting('OP','hand_follow',1,10)
        self.assertEqual(c.hand_follow,'OBSERVER');c.shift=True;c.edit_setting('OP','hand_follow',-1,11)
        self.assertEqual(c.hand_follow,'CURRENT');self.assertEqual(c.cartridge,'PHONO II')
    def test_deck_scope_save_copy_and_touch_choice(self):
        s=test_settings_scope.Tests().make();a,b=s.controllers
        a.change_view(2);a.settings_category(12);x,y,w,h=dict(settings_rows(12))['hand_follow']
        for phase in ('down','up'):a.touch([phase,1,x+50,y+25],10)
        self.assertEqual(a.hand_follow,'OBSERVER');s.router.sync_shared(0);self.assertEqual(b.hand_follow,'CURRENT')
        saved=s.preference_value();self.assertNotIn('hand_follow',saved['global_settings'])
        self.assertEqual(normalize_preferences(saved)[1][0]['hand_follow'],'OBSERVER')
        pickup=b.cartridge;config=capture_config(a);config['cartridge']=pickup;apply_config(b,config)
        self.assertEqual(b.hand_follow,'OBSERVER');self.assertEqual(b.cartridge,pickup)
    def test_old_pickup_migrates_and_new_help_is_explicit(self):
        c=Controls(Audio(),lambda _:None)
        for name in ('ACCURATE','PHONO II','PHONOII'):
            c.restore({'cartridge':name});self.assertEqual(c.cartridge,'PHONO II');self.assertIn((20,2),c.audio.calls)
        self.assertIn('PHONO II',HINTS['cartridge']);self.assertIn('20 Hz',HINTS['cartridge'])
        self.assertIn('CURRENT',HINTS['hand_follow']);self.assertEqual(value(c,'hand_follow'),'CURRENT')
