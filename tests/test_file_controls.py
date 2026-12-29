# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import tempfile
import time
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from file_browser import FileBrowser,ROW_RECTS,ACTIONS
class Audio:
    def __init__(self):self.calls=[]
    def set(self,key,value):self.calls.append((key,value))
    def status(self):return SimpleNamespace(playing=True,recording=True)
class Deck:
    def __init__(self):self.turns=[];self.seeks=0;self.sequence=0;self.selected=0
    def select(self,delta):
        self.turns.append(delta);self.selected+=int(delta);return self.sequence,self.selected
    def confirm_selected(self,action='LOAD NOW',expected=None):
        self.action=action
        return self.seek_selected(expected)
    def seek_selected(self,expected=None):
        if expected is not None and expected!=(self.sequence,self.selected):return False
        self.seeks+=1;return True
class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name).resolve()
        (self.root/'folder').mkdir();(self.root/'a.wav').write_bytes(b'fixture');(self.root/'b.mp3').write_bytes(b'fixture');(self.root/'ignore.txt').write_text('fixture')
        self.audio=Audio();self.actions=[];self.c=Controls(self.audio,self.actions.append);self.browser=FileBrowser(self.root,root=self.root);self.c.browser=self.browser
    def tearDown(self):self.browser.close();self.temp.cleanup()
    def loaded(self):
        end=time.monotonic()+2
        while time.monotonic()<end:
            if not self.browser.snapshot()['loading']:return
            time.sleep(.005)
        self.fail('Directory scan timed out')
    def release(self,name):self.c.button(name,True);self.c.button(name,False)
    def shifted_preset(self):
        self.c.button('SHIFT',True);self.c.button('PRESET',True);self.c.button('SHIFT',False);self.c.button('PRESET',False)
    def test_browser_ordered_selection_and_modal_contacts(self):
        self.c.touch(['down',1,512,200],1);self.shifted_preset();self.loaded()
        self.assertEqual(self.c.view,3);self.assertEqual(self.c.contacts[1][0],'blocked')
        entries=self.browser.snapshot()['entries'];self.assertEqual([e.name for e in entries],['..','folder','a.wav','b.mp3'])
        for ident,row in ((11,2),(12,3)):
            x,y,w,h=ROW_RECTS[row];self.c.touch(['down',ident,x+100,y+20],2)
        self.c.touch(['up',11,150,ROW_RECTS[2][1]+20],2.1)
        self.assertIn(12,self.c.contacts)
        self.c.touch(['up',12,150,ROW_RECTS[3][1]+20],2.2)
        self.assertEqual(self.browser.snapshot()['selected'],(self.root/'a.wav',self.root/'b.mp3'))
        self.browser.action('ALL HERE');self.assertEqual(len(self.browser.snapshot()['selected']),2)
        self.release('PRESET');self.assertIsNotNone(self.c.load_question);self.assertTrue(self.c.load_yes)
        self.release('OP_PUSH');self.assertIn('file_load',self.actions);self.assertEqual(self.c.view,0)
        self.assertEqual([call for call in self.audio.calls if call[0]==10],[(10,1),(10,0)])
    def test_operator_direction_and_no_acceleration_for_file_choices(self):
        self.c.file_deck=Deck();self.c.file_info.update(mode=True,names=('a','b'))
        self.c.shift=False
        self.c.turn('OP',-1,10);self.c.turn('OP',-1,10.01);self.c.turn('OP',1,10.02)
        self.c.turn('OP',-3,10.03);self.c.shift=False
        self.assertEqual(self.c.file_deck.turns,[1,1,-1,3]);self.assertEqual(self.c.values['pitch'],0)
        self.c.touch(['down',3,512,200],11);self.release('OP_PUSH')
        self.assertEqual(self.c.file_deck.seeks,1);self.assertEqual(self.c.contacts[3][0],'blocked')
        self.assertIn((10,0),self.audio.calls)
    def test_file_operator_previews_inputs_without_seeking_or_releasing(self):
        self.c.file_deck=Deck();self.c.file_info['mode']=True
        self.c.touch(['down',3,512,200],11)
        self.c.shift=True;self.c.turn('OP',-1,11.01);self.release('OP_PUSH');self.c.shift=False
        self.assertIn('input_manual',self.actions);self.assertEqual(self.c.file_deck.turns,[])
        self.assertEqual(self.c.file_deck.seeks,0);self.assertEqual(self.c.contacts[3][0],'disk')
    def test_track_push_works_with_shift_held_or_released(self):
        for held in (False,True):
            self.c.file_deck=Deck();self.c.file_info['mode']=True
            self.c.shift=False;self.c.turn('OP',-1,11)
            self.c.shift=held;self.release('OP_PUSH');self.c.shift=False
            self.assertEqual(self.c.file_deck.seeks,1);self.assertNotIn('file_mode',self.actions)
    def test_track_candidate_invalidates_after_press_changes_or_replacement(self):
        self.c.file_deck=Deck();self.c.file_info['mode']=True
        for change in ('turn','replace','input','view','loss'):
            self.c.view=0;self.c.shift=False;self.c.turn('OP',-1,11);self.c.button('OP_PUSH',True)
            if change=='turn':self.c.turn('OP',-1,11.01)
            elif change=='replace':self.c.file_deck.sequence+=1
            elif change=='input':self.c.shift=True;self.c.turn('OP',-1,11.01)
            elif change=='view':self.c.change_view(2)
            else:self.c.reset_input()
            self.c.shift=False;self.c.button('OP_PUSH',False)
            self.assertEqual(self.c.file_deck.seeks,0);self.assertNotIn('file_mode',self.actions)
    def test_browser_navigation_and_recovery_chord_do_not_load(self):
        self.shifted_preset();self.loaded();self.c.turn('OP',-2,10)
        self.release('OP_PUSH');self.assertEqual(self.browser.snapshot()['selected'],(self.root/'a.wav',))
        self.c.button('PLAY',True);self.c.button('PRESET',True);self.c.button('PLAY',False);self.c.button('PRESET',False)
        self.assertNotIn('file_load',self.actions)
        self.release('MAC');self.assertEqual(self.c.view,0)
        self.c.button('SHIFT',True);self.c.button('PLAY',True);self.c.button('SHIFT',False);self.c.button('PLAY',False)
        self.assertIn('live',self.actions);self.assertIn((14,1),self.audio.calls)
    def test_plain_operator_toggles_mode_using_press_time_modifier(self):
        self.c.file_deck=Deck();self.c.file_info.update(mode=True,names=('a','b'))
        self.c.set('pitch',.03);self.audio.calls.clear()
        self.c.button('OP_PUSH',True);self.c.button('SHIFT',True)
        self.c.button('OP_PUSH',False);self.c.button('SHIFT',False)
        self.assertIn('file_mode',self.actions);self.assertEqual(self.c.file_deck.seeks,0)
        self.assertEqual(self.c.values['pitch'],.03);self.assertFalse(any(key in (2,14,15) for key,value in self.audio.calls))
    def test_shift_play_resets_file_source_instead_of_switching_to_live(self):
        self.c.file_deck=Deck();self.c.file_info['mode']=True
        self.c.button('SHIFT',True);self.c.button('PLAY',True)
        self.c.button('SHIFT',False);self.c.button('PLAY',False)
        self.assertIn('file_start',self.actions);self.assertNotIn('live',self.actions)
        self.assertFalse(any(key in (1,14,15) for key,value in self.audio.calls))

    def test_settings_file_actions_do_not_edit_sound(self):
        before=dict(self.c.values);self.release('MAC');self.loaded();self.assertEqual(self.c.view,3)
        self.c.browser_action('BACK');self.c.shift=False;self.release('OP_PUSH');self.assertIn('file_mode',self.actions)
        self.assertEqual(self.c.values,before)

    def test_file_operator_wraps_preview_only_in_both_directions(self):
        import threading
        from file_deck import FileDeck
        deck=FileDeck.__new__(FileDeck)
        deck.lock=threading.Lock()
        deck.sequence=7
        deck.selected=0
        deck.playlist=SimpleNamespace(tracks=tuple(range(5)))
        self.c.file_deck=deck
        self.c.file_info.update(mode=True,names=tuple('ABCDE'))
        for step,(raw,want) in enumerate(((1,4),(-1,0),(12,3),(-7,0))):
            self.c.turn('OP',raw,10+step)
            self.assertEqual(self.c.op_track_pending,(7,want))
        self.assertEqual(self.actions,[])
        deck.playlist.tracks=(0,)
        self.assertEqual(deck.select(-1),(7,0))
        deck.playlist.tracks=()
        self.assertIsNone(deck.select(1))

if __name__=='__main__':unittest.main()
