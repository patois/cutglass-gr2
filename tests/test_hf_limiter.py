# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from audio import Audio as NativeAudio
from controls import Controls
from geometry import settings_rows,settings_keys
from settings_ui import value,help_default,HINTS
from settings_scope import scope
from session_app import normalize_preferences
from test_controls import Audio
import test_settings_scope

class Tests(unittest.TestCase):
    def test_default_and_strict_restore(self):
        c=Controls(Audio(),lambda _:None)
        self.assertFalse(c.hf_limiter);self.assertEqual(help_default(c,'hf_limiter'),'OFF')
        for saved,expected in ((True,True),(False,False),(1,False),('ON',False),(None,False)):
            c.restore(dict(hf_limiter=saved));self.assertEqual(c.hf_limiter,expected)
            self.assertIn((39,expected),c.audio.calls)
        self.assertIn('4 kHz',HINTS['hf_limiter']);self.assertEqual(scope('hf_limiter',c),'GLOBAL')

    def test_touch_and_operator_edit_toggle_only_the_global_limiter(self):
        session=test_settings_scope.Tests().make();c,other=session.controllers;c.change_view(2);c.settings_category(13)
        self.assertIn('hf_limiter',settings_keys(c))
        x,y,w,h=dict(settings_rows(13,c))['hf_limiter']
        before=[dict(d.values) for d in session.controllers]
        for phase in ('down','up'):c.touch([phase,1,x+20,y+20],10)
        self.assertTrue(c.hf_limiter);session.router.sync_shared(0)
        self.assertTrue(other.hf_limiter);self.assertEqual(value(other,'hf_limiter'),'ON')
        self.assertEqual([d.values for d in session.controllers],before)
        c.focus='hf_limiter';c.settings_index=settings_keys(c).index('hf_limiter');c.settings_level='EDIT'
        c.turn('OP',1,11)  # Operator direction normalized once: clockwise enables.
        self.assertFalse(c.hf_limiter)
        c.shift=True;c.turn('OP',-1,12);self.assertTrue(c.hf_limiter)
        self.assertIn((39,True),c.audio.calls);self.assertIn((39,False),c.audio.calls)

    def test_saved_once_and_hydrated_for_either_focus(self):
        session=test_settings_scope.Tests().make();session.controllers[1].setting('hf_limiter');session.router.sync_shared(1)
        saved=session.preference_value();self.assertTrue(saved['global_settings']['hf_limiter'])
        self.assertTrue(all('hf_limiter' not in d for d in saved['decks']))
        for p in normalize_preferences(saved)[1]:
            c=Controls(Audio(),lambda _:None);c.restore(p);self.assertTrue(c.hf_limiter)
        session.controllers[0].setting('hf_limiter');session.router.sync_shared(0)
        self.assertTrue(all(not c.hf_limiter for c in session.controllers))

    def test_borrowed_deck_routes_to_shared_session_not_per_deck_processing(self):
        fake=SimpleNamespace(owner=SimpleNamespace(set_hf_limiter=Mock()),lib=SimpleNamespace(deck_set=Mock()),handle=12)
        NativeAudio.set(fake,39,True)
        fake.owner.set_hf_limiter.assert_called_once_with(True);fake.lib.deck_set.assert_not_called()
        fake.owner=None;NativeAudio.set(fake,39,False);fake.lib.deck_set.assert_called_once_with(12,39,False)

if __name__=='__main__':unittest.main()
