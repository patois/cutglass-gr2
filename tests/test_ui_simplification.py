# SPDX-License-Identifier: MIT
"""Migration and real-input-path checks for the reduced performance setup."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry,SETTINGS_KEYS,SETTINGS_SUBPAGES,settings_rows,settings_keys
from file_timeline import TRACK_MODES,track_mode,track_policy
from last_setting import validate,ELIGIBLE
from session_controls import SessionControls
from test_controls import Audio


class Tests(unittest.TestCase):
    def test_gain_upgrade_preserves_audible_product_and_has_no_hidden_mute(self):
        for level,cut in product((0,.3,.8,1),(0,.2,1)):
            old=dict(mix_schema=1,values=dict(level=level,cut=cut,eq_trim=.7))
            original=deepcopy(old);c=Controls(Audio(),lambda _:None)
            c.restore(old);self.assertEqual(old,original)
            self.assertAlmostEqual(c.values['level'],level*cut)
            self.assertEqual(c.values['cut'],1);self.assertEqual(c.values['eq_trim'],.7)
            c.restore(dict(mix_schema=1,values=dict(c.values)))
            self.assertAlmostEqual(c.values['level'],level*cut);self.assertEqual(c.values['cut'],1)
        self.assertNotIn('cut',ELIGIBLE)
        self.assertEqual(SETTINGS_KEYS[2],('level','eq_trim'))

    def test_retired_pixel_angle_saved_flags_migrate_without_changing_zoom_choice(self):
        for zoom in (None,False,True):
            saved=dict(overview_scale=False,fixed_zoom_travel=False,zoom_compensation=zoom,
                       width_mm=180,height_mm=75,overview_zoom=.3)
            before=deepcopy(saved);g=Geometry.from_preferences(saved)
            self.assertEqual(saved,before);self.assertEqual(g.scratch_response,'STANDARD')
            self.assertEqual(g.compensates_zoom,zoom is True)
            self.assertAlmostEqual(g.scratch_delta(.3,.4,0),.1*(.3 if zoom else 1))
            self.assertTrue(g.overview_scale)
            with self.assertRaises(ValueError):g.scratch_response='LEGACY ANGLE'
            with self.assertRaises(ValueError):g.travel_mode='ANGLE'

    def test_every_saved_playlist_pair_has_one_editable_policy(self):
        combinations=set(product(('OFF','SINGLE','ALL'),('FORWARD','REVERSE','RANDOM')))
        self.assertEqual({track_policy(m) for m in TRACK_MODES},combinations)
        c=Controls(Audio(),lambda _:None);c.change_view(2);c.settings_category(6)
        self.assertEqual(settings_keys(c),('playback_policy','track_action'))
        for pair in combinations:
            c.restore(dict(repeat=pair[0],order=pair[1],shuffle_seed=123))
            self.assertEqual(track_policy(track_mode(c.repeat,c.order)),pair)
            c.playlist_choice(1);c.playlist_choice(-1)
            self.assertEqual((c.repeat,c.order),pair)

    def test_subpage_touch_and_operator_share_entry_back_and_value_editing(self):
        for key,page in SETTINGS_SUBPAGES.items():
            parent={11:3,12:1,13:8}[page]
            for touch in (False,True):
                c=Controls(Audio(),lambda _:None);c.change_view(2);c.settings_category(parent)
                if touch:
                    x,y,w,h=dict(settings_rows(parent))[key]
                    for phase in ('down','up'):c.touch([phase,1,x+20,y+h/2],10)
                else:
                    c.settings_index=settings_keys(c).index(key);c.settings_push()
                self.assertEqual(c.settings_page,page);self.assertEqual(c.settings_level,'ITEMS')
                c.settings_push();self.assertEqual(c.settings_level,'EDIT')
                c.settings_push(True);self.assertEqual(c.settings_level,'ITEMS')
                c.settings_push(True);self.assertEqual(c.settings_page,parent);self.assertEqual(c.focus,key)
                self.assertFalse(c.contacts)

    def test_shift_right1_is_inert_in_utility_but_still_fine_in_eq(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls(cs)
        cs[0].encoder_bank='UTILITY';cs[0].source_pending='other';cs[0].source_manual=True
        for delta in (-4,4):
            cs[0].shift=True;r.message(dict(type='panel',event=['turn','RIGHT1',delta],timestamp=10))
            self.assertEqual((cs[0].cue_source,cs[0].source_pending,cs[0].source_manual),('MAIN','other',True))
            self.assertFalse(cs[0].audio.calls)
        cs[0].encoder_bank='DJ EQ';before=cs[0].values['eq_high']
        r.message(dict(type='panel',event=['turn','RIGHT1',1],timestamp=11))
        self.assertGreater(cs[0].values['eq_high'],before)

    def test_old_quick_setting_bindings_cannot_reactivate_retired_controls(self):
        for old,new in (('cut','level'),('order','playback_policy'),('repeat','playback_policy'),('travel','scratch_response')):
            self.assertEqual(validate(dict(key=old,deck=1))['key'],new)
        self.assertEqual(validate(dict(key=[]))['key'],'theme')

    def test_advanced_state_remains_per_deck_and_global_processing_stays_global(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls(cs)
        cs[0].setting('tracking');cs[0].setting('hand_follow');cs[0].setting('radius_lock')
        r.sync_shared(0)
        self.assertEqual((cs[1].tracking,cs[1].hand_follow,cs[1].radius_lock),(True,'CURRENT',False))
        cs[0].setting('scratch_prediction');r.sync_shared(0);self.assertTrue(cs[1].scratch_prediction)
