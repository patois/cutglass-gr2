# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from geometry import Geometry,settings_rows
from deck_scene import pitch_from_y
from settings_scope import scope
from live_edge import feedback
from control_guide import controls
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_guard_is_per_deck_defaults_on_and_has_safe_restore(self):
        a,b=Controls(Audio(),lambda _:None),Controls(Audio(),lambda _:None)
        router=SessionControls((a,b));self.assertTrue(a.live_guard and b.live_guard)
        a.setting('live_guard');router.sync_shared(0)
        self.assertFalse(a.live_guard);self.assertTrue(b.live_guard)
        self.assertEqual(scope('live_guard',a),'DECK 1')
        self.assertEqual(a.audio.calls[-1],(42,False))
        a.restore(dict(live_guard=False));self.assertFalse(a.live_guard)
        for bad in (None,1,'OFF'):
            a.restore(dict(live_guard=bad));self.assertTrue(a.live_guard)
        self.assertIn('live_guard',dict(settings_rows(0)))
    def test_touch_neutral_detent_preserves_encoder_fine_adjustment(self):
        g=Geometry();top=g.overview_project(0,82)[1];bottom=g.overview_project(0,134)[1]
        for pitch in (-.0009487126685472,0,.0009487126685472):
            y=top+(bottom-top)*(1-pitch/.08)/2
            self.assertEqual(pitch_from_y(g,y,8),0)
        pitch=.0015;y=top+(bottom-top)*(1-pitch/.08)/2
        self.assertAlmostEqual(pitch_from_y(g,y,8),pitch)
        c=Controls(Audio(),lambda _:None);c.shift=True;c.turn('TOP1',1,10)
        self.assertGreater(c.values['pitch'],0);self.assertLess(c.values['pitch'],.001)
        c.shift=False;c.values['pitch']=.0001;c.turn('TOP1',-1,11)
        self.assertEqual(c.values['pitch'],0)
        c.turn('TOP1',-1,12);self.assertLess(c.values['pitch'],0)
    def test_feedback_is_explicit_bounded_and_read_only(self):
        self.assertIsNone(feedback(SimpleNamespace(live_guard_active=False)))
        s=SimpleNamespace(live_guard_active=True,live_requested_rate=1.485,live_effective_rate=1.00001)
        title,text=feedback(s);self.assertEqual(title,'LIVE LIMIT')
        self.assertIn('+48.50%',text);self.assertIn('+0.00%',text);self.assertLessEqual(len(text)*6,180)
        c=Controls(Audio(),lambda _:None);c.deck_states=(s,);before=dict(c.values)
        item=next(v for v in controls(c) if v.ident=='TOP1');self.assertIn(text,item.detail)
        self.assertEqual(c.values,before)
