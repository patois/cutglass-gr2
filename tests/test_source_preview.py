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
from settings_ui import input_lights,popup_choices
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        owner=self
        class Deck(Audio):
            def __init__(self,index):super().__init__();self.index=index;self.source=('other','analog')[index]
            def switch(self,source,jump):
                if source=='other' and owner.decks[1-self.index].source=='other' and not owner.s.files[1-self.index].mode:raise ValueError('Decks cannot record each other')
                self.source=source;self.calls.append(('switch',source))
        class File:
            playlist=object()
            def __init__(self):self.desired=False;self.mode=False
            def snapshot(self):return dict(desired=self.desired,mode=self.mode)
            def set_mode(self,value):self.desired=self.mode=value
        self.s=PerformanceSession.__new__(PerformanceSession);self.s.source_lock=threading.RLock();self.s.deferred_routes=None
        self.decks=[Deck(0),Deck(1)];self.s.audio=SimpleNamespace(decks=self.decks)
        self.s.files=[File(),File()]
        self.s.controllers=[Controls(a,lambda name,i=i:self.s.action(i,name)) for i,a in enumerate(self.decks)]
        self.s.router=SessionControls(self.s.controllers,1);self.s.router.current.encoder_bank='UTILITY'
        for c,a in zip(self.s.controllers,self.decks):c.source=a.source
    def test_browser_load_dispatches_replace_or_append_only_to_target_deck(self):
        from unittest.mock import Mock
        self.s.browsers=[SimpleNamespace(safe_path=lambda p:p) for _ in range(2)]
        for file in self.s.files:file.load=Mock();file.append=Mock()
        c=self.s.controllers[1];paths=(Path('/media/beat.wav'),)
        c.load_files(paths)
        self.s.files[1].load.assert_called_once_with(paths);self.s.files[1].append.assert_not_called()
        c.load_files(paths,append=True)
        self.s.files[1].append.assert_called_once_with(paths)
        self.s.files[0].load.assert_not_called();self.s.files[0].append.assert_not_called()

    def test_other_file_deck_is_a_valid_source_but_pending_file_is_not(self):
        c=self.s.controllers[1];self.s.files[0].desired=True
        self.s.preview_source(1,2);self.assertEqual(c.source_preview_error,'FEEDBACK LOOP')
        self.s.cancel_source_preview(1);self.s.files[0].mode=True
        self.s.preview_source(1,2);self.assertEqual(c.source_pending,'other');self.assertFalse(c.source_preview_error)
        self.s.poll_sources(float('inf'));self.assertEqual(c.source,'other')
        self.assertTrue(self.s.files[0].mode);self.assertFalse(self.s.files[1].mode)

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
        c=self.s.controllers[1];c.view=3;c.browser=SimpleNamespace(open=lambda:None,clear_pressed=lambda:None)
        self.s.files[1].playlist=None
        self.s.preview_source(1,3);self.s.poll_sources(float('inf'))
        self.assertEqual(c.view,3);self.assertEqual(c.source,'analog')
        self.assertFalse(self.s.files[1].desired)

    def test_input_loss_cancels_the_pending_activation(self):
        c=self.s.controllers[1];self.s.preview_source(1,1);c.reset_input();self.s.poll_sources(float('inf'))
        self.assertEqual(c.source,'analog');self.assertFalse(any(key=='switch' for key,value in self.decks[1].calls))
    def test_popup_distinguishes_actual_file_input_from_analog_preview(self):
        c=self.s.controllers[1];c.file_info['mode']=True;c.source_pending='analog';c.source_manual=True
        cards=popup_choices(c,'source')
        self.assertEqual([name for name,label,active,preview in cards if active],['file'])
        self.assertEqual([name for name,label,active,preview in cards if preview],['analog'])
        self.assertEqual([label for name,label,active,preview in cards if name=='other'],['DECK 1'])
        cards=popup_choices(c,'fader_curve')
        self.assertEqual(sum(active for name,label,active,preview in cards),1)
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

