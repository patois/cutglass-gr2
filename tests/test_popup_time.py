# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from test_controls import Audio
from session_controls import SessionControls
from settings_scope import GlobalSettings,snapshot,hydrate,strip,scope
from popup_time import CHOICES,SECONDS,duration

class Tests(unittest.TestCase):
 def test_validated_global_saved_choice_and_three_use_case_profiles(self):
  a=Controls(Audio(),lambda _:None);b=Controls(Audio(),lambda _:None)
  for mode in CHOICES:
   a.restore({'popup_time':mode});self.assertEqual(a.popup_time,mode)
   saved=snapshot(a);GlobalSettings(a).apply(b);self.assertEqual(b.popup_time,mode)
   restored=Controls(Audio(),lambda _:None);restored.restore(hydrate({'values':{}},saved));self.assertEqual(restored.popup_time,mode)
   self.assertEqual(scope('popup_time',a),'GLOBAL')
   for kind,values in SECONDS.items():self.assertEqual(duration(a,kind),values[CHOICES.index(mode)])
   self.assertNotIn('popup_time',strip({'popup_time':mode,'values':{},'geometry':{}}))
  a.restore({'popup_time':'INVALID'});self.assertEqual(a.popup_time,'MEDIUM')
  for values in SECONDS.values():self.assertTrue(values[0]<values[1]<values[2])
 def test_click_operator_and_remembered_shortcut_are_discrete_and_shared(self):
  cs=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls(cs)
  c=cs[0];c.change_view(2);c.settings_category(3);c.setting('popup_time');r.sync_shared(0)
  self.assertEqual([x.popup_time for x in cs],['LONG','LONG'])
  c.edit_setting('OP','popup_time',-1,1);self.assertEqual(c.popup_time,'MEDIUM')
  c.remember_setting('popup_time');c.change_view(0)
  for event in (['button','SETTINGS',True],['turn','OP',-1],['button','SETTINGS',False]):r.message(dict(type='panel',event=event,timestamp=2))
  self.assertEqual(c.popup_time,'LONG');self.assertEqual(c.view,0)
 def test_feedback_and_browsing_use_selected_duration(self):
  c=Controls(Audio(),lambda _:None);c.file_info.update(mode=True);c.shift=True
  for mode in CHOICES:
   c.popup_time=mode
   with patch('controls.time.monotonic',return_value=10):c.edit_setting('RIGHT1','level',1,10)
   self.assertEqual(c.encoder_popup[2],10+duration(c))
   r=SessionControls([c,Controls(Audio(),lambda _:None)])
   with patch('session_controls.time.monotonic',return_value=20):r.button_feedback('ENV',0)
   self.assertEqual(c.button_popup[2],20+duration(c))
 def test_dense_display_cards_fit_without_changing_text_size(self):
  from geometry import settings_rows
  rows=dict(settings_rows(3));self.assertIn('popup_time',rows)
  for x,y,w,h in rows.values():self.assertLessEqual(y+h,540)
if __name__=='__main__':unittest.main()
