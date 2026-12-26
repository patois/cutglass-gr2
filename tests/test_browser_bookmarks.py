# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_browser import Bookmarks,FileBrowser,Entry,ACTIONS,HEADER_ACTIONS,ALL_ACTIONS,ROW_RECTS,draw_browser
from controls import Controls
from session_controls import SessionControls
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name).resolve()
        self.a=self.root/'a';self.b=self.root/'b';self.a.mkdir();self.b.mkdir()
        self.bookmarks=Bookmarks(root=self.root)
        self.browser=FileBrowser(self.a,root=self.root,bookmarks=self.bookmarks)
        self.c=Controls(Audio(),lambda _:None);self.c.browser=self.browser;self.c.view=3
        self.browser.open();self.loaded()
    def tearDown(self):self.browser.close();self.temp.cleanup()
    def loaded(self):
        end=time.monotonic()+2
        while self.browser.snapshot()['loading'] and time.monotonic()<end:time.sleep(.005)
        self.assertFalse(self.browser.snapshot()['loading'])
    def header(self,name,shift=False,release_shift=None):
        x,y,w,h,_=next(a for a in HEADER_ACTIONS if a[4]==name)
        self.c.shift=shift;self.c.browser_touch('down',8,x+w/2,y+h/2)
        if release_shift is not None:self.c.shift=release_shift
        self.c.browser_touch('up',8,x+w/2,y+h/2);self.c.shift=False
    def confirm_delete(self,c=None):
        c=c or self.c
        self.assertEqual(c.question_kind,'bookmark_delete');self.assertIsNotNone(c.load_question)
        self.assertFalse(c.load_yes);c.answer_load(True)
    def footer(self,name):
        x,y,w,h,_=next(a for a in self.browser.snapshot()['actions'] if a[4]==name)
        self.c.browser_touch('down',8,x+w/2,y+h/2);self.c.browser_touch('up',8,x+w/2,y+h/2)
    def row(self,index,shift=False,release_shift=None):
        x,y,w,h=ROW_RECTS[index];self.c.shift=shift;self.c.browser_touch('down',9,x+100,y+h/2)
        if release_shift is not None:self.c.shift=release_shift
        self.c.browser_touch('up',9,x+100,y+h/2);self.c.shift=False
    def test_bookmark_current_folder_is_deduplicated_and_shared_value_roundtrips(self):
        chosen=self.a/'beat.wav';self.browser.set_selection([chosen])
        self.header('BOOKMARK');self.assertTrue(self.c.preferences_dirty)
        self.header('BOOKMARK');self.assertEqual(self.bookmarks.value(),[str(self.a)])
        restored=Bookmarks(self.bookmarks.value(),root=self.root)
        self.assertEqual(restored.snapshot()[1],(self.a,))
        self.assertEqual(self.browser.snapshot()['selected'],(chosen,))
        self.c.browser_action('CLEAR SELECTION');self.assertEqual(self.bookmarks.value(),[str(self.a)])
    def test_quick_access_select_opens_saved_folder_without_changing_file_selection(self):
        self.bookmarks.add(self.b);chosen=self.a/'beat.wav';self.browser.set_selection([chosen])
        self.header('BOOKMARKS');self.assertTrue(self.browser.snapshot()['favourites'])
        self.assertEqual(self.browser.current().path,self.b)
        self.row(0);self.loaded()
        self.assertEqual(self.browser.path,self.b);self.assertFalse(self.browser.snapshot()['favourites'])
        self.assertEqual(self.browser.snapshot()['selected'],(chosen,))
    def test_shift_same_bookmark_button_removes_current_path_with_press_time_modifier(self):
        self.header('BOOKMARK');self.header('BOOKMARK',True,False);self.confirm_delete()
        self.assertEqual(self.bookmarks.value(),[]);self.assertEqual(self.browser.path,self.a)
    def test_shift_favourites_button_removes_highlighted_entry_and_stays_in_list(self):
        self.bookmarks.add(self.a);self.bookmarks.add(self.b);self.header('BOOKMARKS')
        self.browser.navigate(1);self.header('BOOKMARKS',True,False);self.confirm_delete()
        self.assertEqual(self.bookmarks.snapshot()[1],(self.a,));self.assertTrue(self.browser.snapshot()['favourites'])
        self.assertEqual(self.browser.path,self.a)
    def test_shift_row_removes_instead_of_opening_and_plain_press_ignores_later_shift(self):
        self.bookmarks.add(self.b);self.header('BOOKMARKS');self.row(0,True,False);self.confirm_delete()
        self.assertEqual(self.bookmarks.value(),[]);self.assertTrue(self.browser.snapshot()['favourites'])
        self.bookmarks.add(self.b);self.row(0,False,True);self.loaded()
        self.assertEqual(self.browser.path,self.b);self.assertEqual(self.bookmarks.snapshot()[1],(self.b,))
    def test_operator_can_access_header_select_and_shift_remove_without_touch(self):
        self.c.turn('OP',-(len(self.browser.snapshot()['entries'])+len(ACTIONS)+2),10)
        self.assertEqual(self.browser.snapshot()['action'],'BOOKMARK')
        self.c.button('OP_PUSH',True);self.c.button('OP_PUSH',False)
        self.c.turn('OP',1,11);self.assertEqual(self.browser.snapshot()['action'],'BOOKMARKS')
        self.c.button('OP_PUSH',True);self.c.button('OP_PUSH',False)
        self.assertTrue(self.browser.snapshot()['favourites'])
        self.c.shift=True;self.c.button('OP_PUSH',True);self.c.shift=False;self.c.button('OP_PUSH',False);self.confirm_delete()
        self.assertEqual(self.bookmarks.value(),[]);self.assertTrue(self.browser.snapshot()['favourites'])
    def test_shift_delete_button_cannot_delete_a_different_bookmark_selected_while_held(self):
        self.bookmarks.add(self.a);self.bookmarks.add(self.b);self.header('BOOKMARKS')
        x,y,w,h,_=HEADER_ACTIONS[1];self.c.shift=True
        self.c.browser_touch('down',8,x+w/2,y+h/2);self.browser.navigate(1)
        self.c.browser_touch('up',8,x+w/2,y+h/2)
        self.assertEqual(self.bookmarks.snapshot()[1],(self.a,self.b))
    def test_shift_operator_cannot_delete_a_different_bookmark_selected_while_held(self):
        self.bookmarks.add(self.a);self.bookmarks.add(self.b);self.header('BOOKMARKS')
        self.c.shift=True;self.c.button('OP_PUSH',True);self.c.turn('OP',-1,12)
        self.c.button('OP_PUSH',False)
        self.assertEqual(self.bookmarks.snapshot()[1],(self.a,self.b))
    def test_operator_release_requires_same_bookmark_even_back_on_same_action(self):
        self.bookmarks.add(self.a);self.bookmarks.add(self.b);self.header('BOOKMARKS')
        for action,shift,index in (('OPEN',False,2),('DELETE BOOKMARK',False,3),
                                   ('OPEN',True,2),('BOOKMARKS',True,5)):
            with self.subTest(action=action,shift=shift):
                self.browser.navigate(-10);self.browser.navigate(index)
                self.assertEqual(self.browser.snapshot()['bookmark'],self.a)
                self.c.shift=shift;self.c.button('OP_PUSH',True)
                self.c.turn('OP',index-1,12)
                self.c.turn('OP',1-index,13)
                state=self.browser.snapshot()
                self.assertEqual((state['action'],state['bookmark']),(action,self.b))
                self.c.shift=False;self.c.button('OP_PUSH',False)
                self.assertTrue(self.browser.snapshot()['favourites'])
                self.assertIsNone(self.c.load_question)
                self.assertEqual(self.bookmarks.snapshot()[1],(self.a,self.b))

    def test_missing_drive_bookmark_is_retained_and_can_be_removed(self):
        self.bookmarks.add(self.b);self.b.rmdir();self.header('BOOKMARKS');self.row(0)
        self.assertEqual(self.browser.path,self.a);self.assertTrue(self.browser.snapshot()['favourites'])
        self.assertIn('UNAVAILABLE',self.browser.snapshot()['error'])
        self.assertEqual(self.bookmarks.snapshot()[1],(self.b,))
        self.row(0,True);self.confirm_delete();self.assertEqual(self.bookmarks.value(),[])
    def test_restore_filters_invalid_paths_and_open_rechecks_changed_symlink(self):
        outside=self.root.parent
        store=Bookmarks([str(self.a),str(self.a),str(outside),'relative',None,4,str(self.root/'missing')],root=self.root)
        self.assertEqual(store.snapshot()[1],(self.a,self.root/'missing'))
        self.bookmarks.add(self.b);self.b.rmdir();self.b.symlink_to(outside,target_is_directory=True)
        self.header('BOOKMARKS');self.row(0)
        self.assertTrue(self.browser.snapshot()['favourites']);self.assertEqual(self.browser.path,self.a)
        self.header('BOOKMARKS',True);self.confirm_delete();self.assertEqual(self.bookmarks.value(),[])
    def test_parent_or_quick_access_returns_to_folder_and_retains_selection(self):
        self.bookmarks.add(self.b);self.header('BOOKMARKS');self.header('FILES');self.loaded()
        self.assertEqual(self.browser.path,self.a);self.assertFalse(self.browser.snapshot()['favourites'])
        self.header('BOOKMARKS');self.browser.action('PARENT');self.loaded()
        self.assertEqual(self.browser.path,self.a);self.assertFalse(self.browser.snapshot()['favourites'])
    def test_aliases_keep_one_selection_and_skip_non_audio_resolution(self):
        target=self.a/'01.wav';target.touch()
        (self.a/'mix.wav').symlink_to(target)
        (self.a/'alt.wav').symlink_to(target)
        (self.a/'02.FLAC').touch()
        (self.a/'art.png').touch()
        (self.a/'Folder').mkdir()
        with patch.object(self.browser,'safe_path',wraps=self.browser.safe_path) as resolve:
            self.browser.open();self.loaded()
        resolved=[Path(call.args[0]).name for call in resolve.call_args_list]
        self.assertNotIn('art.png',resolved)
        self.assertNotIn('02.FLAC',resolved)
        self.assertIn('mix.wav',resolved)
        self.assertEqual([e.name for e in self.browser.snapshot()['entries']],['..','Folder','01.wav','02.FLAC'])
        self.browser.action('SELECT ALL')
        self.assertEqual(self.browser.snapshot()['selected'],(target,self.a/'02.FLAC'))

    def test_new_path_cancels_scan_before_next_target_resolution(self):
        entered=threading.Event();resume=threading.Event();seen=[]
        resolve=self.browser.safe_path
        def delayed(path):
            if Path(path).suffix=='.wav':
                seen.append(path);entered.set();resume.wait(2)
            return resolve(path)
        target=self.root/'track.wav';target.touch()
        for i in range(40):(self.a/f'{i}.wav').symlink_to(target)
        try:
            with patch.object(self.browser,'safe_path',delayed):
                self.browser.open();self.assertTrue(entered.wait(2))
                self.browser.open(self.b);resume.set();self.loaded()
        finally:resume.set()
        self.assertEqual(len(seen),1)
        self.assertEqual(self.browser.snapshot()['path'],self.b)
        self.assertEqual([e.name for e in self.browser.snapshot()['entries']],['..'])

    def test_large_sort_preserves_directory_priority_and_stable_casefold_ties(self):
        from file_browser import _sort_entries
        rows=[Entry(self.a/f'{i%193}.wav',i%5==0) for i in range(1025)]
        rows[0]=Entry(self.a/'Straße.wav',False)
        rows[-1]=Entry(self.a/'STRASSE.wav',False)
        for count in (0,1,256,257,512,1025):
            expected=sorted(rows[:count],key=lambda e:(not e.directory,e.name.casefold()))
            pauses=[]
            actual=_sort_entries(rows[:count],lambda:pauses.append(True))
            self.assertEqual(actual,expected)
            self.assertEqual(bool(pauses),count>256)

    def test_large_sort_can_cancel_in_run_preparation_and_merge(self):
        from file_browser import _sort_entries
        rows=[Entry(self.a/f'{i}.wav',False) for i in range(1024)]
        for cancel_at in (1,4,5,7):
            pauses=[]
            def pause():
                pauses.append(True)
                return len(pauses)==cancel_at
            self.assertIsNone(_sort_entries(rows,pause))
            self.assertEqual(len(pauses),cancel_at)

    def test_changing_folder_during_merge_never_publishes_partial_results(self):
        from heapq import merge
        entered=threading.Event();resume=threading.Event()
        def held(*batches):
            for i,item in enumerate(merge(*batches)):
                if i==200:entered.set();resume.wait(2)
                yield item
        for i in range(513):(self.a/f'{i}.wav').touch()
        (self.b/'next.wav').touch()
        try:
            with patch('file_browser.heapq.merge',held):
                self.browser.open();self.assertTrue(entered.wait(2))
                self.assertEqual([e.name for e in self.browser.snapshot()['entries']],['..'])
                self.browser.open(self.b);resume.set();self.loaded()
        finally:resume.set()
        self.assertEqual([e.name for e in self.browser.snapshot()['entries']],['..','next.wav'])

    def test_reopening_files_leaves_path_checks_to_the_worker(self):
        child=self.a/'disc';child.mkdir()
        self.browser.open(child);self.loaded()
        caller=threading.get_ident()
        checks=[]
        resolve=self.browser.safe_path
        def checked(path):
            checks.append((threading.get_ident(),path))
            return resolve(path)
        with patch.object(self.browser,'safe_path',checked):
            self.browser.open()
            self.assertEqual(self.browser.current().path,self.a)
            self.loaded()
        self.assertEqual([path for _,path in checks],[child,self.a])
        self.assertTrue(all(thread!=caller for thread,_ in checks))

    def test_changed_ancestor_link_cannot_redirect_reopen(self):
        child=self.a/'disc';child.mkdir()
        self.browser.open(child);self.loaded()
        self.a.rename(self.root/'old')
        with tempfile.TemporaryDirectory() as external:
            other=Path(external)/'disc';other.mkdir();(other/'external.wav').touch()
            self.a.symlink_to(external,target_is_directory=True)
            self.browser.open();self.loaded()
            state=self.browser.snapshot()
            self.assertTrue(state['error'])
            self.assertEqual([e.name for e in state['entries']],['..'])
            self.assertEqual(state['current'].path,self.root)
            self.browser.action('PARENT');self.loaded()
            self.assertEqual(self.browser.path,self.root)

    def test_enter_and_parent_do_not_resolve_on_input_even_during_scan(self):
        child=self.a/'disc';child.mkdir()
        (child/'slow.wav').touch()
        (self.a/'next.wav').touch()
        self.browser.open();self.loaded()
        entered=threading.Event();resume=threading.Event()
        caller=threading.get_ident();checks=[]
        resolve=self.browser.safe_path
        def delayed(path):
            checks.append((threading.get_ident(),path))
            if path==child and threading.get_ident()!=caller:
                entered.set();resume.wait(2)
            return resolve(path)
        try:
            with patch.object(self.browser,'safe_path',delayed):
                self.row(1)
                self.assertTrue(entered.wait(2))
                self.assertTrue(self.browser.snapshot()['loading'])
                self.footer('PARENT')
                self.assertEqual(self.browser.saved_path(),self.a)
                resume.set();self.loaded()
                # The abandoned child must skip its parent lookup. Only
                # the new scan should resolve the parent folder itself.
                self.assertEqual([p for _,p in checks],[child,self.a,self.root])
                self.assertEqual([e.name for e in self.browser.snapshot()['entries']],['..','disc','next.wav'])
                self.browser.navigate(1)
                self.c.button('OP_PUSH',True);self.c.button('OP_PUSH',False);self.loaded()
                self.assertEqual(self.browser.path,child)
                self.row(0);self.loaded()
                self.assertEqual(self.browser.path,self.a)
        finally:resume.set()
        self.assertTrue(checks)
        self.assertTrue(all(thread!=caller for thread,_ in checks),checks)

    def test_replaced_directory_cannot_redirect_a_displayed_row(self):
        child=self.a/'disc';child.mkdir()
        (self.b/'other.wav').touch()
        self.browser.open();self.loaded()
        child.rmdir();child.symlink_to(self.b,target_is_directory=True)
        self.row(1);self.loaded()
        state=self.browser.snapshot()
        self.assertIn('FOLDER CHANGED',state['error'])
        self.assertEqual(state['entries'],(Entry(self.a,True,True),))
        self.footer('PARENT');self.loaded()
        self.assertEqual(self.browser.path,self.a)
        self.assertFalse(self.browser.snapshot()['error'])

    def test_missing_folder_keeps_draft_and_parent_recovery(self):
        child=self.a/'disc';child.mkdir()
        draft=self.a/'keep.wav';draft.touch()
        self.browser.set_selection((draft,))
        self.browser.open();self.loaded()
        child.rmdir()
        self.row(1);self.loaded()
        state=self.browser.snapshot()
        self.assertEqual(state['error'],'FOLDER UNAVAILABLE / CHECK DRIVE OR CHOOSE PARENT')
        self.assertEqual(state['selected'],(draft,))
        self.row(0);self.loaded()
        self.assertEqual(self.browser.saved_path(),self.a)
        self.assertFalse(self.browser.snapshot()['error'])
        self.assertEqual(self.browser.snapshot()['selected'],(draft,))

    def test_folder_read_errors_have_actionable_hints(self):
        import errno
        from file_browser import browser_hint
        for code,hint in ((errno.EIO,'FOLDER UNAVAILABLE / CHECK DRIVE OR CHOOSE PARENT'),
                          (errno.EACCES,'ACCESS DENIED / CHOOSE PARENT')):
            with patch('file_browser.os.scandir',side_effect=OSError(code,'failed')):
                self.browser.open();self.loaded()
            state=self.browser.snapshot()
            self.assertEqual(browser_hint(state,False),hint)
            self.assertEqual(state['entries'],(Entry(self.root,True,True),))

    def test_panel_feedback_and_selection_share_one_cursor_read(self):
        path=self.a/'one.wav';path.touch()
        self.browser.open();self.loaded();self.browser.move(1)
        with patch.object(self.browser,'current',side_effect=AssertionError('second cursor read')):
            for button in ('OP_PUSH','REC'):
                self.c.button(button,True)
                self.assertIn(path,self.browser.snapshot()['pressed'])
                self.c.button(button,False)
                self.assertEqual(self.browser.snapshot()['selected'],(path,) if button=='OP_PUSH' else ())

    def test_saved_path_does_not_refresh_the_list(self):
        self.browser.show_favourites()
        with patch.object(self.bookmarks,'snapshot',side_effect=AssertionError('redraw')):
            self.assertEqual(self.browser.saved_path(),self.a)

    def test_long_rows_distinguish_mix_suffix_and_fit_after_uppercase(self):
        from file_browser import entry_label
        common='ß'*40+' LONG TITLE '
        for suffix in ('RADIO MIX.wav','INSTRUMENTAL.wav'):
            e=Entry(self.a/(common+suffix),False)
            text=entry_label(e,False)
            self.assertEqual(len(text),71)
            self.assertTrue(text.startswith('SS') and text.endswith(suffix.upper()))
            self.assertIn('...',text)
            self.assertEqual(entry_label(e,True),str(e.path).upper()[-71:])
        self.assertEqual(entry_label(Entry(self.a/'short.wav',False),False),'SHORT.WAV')

    def test_footer_focus_survives_scan_publication(self):
        entered=threading.Event();resume=threading.Event();scan=__import__('os').scandir
        def held(path):entered.set();resume.wait(2);return scan(path)
        for i in range(12):(self.a/f'{i}.wav').touch()
        try:
            with patch('os.scandir',held):
                self.browser.open();self.assertTrue(entered.wait(2))
                self.browser.navigate(5)
                self.assertEqual(self.browser.snapshot()['action'],'CLOSE')
                resume.set();self.loaded()
        finally:resume.set()
        self.assertEqual(self.browser.snapshot()['action'],'CLOSE')
        self.assertIsNone(self.browser.current())

    def test_scan_in_flight_cannot_overwrite_favourites(self):
        entered=threading.Event();resume=threading.Event();scan=__import__('os').scandir
        def held(path):entered.set();resume.wait(2);return scan(path)
        self.bookmarks.add(self.b)
        try:
            with patch('file_browser.os.scandir',held):
                self.browser.open();self.assertTrue(entered.wait(2))
                self.header('BOOKMARKS');resume.set()
                self.browser.close()
            self.assertTrue(self.browser.snapshot()['favourites'])
            self.assertEqual(self.browser.snapshot()['entries'],(Entry(self.b,True),))
        finally:resume.set()
    def test_target_deck_switch_keeps_favourites_and_shared_edits_refresh_both_views(self):
        other=FileBrowser(self.b,root=self.root,bookmarks=self.bookmarks)
        try:
            peer=Controls(Audio(),lambda _:None);peer.browser=other
            router=SessionControls((self.c,peer));self.bookmarks.add(self.a);self.bookmarks.add(self.b)
            self.header('BOOKMARKS');self.browser.navigate(1)
            self.assertTrue(router.toggle_browser_deck());self.assertEqual(router.selected,1)
            self.assertTrue(other.snapshot()['favourites']);self.assertEqual(other.current().path,self.b)
            peer.browser_action('BOOKMARKS',append=True);self.confirm_delete(peer)
            self.assertEqual(self.bookmarks.snapshot()[1],(self.a,))
            self.assertEqual(other.snapshot()['entries'],(Entry(self.a,True),))
        finally:other.close()
    def test_header_mode_change_and_input_loss_cancel_other_held_actions(self):
        self.bookmarks.add(self.b);self.header('BOOKMARKS')
        x,y,w,h=ROW_RECTS[0];self.c.shift=True;self.c.browser_touch('down',9,x+100,y+h/2)
        self.header('FILES');self.c.browser_touch('up',9,x+100,y+h/2)
        self.assertEqual(self.bookmarks.snapshot()[1],(self.b,))
        self.header('BOOKMARKS');self.c.shift=True;self.c.browser_touch('down',9,x+100,y+h/2)
        self.c.reset_input();self.c.browser_touch('up',9,x+100,y+h/2)
        self.assertEqual(self.bookmarks.snapshot()[1],(self.b,))
    def test_drag_scrolls_from_first_row_and_release_never_selects(self):
        for i in range(13):(self.a/f'{i:02}.wav').touch()
        self.browser.open();self.loaded()
        touch=self.c.browser_touch
        x,y,w,h=ROW_RECTS[4];x+=30;y+=24
        touch('down',1,x,y)
        for travel,offset in ((-62,1),(-124,2),(-1550,8),(-1488,7),(0,0)):
            touch('move',1,x,y+travel)
            state=self.browser.snapshot()
            self.assertEqual(state['offset'],offset)
            self.assertTrue(offset<=state['cursor']<offset+6)
            self.assertFalse(state['pressed'])
        touch('up',1,x,y)
        self.assertFalse(self.browser.snapshot()['selected'])
        self.browser.navigate(4)
        self.assertEqual(self.browser.snapshot()['offset'],0)

    def test_scrolling_under_a_held_row_cancels_only_that_tap(self):
        for i in range(10):(self.a/f'{i:02}.wav').touch()
        self.browser.open();self.loaded()
        touch=self.c.browser_touch
        touch('down',1,200,190)
        touch('down',2,200,390)
        touch('move',2,200,328)
        touch('up',1,200,190)
        self.assertIn(2,self.c.contacts)
        self.assertFalse(self.browser.snapshot()['selected'])
        touch('move',2,200,266)
        touch('cancel',2,200,266)
        self.assertEqual(self.browser.snapshot()['offset'],2)
        touch('down',3,200,190)
        touch('up',3,200,190)
        self.assertEqual(self.browser.snapshot()['selected'],(self.a/'02.wav',))

    def test_bookmark_drag_and_encoder_scroll_cancel_shift_row_release(self):
        for i in range(10):
            path=self.root/str(i);path.mkdir();self.bookmarks.add(path)
        self.header('BOOKMARKS')
        touch=self.c.browser_touch
        touch('down',1,200,390);touch('move',1,200,328);touch('up',1,200,328)
        self.assertEqual(self.browser.snapshot()['offset'],1)
        self.c.shift=True
        touch('down',2,200,125)
        self.browser.navigate(6)
        touch('up',2,200,125)
        self.assertIsNone(self.c.load_question)
        self.assertTrue(self.browser.snapshot()['favourites'])
        self.assertEqual(len(self.browser.snapshot()['entries']),10)

    def test_scroll_and_delete_do_not_open_stale_captured_entry(self):
        for n in range(9):
            p=self.root/str(n);p.mkdir();self.bookmarks.add(p)
        self.header('BOOKMARKS');self.browser.navigate(7)
        self.assertEqual(self.browser.snapshot()['offset'],2)
        captured=self.browser.current();self.browser.activate(captured,remove=True)
        self.browser.activate(captured);self.assertTrue(self.browser.snapshot()['favourites'])
    def test_hint_follows_operator_selection_and_shift_without_edits(self):
        from file_browser import browser_hint
        path=self.a/'01.wav';path.touch()
        self.browser.open();self.loaded();self.browser.navigate(1)
        state=self.browser.snapshot()
        self.assertIn('SELECT AS 001',browser_hint(state,False))
        self.assertIn('GO UP',browser_hint(state,True))
        self.browser.toggle(path);state=self.browser.snapshot()
        self.assertIn('DESELECT 001',browser_hint(state,False))
        load=dict(state,action='LOAD')
        self.assertIn('REPLACE',browser_hint(load,False))
        self.assertIn('APPEND',browser_hint(load,True))
        self.assertIn('AT LEAST ONE',browser_hint(dict(load,selected=()),True))
        self.assertIn('TOP FOLDER',browser_hint(dict(state,path=self.root),True))
        self.assertIn('PLAYLIST STAYS',browser_hint(dict(state,action='CLEAR SELECTION'),False))
        self.assertIn('GO UP',browser_hint(dict(state,action='CLEAR SELECTION'),True))
        self.assertEqual(browser_hint(dict(state,error='NOT READY'),False),'NOT READY')
        self.assertEqual(browser_hint(dict(state,loading=True),False),'READING FOLDER...')
        self.bookmarks.add(self.b);self.browser.show_favourites();state=self.browser.snapshot()
        self.assertIn('OPEN FOLDER',browser_hint(state,False))
        self.assertIn('REMOVAL',browser_hint(state,True))
        self.assertIn('OPEN FOLDER',browser_hint(dict(state,action='OPEN'),True))
        self.assertIn('REMOVAL',browser_hint(dict(state,action='DELETE BOOKMARK'),False))
        self.assertEqual(self.browser.snapshot()['selected'],(path,))
        self.assertEqual(self.bookmarks.snapshot()[1],(self.b,))

    def test_operator_stripe_and_long_policy_fit_for_both_lists(self):
        from file_browser import ROW_RECTS
        from file_timeline import TRACK_MODES
        class Drawing:
            def __init__(self):self.words=[];self.rects=[]
            def text(self,x,y,label,color,scale):self.words.append((x,y,x+len(label)*6*scale))
            def rect(self,*v):self.rects.append(v)
            def line(self,*args):pass
        theme={k:k for k in ('ink','text','dim','accent','panel','active','raised')}
        self.bookmarks.add(self.b)
        for favourites in (False,True):
            if favourites:self.browser.show_favourites()
            for shift in (False,True):
                for policy in TRACK_MODES:
                    d=Drawing();draw_browser(d,self.browser,theme,shift=shift,order_label=policy+' / ERROR')
                    x,y,_,h=ROW_RECTS[0]
                    self.assertIn((x,y,5,h,'accent'),d.rects)
                    self.assertTrue(all(x>=0 and end<=1000 for x,y,end in d.words))
                    hints=[(x,end) for x,y,end in d.words if y==82]
                    self.assertLess(hints[0][1],hints[1][0])

    def test_header_navigation_fit_and_held_feedback(self):
        class Drawing:
            def __init__(self):self.words=[];self.rects=[]
            def text(self,x,y,label,*args):self.words.append((x,y,label))
            def rect(self,*v):self.rects.append(v)
            def line(self,*args):pass
        t={k:k for k in ('ink','text','dim','accent','panel','active','raised','vinyl')}
        self.bookmarks.add(self.b);self.header('BOOKMARKS');self.browser.set_selection([self.a/'one.wav',self.a/'two.wav']);self.browser.press(1,'BOOKMARKS')
        d=Drawing();draw_browser(d,self.browser,t,shift=True)
        self.assertIn('1 BOOKMARK',[label for _,_,label in d.words])
        self.assertNotIn('2 SELECTED',[label for _,_,label in d.words])
        self.assertIn((*HEADER_ACTIONS[1][:4],'raised'),d.rects)
        for name in ('FILES','BOOKMARKS'):
            x,y,w,h,_=next(a for a in HEADER_ACTIONS if a[4]==name)
            words=[(px,py,label) for px,py,label in d.words if x<=px<x+w and y<=py<y+h]
            self.assertEqual(len(words),1);px,py,label=words[0]
            self.assertEqual(label,name);self.assertLessEqual(px+len(label)*12,x+w)
        self.assertFalse(any(label in ('ADD BOOKMARK','REMOVE BOOKMARK') for _,_,label in d.words))
        self.assertTrue(any(label==str(self.b).upper() for _,_,label in d.words))

    def test_grouped_navigation_is_selected_and_idempotent_and_add_is_file_only(self):
        self.assertFalse(self.browser.snapshot()['favourites'])
        self.assertIn('BOOKMARK',[a[4] for a in self.browser.snapshot()['actions']])
        self.header('FILES');self.assertFalse(self.browser.snapshot()['favourites'])
        self.bookmarks.add(self.a);self.bookmarks.add(self.b);self.header('BOOKMARKS')
        self.browser.navigate(1);self.header('BOOKMARKS')
        self.assertTrue(self.browser.snapshot()['favourites']);self.assertEqual(self.browser.current().path,self.b)
        self.assertNotIn('BOOKMARK',[a[4] for a in self.browser.snapshot()['actions']])
        self.c.browser_action('BOOKMARK',append=True);self.assertEqual(self.bookmarks.snapshot()[1],(self.a,self.b))
        self.header('FILES');self.loaded();self.assertEqual(self.browser.path,self.a)

    def test_files_navigation_active_underline_and_separate_add_button_fit(self):
        class Drawing:
            def __init__(self):self.words=[];self.rects=[]
            def text(self,x,y,label,*args):self.words.append((x,y,label))
            def rect(self,*v):self.rects.append(v)
            def line(self,*args):pass
        t={k:k for k in ('ink','text','dim','accent','panel','active','raised','vinyl')}
        d=Drawing();draw_browser(d,self.browser,t)
        x,y,w,h,_=HEADER_ACTIONS[0];self.assertIn((x,y,w,h,'active'),d.rects)
        self.assertIn((x,y+h-3,w,3,'accent'),d.rects)
        x,y,w,h,_=HEADER_ACTIONS[2]
        label=next(v for v in d.words if v[2]=='ADD BOOKMARK')
        self.assertGreaterEqual(label[0],x);self.assertLessEqual(label[0]+len(label[2])*12,x+w)
        self.assertFalse(any('BOOKMARKED'==label for _,_,label in d.words))

    def test_bookmarks_bottom_has_only_open_and_delete_and_file_actions_cannot_load(self):
        self.bookmarks.add(self.a);self.header('BOOKMARKS')
        self.assertEqual([a[4] for a in self.browser.snapshot()['actions'] if a[1]>=518],['OPEN','DELETE BOOKMARK'])
        self.c.browser_action('LOAD');self.assertIsNone(self.c.load_question)
        self.c.button('PRESET',True);self.c.button('PRESET',False);self.assertIsNone(self.c.load_question)

    def test_delete_owns_current_bookmark_when_footer_has_operator_focus_and_requires_confirmation(self):
        self.bookmarks.add(self.a);self.bookmarks.add(self.b);self.header('BOOKMARKS');self.c.ask_load=False
        self.browser.navigate(1);self.browser.navigate(2)
        self.assertEqual(self.browser.snapshot()['action'],'DELETE BOOKMARK')
        self.assertEqual(self.browser.snapshot()['bookmark'],self.b)
        self.c.button('OP_PUSH',True);self.c.button('OP_PUSH',False)
        self.assertEqual(self.bookmarks.snapshot()[1],(self.a,self.b));self.assertEqual(self.c.load_question,(self.b,))
        self.c.answer_load(False);self.assertEqual(self.bookmarks.snapshot()[1],(self.a,self.b))
        self.footer('DELETE BOOKMARK');self.browser.navigate(-3);self.confirm_delete()
        self.assertEqual(self.bookmarks.snapshot()[1],(self.a,));self.assertTrue(self.b.is_dir())
        self.assertTrue(self.browser.snapshot()['favourites'])

    def test_open_button_opens_last_highlighted_bookmark_when_footer_has_focus(self):
        self.bookmarks.add(self.a);self.bookmarks.add(self.b);self.header('BOOKMARKS')
        self.browser.navigate(1);self.browser.navigate(1)
        self.assertEqual(self.browser.snapshot()['action'],'OPEN');self.assertEqual(self.browser.snapshot()['bookmark'],self.b)
        self.c.button('OP_PUSH',True);self.c.button('OP_PUSH',False);self.loaded()
        self.assertEqual(self.browser.path,self.b);self.assertFalse(self.browser.snapshot()['favourites'])

    def test_empty_bookmark_actions_do_nothing_and_confirmation_cancels_on_input_loss(self):
        self.header('BOOKMARKS');self.footer('DELETE BOOKMARK');self.assertIsNone(self.c.load_question)
        self.footer('OPEN');self.assertTrue(self.browser.snapshot()['favourites'])
        self.bookmarks.add(self.b);self.footer('DELETE BOOKMARK');self.assertEqual(self.c.load_question,(self.b,))
        self.c.reset_input();self.c.button('OP_PUSH',False)
        self.assertIsNone(self.c.load_question);self.assertEqual(self.bookmarks.snapshot()[1],(self.b,))

    def test_delete_dialog_names_frozen_path_and_defaults_to_no(self):
        from settings_ui import draw_load_question
        class Drawing:
            def __init__(self):self.words=[]
            def text(self,x,y,label,*args):self.words.append(label)
            def rect(self,*v):pass
            def alpha_rect(self,*v):pass
        self.bookmarks.add(self.b);self.header('BOOKMARKS');self.footer('DELETE BOOKMARK')
        d=Drawing();draw_load_question(d,self.c,{k:k for k in ('ink','panel','text','dim','active','raised','accent')})
        self.assertIn('Delete bookmark?',d.words);self.assertIn(str(self.b)[-70:],d.words)
        self.assertIn('Only the shortcut is removed.',d.words);self.assertFalse(self.c.load_yes)