class ManualOperatorTests(unittest.TestCase):
    setUp=Tests.setUp
    def push(self,c,shift=True):
        c.shift=shift;c.button('OP_PUSH',True);c.shift=False;c.button('OP_PUSH',False)
    def turn_input(self,c,delta,stamp):
        c.shift=True;c.turn('OP',delta,stamp);c.shift=False
    def test_shift_push_opens_current_input_without_applying_on_release(self):
        c=self.s.controllers[1]
        for file_mode in (False,True):
            c.cancel_manual_source();c.file_info['mode']=file_mode
            self.s.files[1].mode=self.s.files[1].desired=file_mode
            self.push(c)
            self.assertTrue(c.operator_input_popup);self.assertTrue(c.source_manual)
            self.assertEqual(c.source_pending,'file' if file_mode else 'analog')
            self.assertEqual(self.s.files[1].desired,file_mode)
            self.s.poll_sources(float('inf'));self.assertTrue(c.operator_input_popup)
            c.turn('OP',-1,12);self.push(c,shift=False)
            self.assertIsNone(c.source_pending)

    def test_operator_waits_indefinitely_until_push_and_never_edits_focus(self):
        c=self.s.controllers[1];before=dict(c.values)
        self.turn_input(c,-1,10)
        self.assertEqual(c.source_pending,'usb');self.assertTrue(c.source_manual)
        self.s.poll_sources(float('inf'));self.assertEqual(c.source,'analog')
        self.assertEqual(c.values,before)
        self.push(c);self.assertEqual(c.source,'usb');self.assertIsNone(c.source_pending)
        self.push(c);self.assertEqual(c.source,'usb')
    def test_new_operator_turn_survives_a_delayed_file_mode_report(self):
        self.s.file_markers=[None,None];self.s.selection_restored=[True,True]
        for i,file in enumerate(self.s.files):
            def snapshot(file=file,i=i):
                value=dict(self.s.controllers[i].file_info)
                value.update(mode=file.mode,desired=file.desired,repeat='OFF',order='FORWARD',seed=0,repeat_identity=0)
                return value
            file.snapshot=snapshot
        self.s.poll_files()
        self.s.files[1].mode=self.s.files[1].desired=True
        c=self.s.controllers[1];self.turn_input(c,-1,10)
        self.assertEqual(c.source_pending,'analog')
        self.s.poll_files()
        self.assertTrue(c.source_manual);self.assertEqual(c.source_pending,'analog')
        self.turn_input(c,-1,10.01);self.assertEqual(c.source_pending,'usb')
    def test_file_mode_operator_previews_and_requires_push_to_leave_file(self):
        c=self.s.controllers[1];self.s.files[1].mode=self.s.files[1].desired=True;c.file_info['mode']=True
        self.turn_input(c,-1,10)
        self.assertEqual(c.source_pending,'analog');self.assertTrue(c.source_manual)
        self.s.poll_sources(float('inf'));self.assertTrue(self.s.files[1].mode)
        self.push(c);self.assertFalse(self.s.files[1].mode);self.assertEqual(c.source,'analog')
    def test_deck_change_and_input_loss_cancel_manual_selection(self):
        c=self.s.controllers[1]
        for cancel in (lambda:self.s.router.select(0),c.reset_input,lambda:c.change_view(2)):
            self.s.router.select(1);c.view=0;self.turn_input(c,-1,10)
            c.shift=True;c.button('OP_PUSH',True)
            cancel();self.s.poll_sources(float('inf'));c.shift=False;c.button('OP_PUSH',False)
            self.assertEqual(c.source,'analog');self.assertIsNone(c.source_pending)
    def test_press_owns_candidate_and_shift_state(self):
        c=self.s.controllers[1];self.turn_input(c,-1,10);c.shift=True;c.button('OP_PUSH',True);c.shift=False
        self.turn_input(c,-1,11);c.button('OP_PUSH',False)
        self.assertEqual(c.source,'analog');self.assertEqual(c.source_pending,'other')
        self.push(c);self.assertEqual(c.source,'analog');self.assertEqual(c.source_preview_error,'FEEDBACK LOOP')
        c.turn('OP',-1,12);self.push(c,shift=False)
        self.assertIsNone(c.source_pending);self.assertTrue(self.s.files[1].desired)
    def test_removed_shift_right1_leaves_manual_preview_untouched(self):
        c=self.s.controllers[1];self.turn_input(c,-1,10)
        before=(c.source,c.source_pending,c.cue_source)
        c.shift=True;c.turn('RIGHT1',-1,11);c.shift=False
        self.assertTrue(c.source_manual)
        self.assertEqual((c.source,c.source_pending,c.cue_source),before)

    def test_plain_live_turn_is_inert_and_shift_push_opens_without_changing_route(self):
        c=self.s.controllers[1];before=dict(c.values)
        c.turn('OP',-4,10);self.push(c)
        self.assertEqual(c.source_pending,'analog');self.assertFalse(self.s.files[1].desired)
        self.assertEqual(c.values,before)
        self.push(c,shift=False);self.assertIsNone(c.source_pending)
        self.assertFalse(self.s.files[1].desired)
        self.push(c,shift=False);self.assertTrue(self.s.files[1].desired)

    def test_visible_input_popup_keeps_plain_file_turns_until_closed(self):
        from test_file_controls import Deck
        c=self.s.controllers[1];c.file_deck=Deck();c.file_info['mode']=True
        self.s.files[1].mode=self.s.files[1].desired=True
        c.turn('OP',-1,10);self.assertIsNotNone(c.op_track_pending);self.assertIsNone(c.source_pending)
        self.turn_input(c,-1,11);self.assertIsNone(c.op_track_pending);self.assertEqual(c.source_pending,'analog')
        c.turn('OP',-1,12);self.assertEqual(c.source_pending,'usb');self.assertIsNone(c.op_track_pending)
        self.assertEqual(len(c.file_deck.turns),1)
        c.change_view(2);c.change_view(0)
        c.turn('OP',-1,13);self.assertIsNone(c.source_pending);self.assertIsNotNone(c.op_track_pending)
        self.push(c,shift=False);self.assertEqual(c.file_deck.seeks,1);self.assertTrue(self.s.files[1].mode)

    def test_shift_release_keeps_live_source_selection_and_plain_push_confirms(self):
        c=self.s.controllers[1];before=dict(c.values)
        self.turn_input(c,-1,10)
        c.turn('OP',-1,11)
        self.assertEqual(c.source_pending,'other');self.assertTrue(c.operator_input_popup)
        self.assertEqual(c.source_preview_error,'FEEDBACK LOOP')
        c.turn('OP',1,12)
        self.assertEqual(c.source_pending,'usb')
        self.s.poll_sources(float('inf'));self.push(c,shift=False)
        self.assertEqual(c.source,'usb');self.assertIsNone(c.source_pending)
        self.assertEqual(c.values,before);self.assertFalse(c.operator_input_popup)

    def test_hidden_popups_do_not_capture_but_visible_timed_input_does(self):
        from test_file_controls import Deck
        c=self.s.controllers[1];c.file_deck=Deck();c.file_info['mode']=True
        self.s.files[1].mode=self.s.files[1].desired=True
        for popup in (None,('RIGHT4','zoom',float('inf')),('OP','source',0)):
            self.turn_input(c,-1,10);c.encoder_popup=popup
            c.turn('OP',-1,11)
            self.assertIsNotNone(c.op_track_pending);self.assertIsNone(c.source_pending)
            c.cancel_track_preview()
        c.cancel_manual_source();self.s.preview_source(1,1,manual=False)
        c.turn('OP',-1,12)
        self.assertIsNone(c.op_track_pending);self.assertEqual(c.source_pending,'usb');self.assertTrue(c.source_manual)

    def test_plain_push_promotes_timed_preview_and_freezes_until_release(self):
        c=self.s.controllers[1];self.s.preview_source(1,1,manual=False)
        c.button('OP_PUSH',True);self.assertTrue(c.source_manual)
        self.s.poll_sources(float('inf'));self.assertEqual(c.source,'analog')
        c.button('OP_PUSH',False);self.assertEqual(c.source,'usb');self.assertFalse(c.operator_input_popup)
    def test_plain_press_cannot_apply_a_candidate_changed_after_press(self):
        c=self.s.controllers[1];self.turn_input(c,-1,10)
        c.button('OP_PUSH',True);c.turn('OP',-1,11);c.button('OP_PUSH',False)
        self.assertEqual(c.source,'analog');self.assertEqual(c.source_pending,'other')
    def test_visible_active_input_popup_does_not_toggle_file_mode(self):
        c=self.s.controllers[1];c.encoder_popup=('OP','source',float('inf'))
        c.button('OP_PUSH',True);c.button('OP_PUSH',False)
        self.assertFalse(self.s.files[1].desired);self.assertIsNone(c.encoder_popup)

    def test_every_operator_packet_advances_one_source_and_preserves_direction(self):
        from session import INPUT_CHOICES
        c=self.s.controllers[1];self.turn_input(c,-1,10)
        for n in range(1,33):
            previous=c.source_pending;c.turn('OP',-1,10+n*.005)
            self.assertEqual(c.source_pending,INPUT_CHOICES[(INPUT_CHOICES.index(previous)+1)%4])
        for n in range(32):
            previous=c.source_pending;c.turn('OP',1,11+n*.005)
            self.assertEqual(c.source_pending,INPUT_CHOICES[(INPUT_CHOICES.index(previous)-1)%4])
        self.assertEqual((c.operator_events,c.operator_steps,c.operator_travel),(65,1,65))

    def test_other_deck_readout_is_not_this_decks_input_chooser(self):
        c=self.s.controllers[1];c.encoder_popup=('DECK1','source',float('inf'))
        self.assertFalse(c.operator_input_popup)
        c.encoder_popup=('DECK2','source',float('inf'));self.assertTrue(c.operator_input_popup)

    def test_expiry_before_atomic_input_hold_cannot_toggle_mode_on_release(self):
        c=self.s.controllers[1];self.s.preview_source(1,1,manual=False)
        original=c.action
        def expire(name):
            if name=='input_hold':self.s.cancel_source_preview(1);return None
            return original(name)
        c.action=expire;c.button('OP_PUSH',True);c.button('OP_PUSH',False)
        self.assertEqual(c.source,'analog');self.assertFalse(self.s.files[1].desired)
