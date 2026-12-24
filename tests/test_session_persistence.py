# SPDX-License-Identifier: MIT
from pathlib import Path
from types import SimpleNamespace
import sys
import ctypes as C
import tempfile
import threading
import wave
from unittest.mock import patch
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

class ExportTests(unittest.TestCase):
    def setUp(self):
        self.session=s=PerformanceSession.__new__(PerformanceSession)
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        s.root=Path(tmp.name);s.exports=[None,None];s.event_lock=threading.RLock()
        s.router=None;s.files=[];s.browsers=[]
        s.controllers=[SimpleNamespace(),SimpleNamespace()]
        self.closed=threading.Event()
        s.audio=SimpleNamespace(decks=[],close=self.closed.set)
        self.release=threading.Event()
        self.entered=threading.Event()
        self.ends=[57,93];self.saved=[]
        def save(path,*,end):
            self.entered.set()
            if end==57:self.release.wait(3)
            self.saved.append((path.name,end,self.closed.is_set()))
        for i in range(2):
            s.audio.decks.append(SimpleNamespace(capture_end=lambda i=i:self.ends[i],save=save))
        self.addCleanup(s.close);self.addCleanup(self.release.set)

    def test_slow_export_owns_its_deck_and_end_without_blocking_the_other(self):
        s=self.session
        with s.event_lock:
            self.assertTrue(s.action(0,'save'))
            self.assertTrue(self.entered.wait(1))
            self.ends[0]+=128
            self.assertFalse(s.action(0,'save'))
            self.assertTrue(s.action(1,'save'))
        s.exports[1].join(1)
        self.assertEqual(self.saved,[('capture-deck2.wav',93,False)])
        self.assertEqual(s.controllers[1].button_popup[1],'CAPTURE-DECK2.WAV SAVED')
        self.release.set()
        s.close()
        self.assertTrue(self.closed.is_set())
        self.assertEqual(self.saved[-1],('capture-deck1.wav',57,False))

    def test_export_failure_is_reported_and_retryable(self):
        s=self.session
        self.ends[0]=0
        self.assertFalse(s.action(0,'save'));self.assertIsNone(s.exports[0])
        self.ends[0]=42
        with patch.object(s.audio.decks[0],'save',side_effect=OSError('full')):
            self.assertTrue(s.action(0,'save'));s.exports[0].join()
        self.assertEqual(s.controllers[0].button_popup[1],'WAV SAVE FAILED')
        self.assertTrue(s.action(0,'save'));s.exports[0].join()
        self.assertEqual(self.saved,[('capture-deck1.wav',42,False)])

    def test_exact_stereo_wav_and_atomic_failure(self):
        from audio import Audio as Native
        a=Native.__new__(Native);a.handle=1
        data=bytes(range(24))
        def snapshot(handle,dest,frames,end):
            C.memmove(dest,data,len(data))
            return len(data)//4 if end==frames==6 else -2
        fn=C.CFUNCTYPE(C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_uint64)(snapshot)
        a.lib=SimpleNamespace(deck_snapshot_at=fn)
        path=self.session.root/'capture-deck1.wav'
        a.save(path,end=6)
        with wave.open(str(path),'rb') as f:
            self.assertEqual((f.getnchannels(),f.getsampwidth(),f.getframerate()),(2,2,48000))
            self.assertEqual(f.readframes(7),data)
        original=path.read_bytes()
        with patch.object(Path,'replace',side_effect=OSError('full')):
            with self.assertRaises(OSError):a.save(path,end=6)
        with self.assertRaises(ValueError):a.save(path,end=7)
        self.assertEqual(path.read_bytes(),original)
        self.assertEqual(list(path.parent.iterdir()),[path])

if __name__=='__main__':unittest.main()
