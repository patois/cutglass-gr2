# SPDX-License-Identifier: MIT
from pathlib import Path
from types import SimpleNamespace
import sys
import threading
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_app import PerformanceSession
from session_controls import SessionControls
from monitors import monitor_source
from settings_ui import input_lights
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        owner=self
        class Deck(Audio):
            def __init__(self,index):super().__init__();self.index=index;self.source=('other','analog')[index]
            def switch(self,source,jump):
                if source=='other' and owner.decks[1-self.index].source=='other':raise ValueError('Decks cannot record each other')
                self.source=source;self.calls.append(('switch',source))
        class File:
            playlist=object()
            def __init__(self):self.desired=False
            def snapshot(self):return dict(desired=self.desired)
            def set_mode(self,value):self.desired=value
        self.s=PerformanceSession.__new__(PerformanceSession);self.s.source_lock=threading.RLock()
        self.decks=[Deck(0),Deck(1)];self.s.audio=SimpleNamespace(decks=self.decks)
        self.s.files=[File(),File()]
        self.s.controllers=[Controls(a,lambda name,i=i:self.s.action(i,name)) for i,a in enumerate(self.decks)]
        self.s.router=SessionControls(self.s.controllers,1)
        for c,a in zip(self.s.controllers,self.decks):c.source=a.source
    def test_feedback_choice_is_browsable_and_never_activates_before_popup_closes(self):
        c=self.s.controllers[1]
        self.s.preview_source(1,2);self.assertEqual(c.source_pending,'other')
        self.assertEqual(c.source_preview_error,'FEEDBACK LOOP');self.assertEqual(c.source,'analog')
        self.s.poll_sources(c.encoder_popup[2]-.01);self.assertEqual(c.source,'analog')
        self.s.preview_source(1,1);self.assertEqual(c.source_pending,'file');self.assertFalse(c.source_preview_error)
        self.assertFalse(self.s.files[1].desired)
        self.s.poll_sources(c.encoder_popup[2]+.01);self.assertTrue(self.s.files[1].desired)
        self.assertIsNone(c.encoder_popup);self.assertIsNone(c.source_pending)
    def test_invalid_activation_retains_cursor_so_the_next_turn_can_advance(self):
        c=self.s.controllers[1];self.s.preview_source(1,2);self.s.poll_sources(float('inf'))
        self.assertEqual(c.source,'analog');self.assertEqual(c.source_cursor,'other')
        self.s.preview_source(1,1);self.assertEqual(c.source_pending,'file')
    def test_valid_capture_waits_and_another_turn_restarts_timeout(self):
        c=self.s.controllers[1];self.s.preview_source(1,1);first=c.encoder_popup[2]
        self.assertEqual(c.source,'analog');self.assertEqual(monitor_source(c),'ANLG')
        self.assertEqual([name for name,on in input_lights(c) if on],['usb'])
        self.s.preview_source(1,3) # Wrap back to analog; still no switch.
        self.s.poll_sources(first-.01);self.assertEqual(self.decks[1].calls,[])
        self.s.preview_source(1,1);self.s.poll_sources(c.encoder_popup[2]+.01)
        self.assertEqual(c.source,'usb');self.assertEqual(monitor_source(c),'USB')
    def test_file_preview_keeps_an_already_open_empty_browser_open(self):
        c=self.s.controllers[1];c.view=3;c.browser=SimpleNamespace(open=lambda:None)
        self.s.files[1].playlist=None
        self.s.preview_source(1,3);self.s.poll_sources(float('inf'))
        self.assertEqual(c.view,3);self.assertEqual(c.source,'analog')
        self.assertFalse(self.s.files[1].desired)

    def test_input_loss_cancels_the_pending_activation(self):
        c=self.s.controllers[1];self.s.preview_source(1,1);c.reset_input();self.s.poll_sources(float('inf'))
        self.assertEqual(c.source,'analog');self.assertFalse(any(key=='switch' for key,value in self.decks[1].calls))
    def test_lane_names_follow_active_route_and_file_mode(self):
        c=self.s.controllers[1];c.deck_index=1
        for source,label in (('analog','ANLG'),('usb','USB'),('other','DECK1')):
            c.source=source;self.assertEqual(monitor_source(c),label)
        c.file_info['mode']=True;self.assertEqual(monitor_source(c),'FILE')
    def test_invert_pan_reverses_both_axes_without_changing_other_cameras(self):
        self.s.router.choose_view(2);c=self.s.router.current
        self.s.router.message(dict(type='panel',event=['turn','RIGHT3',1],timestamp=10))
        x=c.combined_pan_x;c.reset_camera();c.acceleration.history.clear()
        c.setting('invert_pan');self.s.router.sync_shared(1)
        self.assertTrue(self.s.controllers[0].invert_pan)
        self.s.router.message(dict(type='panel',event=['turn','RIGHT3',1],timestamp=11))
        self.assertAlmostEqual(c.combined_pan_x,-x)
        c.shift=True
        self.s.router.message(dict(type='panel',event=['turn','RIGHT3',1],timestamp=12))
        c.shift=False
        self.assertLess(c.combined_pan_y,0)
        self.assertEqual((self.s.controllers[0].combined_pan_x,self.s.controllers[0].combined_pan_y),(0,0))

if __name__=='__main__':unittest.main()
