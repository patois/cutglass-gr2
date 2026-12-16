# SPDX-License-Identifier: MIT
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from file_browser import FileBrowser,Entry
from geometry import LOAD_CONFIRM_BUTTONS
from test_controls import Audio
from settings_ui import input_lights

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.root=Path(self.temp.name).resolve()
        self.paths=(self.root/'one.wav',self.root/'two.wav')
        self.browser=FileBrowser(self.root,root=self.root);self.browser.close()
        self.browser.entries=tuple(Entry(p,False) for p in self.paths);self.browser.set_selection(self.paths)
        self.loads=[]
        def action(name):
            if name=='file_load':self.loads.append(self.c.load_paths)
        self.c=Controls(Audio(),action);self.c.browser=self.browser;self.c.view=3;self.c.deck_index=1
    def tearDown(self):self.temp.cleanup()
    def push(self,shift=False):
        if shift:self.c.button('SHIFT',True)
        self.c.button('OP_PUSH',True)
        if shift:self.c.button('SHIFT',False)
        self.c.button('OP_PUSH',False)
    def test_default_yes_confirms_frozen_ordered_selection(self):
        self.c.browser_action('LOAD');self.assertEqual(self.c.load_question,self.paths);self.assertTrue(self.c.load_yes)
        self.assertFalse(self.loads);self.browser.set_selection(reversed(self.paths))
        self.push();self.assertEqual(self.loads,[self.paths]);self.assertEqual(self.c.view,0)
        self.assertIsNone(self.c.load_paths)
    def test_no_and_parent_cancel_without_touching_playlist_or_sound(self):
        values=dict(self.c.values)
        for parent in (False,True):
            self.c.browser_action('LOAD')
            if not parent:self.c.turn('OP',-1,10);self.assertFalse(self.c.load_yes)
            self.push(parent);self.assertFalse(self.loads);self.assertEqual(self.c.view,3)
            self.assertIsNone(self.c.load_question);self.assertEqual(self.c.values,values)
    def test_toggle_shared_and_persisted_disables_question(self):
        router=SessionControls((self.c,Controls(Audio(),lambda _:None)))
        self.c.setting('ask_load');router.sync_shared(0)
        self.assertFalse(router.controllers[1].ask_load)
        self.c.browser_action('LOAD');self.assertEqual(self.loads,[self.paths]);self.assertIsNone(self.c.load_question)
        self.c.restore(dict(ask_load=False));self.assertFalse(self.c.ask_load)
        self.c.restore({});self.assertTrue(self.c.ask_load)
    def test_modal_blocks_underlying_file_and_parameter_changes_and_touch_cancel_is_safe(self):
        self.c.browser_action('LOAD');values=dict(self.c.values);selected=self.browser.snapshot()['selected']
        self.c.button('REC',True);self.c.button('REC',False);self.c.turn('TOP1',10,10)
        self.assertEqual(self.browser.snapshot()['selected'],selected);self.assertEqual(self.c.values,values)
        x,y,w,h=LOAD_CONFIRM_BUTTONS[0];self.c.touch(['down',11,x+10,y+10],11)
        self.c.touch(['up',11,0,0],11.1);self.assertFalse(self.loads)
        self.c.touch(['down',12,x+10,y+10],11.2);self.c.touch(['cancel',12,x+10,y+10],11.3)
        self.assertFalse(self.loads);self.c.reset_input();self.assertIsNone(self.c.load_question)
    def test_switching_decks_cancels_a_held_confirmation(self):
        router=SessionControls((self.c,Controls(Audio(),lambda _:None)))
        self.c.browser_action('LOAD');self.c.button('OP_PUSH',True)
        router.select(1);self.c.button('OP_PUSH',False)
        self.assertIsNone(self.c.load_question);self.assertFalse(self.loads)

    def test_empty_selection_never_opens_question(self):
        self.browser.set_selection([]);self.c.browser_action('LOAD')
        self.assertIsNone(self.c.load_question);self.assertFalse(self.loads)
    def test_input_lights_follow_actual_choice_count_pending_file_and_current_capture(self):
        for source in ('analog','usb','other'):
            self.c.source=source;lights=input_lights(self.c)
            self.assertEqual(len(lights),4);self.assertEqual([name for name,on in lights if on],[source])
        self.c.file_info['desired']=True
        self.assertEqual([name for name,on in input_lights(self.c) if on],['file'])
        self.assertEqual(len(input_lights(self.c,('analog','usb','other','file','extra'))),5)

if __name__=='__main__':unittest.main()
