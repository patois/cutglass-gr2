# SPDX-License-Identifier: MIT
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls,DEFAULTS,RANGES
from geometry import Geometry
from session_controls import SessionControls
from session_app import PerformanceSession,normalize_preferences
from crossfader import draw_position
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_configuration_roundtrip_retains_all_serialized_deck_choices(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
        for i,c in enumerate(cs):
            for key in DEFAULTS:
                lo,hi=RANGES[key] if key in RANGES else (33,45)
                c.set(key,lo+(hi-lo)*(.3 if i==0 else .7))
            c.encoder_bank='UTILITY';c.theme='RISOGRAPH';c.scope_style='SIMPLE'
            c.radius_lock=i==0;c.scratch_guide=False;c.marker_style=('ARROW','TAPE')[i];c.pitch_range=(8,10)[i]
            c.cartridge='PHONO';c.tracking=False;c.eq_type='ISOLATOR';c.fader_curve='EQUAL POWER'
            c.black_vinyl=True;c.ask_load=False;c.invert_pan=True;c.end_warning=False
            c.encoder_overlay=False;c.button_popups=False;c.transport_bar=False;c.fader_bar=False
            c.beats=False;c.source_to_live=True;c.monitor_layout=('VERTICAL LEFT','OFF')[i]
            c.visuals_linked=False;c.link_scope_gain=True;c.link_scope_layout=False;c.link_scope_window=False
            c.combined_zoom=.3+i*.1;c.combined_pan_x=11+i;c.combined_pan_y=-20-i
            c.output_latency_us=12000;c.settings_page=4
            c.geometry.pan_x=20+i;c.geometry.pan_y=-12-i;c.geometry.focus='INNER';c.geometry.orientation='TOP'
            c.geometry.fixed_zoom_travel=False;c.geometry.overview_scale=False;c.geometry.record_angle=i==0
        r=SessionControls(cs)
        session=PerformanceSession.__new__(PerformanceSession)
        session.controllers=cs;session.router=r;session.deferred_routes=None
        session.audio=SimpleNamespace(mix=.37)
        session.browsers=[SimpleNamespace(snapshot=lambda:{'path':Path('/tmp')})]*2
        saved=session.preference_value();_,decks,selected,mix=normalize_preferences(saved)
        self.assertEqual([d['record_angle'] for d in decks],[True,False])
        self.assertTrue(all('record_angle' not in d['geometry'] for d in decks))  # Older geometry readers retain their camera and old mode.
        self.assertEqual(mix,.37)
        restored=[]
        for prefs in decks:
            c=Controls(Audio(),lambda _:None,Geometry.from_preferences(prefs['geometry']));c.restore(prefs);restored.append(c)
        SessionControls(restored,selected)
        fields=('radius_lock','scratch_guide','encoder_bank','theme','scope_style','marker_style','pitch_range','cartridge','tracking','eq_type','fader_curve','black_vinyl','ask_load','invert_pan','end_warning','encoder_overlay','button_popups','transport_bar','fader_bar','beats','source_to_live','monitor_layout','visuals_linked','link_scope_gain','link_scope_layout','link_scope_window','output_latency_us','settings_page')
        for a,b in zip(cs,restored):
            for key in fields:self.assertEqual(getattr(a,key),getattr(b,key),key)
            for key in DEFAULTS:
                if key not in ('mix','level','cut'):self.assertEqual(a.values[key],b.values[key],key)
            self.assertAlmostEqual(a.values['level']*a.values['cut'],b.values['level']);self.assertEqual(b.values['cut'],1)
            self.assertEqual(dict(a.geometry.__dict__,overview_scale=True),b.geometry.__dict__)
            self.assertEqual((a.combined_zoom,a.combined_pan_x,a.combined_pan_y),(b.combined_zoom,b.combined_pan_x,b.combined_pan_y))

    def test_reopened_fader_shows_first_actual_sample_without_overwriting_saved_mix(self):
        for physical in (0,9830,32768,65535):
            c=Controls(Audio(),lambda _:None);c.set('mix',.75)
            rects=[];d=SimpleNamespace(rect=lambda *args:rects.append(args))
            draw_position(d,c,0,1000,0,(0,0,0),(255,255,255))
            self.assertEqual(len(rects),1)  # Saved target, no invented physical position.
            c.message(dict(type='analog',values={'2':physical}))
            self.assertEqual(c.values['mix'],.75);self.assertTrue(c.pickup)
            rects.clear();draw_position(d,c,0,1000,0,(0,0,0),(255,255,255))
            target,thumb,_=rects
            self.assertEqual(target[0],749)
            self.assertAlmostEqual(thumb[0]+6,1000*physical/65535)
            self.assertEqual(c.previous,physical)

if __name__=='__main__':unittest.main()
