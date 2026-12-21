# SPDX-License-Identifier: MIT
from pathlib import Path
import sys,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from file_browser import FileBrowser,Entry
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve()
        self.actions=[[],[]];self.c=[Controls(Audio(),events.append) for events in self.actions]
        for c in self.c:
            c.browser=FileBrowser(self.root,root=self.root);c.browser.close()
        self.r=SessionControls(self.c)
        self.paths=tuple(self.root/f'{i:02}.wav' for i in range(20))
        a=self.c[0];a.view=3;a.browser_return=0
        with a.browser.lock:a.browser.entries=tuple(Entry(p,False) for p in self.paths);a.browser.loading=False;a.browser.cursor=14;a.browser.offset=8
        a.browser.set_selection((self.paths[8],self.paths[2]))
    def edge(self,name,down):self.r.message(dict(type='panel',event=['button',name,down],timestamp=10))
    def switch(self,name):
        self.edge('SHIFT',True);self.edge(name,True);self.edge('SHIFT',False);self.edge(name,False)
    def test_hold_mac_retargets_without_closing_then_tap_closes(self):
        before=self.r.current.browser.snapshot()
        self.edge('MAC',True)
        for name,index in (('WIN',0),('FIL',1),('WIN',0),('FIL',1)):
            self.edge(name,True);self.edge(name,False)
            self.assertEqual((self.r.selected,self.r.current.view),(index,3))
            for key in ('cursor','selected','offset','path'):
                self.assertEqual(self.r.current.browser.snapshot()[key],before[key])
        self.edge('MAC',False)
        self.assertEqual(self.r.current.view,3)
        self.edge('MAC',True);self.edge('MAC',False)
        self.assertEqual(self.r.current.view,0)

    def test_explicit_deck_switch_preserves_browser_and_camera_in_single_and_combined_views(self):
        for scene in (0,2):
            self.r.scene_view=scene;self.r.publish_view()
            cameras=[dict(c.geometry.__dict__) for c in self.c];before=self.r.current.browser.snapshot();values=[dict(c.values) for c in self.c]
            self.switch('FIL');self.assertEqual((self.r.selected,self.r.current.view),(1,3))
            after=self.r.current.browser.snapshot()
            for k in ('path','cursor','offset','entries','selected','favourites'):self.assertEqual(after[k],before[k],k)
            self.assertEqual(self.c[0].browser.snapshot()['selected'],())
            self.assertEqual([dict(c.geometry.__dict__) for c in self.c],cameras);self.assertEqual([c.values for c in self.c],values)
            self.assertEqual(self.r.scene_view,2 if scene==2 else 1)
            self.switch('WIN');self.assertEqual((self.r.selected,self.r.current.view),(0,3))
    def test_same_deck_and_duplicate_held_presses_are_noops(self):
        before=self.c[0].browser.snapshot();self.switch('WIN');self.assertEqual(self.c[0].browser.snapshot(),before)
        self.edge('SHIFT',True);self.edge('FIL',True)
        self.c[1].browser.navigate(1);before=self.c[1].browser.snapshot();self.edge('FIL',True)
        self.edge('SHIFT',False);self.edge('FIL',False)
        self.assertEqual(self.c[1].browser.snapshot(),before);self.assertEqual(self.c[1].view,3)
    def test_pending_load_confirmation_cancels_on_actual_deck_switch(self):
        self.c[0].browser_action('LOAD');self.assertIsNotNone(self.c[0].load_question)
        self.edge('OP_PUSH',True);self.switch('FIL');self.edge('OP_PUSH',False)
        self.assertIsNone(self.c[0].load_question);self.assertIsNone(self.c[1].load_question)
        self.assertFalse(any('file_load' in events or 'file_mode' in events for events in self.actions))
    def test_pending_operator_and_preset_releases_cannot_act_in_either_deck(self):
        for button in ('OP_PUSH','PRESET'):
            self.edge(button,True);self.switch('FIL');self.edge(button,False)
            self.assertFalse(any('file_load' in events or 'file_mode' in events for events in self.actions))
            self.switch('WIN')
    def test_recipient_old_preset_press_cannot_load_the_transferred_selection(self):
        self.c[1].pressed['PRESET']=False;self.r.button_owners['PRESET']=1
        self.switch('FIL');self.edge('PRESET',False)
        self.assertFalse(any('file_load' in events for events in self.actions));self.assertIsNone(self.c[1].load_question)
    def test_cancelled_settings_hold_cannot_redirect_browser_operator_turns(self):
        self.edge('SETTINGS',True);self.switch('FIL');before=self.c[1].browser.snapshot()['cursor']
        self.r.message(dict(type='panel',event=['turn','OP',-1],timestamp=12))
        self.assertEqual(self.c[1].browser.snapshot()['cursor'],before+1)
        self.assertTrue(all(c.quick_setting_popup is None and c.settings_popup_after==0 for c in self.c))
        self.edge('SETTINGS',False);self.assertEqual(self.c[1].view,3)
    def test_pending_touch_cannot_commit_after_switch(self):
        # LOAD is the fourth footer action, used here through the real browser layout.
        from file_browser import visible_actions
        rect=next(row[:4] for row in visible_actions(False) if row[4]=='LOAD');x,y,w,h=rect
        self.r.message(dict(type='touch_contact',event=['down',40,x+w/2,y+h/2],timestamp=10))
        self.switch('FIL')
        self.r.message(dict(type='touch_contact',event=['up',40,x+w/2,y+h/2],timestamp=11))
        self.assertFalse(any('file_load' in events for events in self.actions));self.assertIsNone(self.c[1].load_question)
    def test_next_load_targets_only_new_deck_and_keeps_ordered_selection(self):
        self.switch('FIL');self.c[1].ask_load=False;loads=[]
        def action(name):
            self.actions[1].append(name)
            if name=='file_load':loads.append(self.c[1].load_paths)
        self.c[1].action=action
        self.edge('PRESET',True);self.edge('PRESET',False)
        self.assertIn('file_load',self.actions[1]);self.assertNotIn('file_load',self.actions[0])
        self.assertEqual(loads,[(self.paths[8],self.paths[2])])
    def test_bookmark_view_and_highlighted_action_follow_the_target(self):
        a,b=self.c;a.browser.bookmark();b.browser.bookmarks=a.browser.bookmarks;a.browser.show_favourites()
        a.browser.navigate(1);before=a.browser.snapshot();self.switch('FIL');after=b.browser.snapshot()
        for k in ('favourites','path','cursor','offset','bookmark','action'):self.assertEqual(after[k],before[k],k)
        self.assertEqual(b.view,3);self.assertFalse(after['pressed'])
    def test_plain_view_buttons_still_leave_the_browser(self):
        self.edge('FIL',True);self.edge('FIL',False)
        self.assertEqual((self.r.selected,self.r.current.view),(1,0))

if __name__=='__main__':unittest.main()
