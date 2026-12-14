# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import SETTINGS_KEYS
from session_controls import SessionControls
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_retired_selector_is_absent_and_legacy_preferences_always_request_current(self):
        for saved in ('PREVIOUS','CURRENT',None,True,'BAD'):
            a=Audio();c=Controls(a,lambda _:None);c.restore(dict(scratch_interpolation=saved))
            self.assertFalse(hasattr(c,'scratch_interpolation'))
            self.assertIn((38,False),a.calls);self.assertNotIn((38,True),a.calls)
        self.assertTrue(all('scratch_interpolation' not in keys for keys in SETTINGS_KEYS))
    def test_shared_settings_do_not_restore_old_native_policy(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
        for c in cs:c.restore({'scratch_interpolation':'PREVIOUS'})
        SessionControls(cs)
        self.assertTrue(all(not hasattr(c,'scratch_interpolation') for c in cs))
        self.assertTrue(all(not any(k==38 and v for k,v in c.audio.calls) for c in cs))

if __name__=='__main__':unittest.main()
