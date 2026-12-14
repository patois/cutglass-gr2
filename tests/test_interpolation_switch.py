# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from geometry import settings_rows
from settings_ui import value,help_default
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_touch_and_operator_share_policy_without_changing_other_controls(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls(cs)
        for selected in (0,1):
            r.select(selected);c=r.current;c.change_view(2);c.settings_category(8)
            before=[(dict(x.values),dict(x.geometry.__dict__),x.tracking,x.cartridge) for x in cs]
            x,y,w,h=dict(settings_rows(8))['scratch_interpolation']
            r.message(dict(type='touch_contact',event=['down',51,x+30,y+30],timestamp=10));r.message(dict(type='touch_contact',event=['up',51,x+30,y+30],timestamp=10.01))
            self.assertEqual([x.scratch_interpolation for x in cs],['PREVIOUS']*2)
            self.assertTrue(all((38,True) in x.audio.calls for x in cs))
            c.focus='scratch_interpolation';c.settings_level='EDIT'
            r.message(dict(type='panel',event=['turn','OP',1],timestamp=10.02))  # Normalized anticlockwise selects CURRENT.
            self.assertEqual([x.scratch_interpolation for x in cs],['CURRENT']*2)
            self.assertEqual([(dict(x.values),dict(x.geometry.__dict__),x.tracking,x.cartridge) for x in cs],before)
            self.assertEqual(value(c,'scratch_interpolation'),'CURRENT')
            self.assertEqual(help_default(c,'scratch_interpolation'),'CURRENT')
    def test_restore_validation_and_native_request(self):
        for saved,expected in [('PREVIOUS','PREVIOUS'),('CURRENT','CURRENT'),(None,'CURRENT'),(True,'CURRENT'),('BAD','CURRENT')]:
            a=Audio();c=Controls(a,lambda _:None);c.restore(dict(scratch_interpolation=saved))
            self.assertEqual(c.scratch_interpolation,expected)
            self.assertIn((38,expected=='PREVIOUS'),a.calls)

if __name__=='__main__':unittest.main()
