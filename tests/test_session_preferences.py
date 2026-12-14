# SPDX-License-Identifier: MIT
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from session_app import normalize_preferences

class Tests(unittest.TestCase):
    def test_single_deck_migration_retains_music_and_calibration_without_old_mix(self):
        saved=dict(source='usb',vinyl_source='FILE',playlist_paths=['one.wav','two.flac'],selected_track=1,
                   geometry=dict(width_mm=153.6,height_mm=90,overview_scale=False),values=dict(pitch=.02,mix=1,input_gain=1.5))
        before=deepcopy(saved);root,decks,selected,mix=normalize_preferences(saved)
        self.assertEqual(saved,before);self.assertEqual(decks[0]['playlist_paths'],saved['playlist_paths'])
        self.assertEqual(decks[0]['values']['pitch'],.02);self.assertNotIn('mix',decks[0]['values'])
        self.assertEqual(decks[1]['source'],'analog');self.assertEqual(decks[1]['geometry'],saved['geometry'])
        self.assertNotIn('playlist_paths',decks[1]);self.assertEqual((selected,mix),(0,0))
    def test_modern_session_preserves_selection_and_shared_mix(self):
        value=dict(session_schema=2,decks=[dict(source='other'),dict(source='analog')],selected_deck=1,session_mix=.5)
        _,decks,selected,mix=normalize_preferences(value)
        self.assertEqual([d['source'] for d in decks],['other','analog']);self.assertEqual((selected,mix),(1,.5))
    def test_malformed_and_nonfinite_state_is_bounded(self):
        for value in (None,[],{'session_schema':2,'decks':[{}]},
                      dict(session_schema=2,decks=[dict(source='bad',values=[]),{}],selected_deck=True,session_mix=float('nan'))):
            _,decks,selected,mix=normalize_preferences(value)
            self.assertEqual(len(decks),2);self.assertIn(selected,(0,1));self.assertEqual(mix,0)
            self.assertEqual([d['source'] for d in decks],['analog','usb'])
    def test_theme_roundtrip_derives_deck_art_and_material_without_legacy_pickers(self):
        from controls import Controls
        from session_controls import SessionControls
        from labels import PRESSINGS
        from test_controls import Audio
        for theme in PRESSINGS:
            saved=dict(session_schema=2,decks=[dict(theme=theme,source='analog',label='NIGHT',vinyl_color='JADE'),
                                             dict(theme=theme,source='usb',label_target=2)])
            _,decks,_,_=normalize_preferences(saved)
            controllers=[Controls(Audio(),lambda _:None) for _ in range(2)]
            for c,prefs in zip(controllers,decks):c.restore(prefs)
            router=SessionControls(controllers)
            self.assertEqual([c.theme for c in controllers],[theme,theme])
            self.assertEqual([c.label for c in controllers],[theme+'/1',theme+'/2'])
            self.assertEqual(tuple(c.vinyl_color for c in controllers),PRESSINGS[theme][3])

    def test_old_individual_palettes_migrate_to_one_saved_selection(self):
        from controls import Controls
        from session_controls import SessionControls
        from test_controls import Audio
        for selected in (0,1):
            for themes,expected in ((('EMBER','PAPER'),('EMBER','PAPER')[selected]),
                                    (('bad','PAPER'),'PAPER'),(('bad',None),'SILVER')):
                saved=dict(session_schema=2,selected_deck=selected,
                           decks=[dict(theme=t) for t in themes])
                before=deepcopy(saved)
                _,decks,focus,_=normalize_preferences(saved)
                self.assertEqual(saved,before)
                self.assertEqual([d['theme'] for d in decks],[expected,expected])
                cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
                for c,prefs in zip(cs,decks):c.restore(prefs)
                router=SessionControls(cs,focus)
                router.select(1-focus)
                self.assertEqual([c.theme for c in cs],[expected,expected])
                _,again,_,_=normalize_preferences(dict(session_schema=2,decks=decks))
                self.assertEqual([d['theme'] for d in again],[expected,expected])

    def test_invalid_feedback_is_retained_for_native_atomic_rejection(self):
        _,decks,_,_=normalize_preferences(dict(session_schema=2,decks=[dict(source='other'),dict(source='other')]))
        self.assertEqual([d['source'] for d in decks],['other','other'])
if __name__=='__main__':unittest.main()
