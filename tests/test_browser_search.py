# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from performance_batch import GLYPHS
from file_browser import FileBrowser, KEYBOARDS, browser_hint, draw_browser
from menu_cache import browser_key
from test_controls import Audio


class SearchTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        self.internal=self.root/'internal'
        self.usb=self.root/'usb'
        self.usb.mkdir()
        self.internal.mkdir()
        self.browser=FileBrowser(self.usb,root=self.root)
        self.addCleanup(self.browser.close)
        self.c=Controls(Audio(),lambda _:None)
        self.c.browser=self.browser
        self.c.open_browser()
        self.wait()

    def wait(self):
        end=time.monotonic()+3
        while self.browser.snapshot()['loading'] and time.monotonic()<end:time.sleep(.005)
        s=self.browser.snapshot()
        self.assertFalse(s['loading'])
        return s

    def tap(self,key,phase=None,ident=1):
        x,y,w,h,_=next(a for a in self.browser.snapshot()['actions'] if a[-1]==key)
        for event in ([phase] if phase else ['down','up']):
            self.c.browser_touch(event,ident,x+w//2,y+h//2)

    def test_mixed_media_virtual_folder_and_draft(self):
        self.browser.open(self.root)
        self.wait()
        a=self.internal/'a'/'sub'/'Kick.wav'
        b=self.internal/'b'/'Kick.wav'
        usb=self.usb/'kick.mp3'
        for path in (a,b,usb,self.internal/'.hidden'/'kick.wav',self.internal/'kick.txt',
                     self.internal/'.kick.wav',self.internal/'other.wav'):
            path.parent.mkdir(parents=True,exist_ok=True)
            path.touch()
        (self.internal/'loop').symlink_to(self.internal)
        (self.internal/'link').symlink_to(self.usb)
        (self.internal/'kick.wav').symlink_to(usb)
        self.browser.toggle(self.internal/'other.wav')
        for key in ('SEARCH','I','C','K','ENTER'):self.tap(key)
        s=self.wait()
        self.assertEqual(self.browser.saved_path(),self.root)
        self.assertEqual({e.path for e in s['entries'][1:]},{a,b,usb})
        self.assertNotIn('BOOKMARK',[v[-1] for v in s['actions']])
        self.tap('SELECT ALL')
        selected=(self.internal/'other.wav',)+tuple(e.path for e in s['entries'][1:])
        self.assertEqual(self.browser.snapshot()['selected'],selected)
        self.tap('SEARCH')
        self.assertEqual(self.browser.snapshot()['draft'],'ICK')
        self.tap('CLEAR')
        self.tap('CANCEL')
        self.assertEqual(self.browser.snapshot()['entries'],s['entries'])
        self.tap('PARENT')
        self.assertEqual(self.wait()['selected'],selected)
        self.assertEqual(self.browser.saved_path(),self.root)
        self.tap('LOAD')
        self.assertEqual(self.c.load_question,selected)

    def test_search_only_visits_open_folder_and_descendants(self):
        from file_browser import scan_folder
        sub=self.internal/'set'
        sub.mkdir()
        (sub/'link').symlink_to(self.usb)
        for folder in (self.internal,sub,self.usb):
            (folder/'loop.wav').touch()
        for start,expected in ((self.internal,{self.internal,sub}),(sub,{sub}),(self.usb,{self.usb})):
            with self.subTest(start=start):
                self.browser.open(start)
                self.wait()
                with patch('file_browser.scan_folder',wraps=scan_folder) as scans:
                    for key in ('SEARCH','L','ENTER'):self.tap(key)
                    state=self.wait()
                    self.assertEqual({call.args[0] for call in scans.call_args_list},expected)
                self.assertEqual({e.path.parent for e in state['entries'][1:]},expected)
                self.tap('SEARCH')
                self.tap('ENTER')
                self.assertEqual({e.path.parent for e in self.wait()['entries'][1:]},expected)
                self.tap('PARENT')
                self.assertEqual(self.wait()['path'],start)

    def test_missing_and_redirected_root(self):
        with tempfile.TemporaryDirectory() as outside:
            (Path(outside)/'track.wav').touch()
            (self.usb/'escape').symlink_to(outside)
            (self.internal/'track.wav').symlink_to(Path(outside)/'track.wav')
            for key in ('SEARCH','A','SEARCH'):self.tap(key)
            self.assertEqual(len(self.wait()['entries']),1)
            self.usb.rename(self.root/'offline')
            for key in ('SEARCH','SEARCH'):self.tap(key)
            self.assertIn('UNAVAILABLE',self.wait()['error'])
            self.usb.symlink_to(outside)
            for key in ('SEARCH','SEARCH'):self.tap(key)
            self.assertIn('UNAVAILABLE',self.wait()['error'])

    def test_keyboard_cache_touch_cancellation_and_panel(self):
        self.tap('SEARCH')
        def cache():return browser_key(self.browser.snapshot(),{},False,'')
        before=cache()
        self.tap('A','down',2)
        self.tap('B','down',3)
        self.tap('A','cancel',2)
        self.tap('B','up',3)
        self.assertNotEqual(before,cache())
        for key in ('SPACE','SHIFT','!','1','BACK'):self.tap(key)
        self.assertEqual(self.browser.snapshot()['draft'],'B !')
        for button in ('REC','PRESET','OP_PUSH'):
            self.c.button(button,True)
            self.c.button(button,False)
        self.assertIsNone(self.c.load_question)
        self.assertIn('NO MATCHES',browser_hint(self.wait(),False))
        self.tap('SEARCH')
        self.c.shift=True
        self.c.button('OP_PUSH',True)
        self.c.shift=False
        self.c.button('OP_PUSH',False)
        self.assertIsNone(self.browser.snapshot()['draft'])
        self.assertEqual(self.browser.snapshot()['query'],'B !')

    def test_keyboard_geometry_and_glyphs(self):
        self.tap('SEARCH')
        theme={k:k for k in ('ink','text','dim','panel','active','accent','raised')}
        class Drawing:
            def rect(_,x,y,w,h,*args):
                self.assertTrue(0<=x<x+w<=1024 and 0<=y<y+h<=600)
            def text(_,x,y,label,color,scale):
                self.assertFalse(set(label)-GLYPHS.keys())
                _.rect(x,y,len(label)*scale*6,7*scale)
        for keys in KEYBOARDS:
            self.assertEqual(self.browser.snapshot()['actions'],keys)
            for i,(x,y,w,h,key) in enumerate(keys):
                for a,b,c,d,_ in keys[:i]:
                    self.assertTrue(x+w<=a or a+c<=x or y+h<=b or b+d<=y,key)
            draw_browser(Drawing(),self.browser,theme)
            self.tap('SHIFT')

    def test_stale_search_cannot_overwrite_files(self):
        started=threading.Event()
        release=threading.Event()
        def slow(*args):
            started.set()
            release.wait(2)
            return [],'STALE'
        with patch('file_browser.search_audio',slow):
            for key in ('SEARCH','A','ENTER'):self.tap(key)
            self.assertTrue(started.wait(1))
            self.addCleanup(release.set)
            self.tap('CANCEL SEARCH')
            self.assertFalse(self.browser.snapshot()['query'])
            self.assertEqual(self.browser.snapshot()['path'],self.usb)
            release.set()
            s=self.wait()
            self.assertFalse(s['query'] or s['error'])
            self.assertEqual(s['path'],self.usb)

    def test_operator_and_deck_transfer_keep_search_and_cancel_held_keys(self):
        from session_controls import SessionControls
        other=Controls(Audio(),lambda _:None)
        other.browser=FileBrowser(self.root,root=self.root)
        self.addCleanup(other.browser.close)
        router=SessionControls([self.c,other])
        (self.usb/'Bass.wav').touch()
        self.c.turn('OP',-100,10)
        self.assertEqual(self.browser.snapshot()['action'],'SEARCH')
        self.c.button('OP_PUSH',True)
        self.c.button('OP_PUSH',False)
        self.tap('B')
        self.tap('A','down')
        router.select_browser_deck(1)
        self.c=other
        self.browser=other.browser
        self.tap('A','up')
        self.assertEqual(self.browser.snapshot()['draft'],'B')
        self.tap('ENTER')
        self.assertEqual(self.wait()['entries'][1].name,'Bass.wav')
        router.select_browser_deck(0)
        state=router.current.browser.snapshot()
        self.assertEqual(state['query'],'B')
        self.assertEqual(state['entries'][1].name,'Bass.wav')

    def test_no_empty_search_or_touch_through(self):
        self.tap('SEARCH')
        self.tap('SPACE')
        self.tap('SEARCH')
        self.assertEqual(self.browser.snapshot()['draft'],' ')
        self.tap('K','down')
        self.c.reset_input()
        self.tap('K','up')
        self.assertEqual(self.browser.snapshot()['draft'],' ')
        self.tap('CANCEL')
        self.assertIsNone(self.browser.snapshot()['draft'])
        self.assertEqual(self.browser.snapshot()['path'],self.usb)

    def test_different_devices_can_share_inode_numbers(self):
        from contextlib import contextmanager
        from types import SimpleNamespace
        from file_browser import scan_folder
        @contextmanager
        def mounted(path, *, with_stat=False):
            with scan_folder(path) as iterator:
                device=2 if path==self.usb else 1
                info=SimpleNamespace(st_dev=device,st_ino=1 if path==self.root else 2)
                yield (iterator,info) if with_stat else iterator
        self.browser.open(self.root)
        self.wait()
        for drive in (self.internal,self.usb):(drive/'beat.wav').touch()
        with patch('file_browser.scan_folder',mounted):
            for key in ('SEARCH','B','ENTER'):self.tap(key)
            s=self.wait()
            self.assertEqual({e.path.parent for e in s['entries'][1:]},{self.internal,self.usb})

    def test_operator_cancel_and_completion_during_push(self):
        for finish_first in (True,False):
            started=threading.Event()
            release=threading.Event()
            def slow(root,query,cancelled):
                started.set()
                release.wait(2)
                return [],''
            with patch('file_browser.search_audio',slow):
                for key in ('SEARCH','CLEAR','X','ENTER'):self.tap(key)
                self.assertTrue(started.wait(1))
                self.c.turn('OP',-100,10)
                self.assertEqual(self.browser.snapshot()['action'],'CANCEL SEARCH')
                self.c.button('OP_PUSH',True)
                if finish_first:
                    release.set()
                    self.assertEqual(self.wait()['action'],'SEARCH')
                self.c.button('OP_PUSH',False)
                release.set()
                s=self.wait()
                self.assertIsNone(s['draft'])
                self.assertEqual(s['query'],'X' if finish_first else '')

    def test_software_browser_uses_copy_text_and_restores_geometry(self):
        self.tap('SEARCH')
        self.tap('SHIFT')
        theme={k:k for k in ('ink','text','dim','panel','active','accent','raised')}
        class Drawing:
            geometry_text=object()
            renderer_info={'name':'software'}
            def rect(_, *args):pass
            def text(_, x,y,label,*args):
                self.assertIsNone(_.geometry_text)
                labels.append(label)
        d=Drawing()
        geometry=d.geometry_text
        labels=[]
        draw_browser(d,self.browser,theme)
        self.assertIn('_',labels)
        self.assertIs(d.geometry_text,geometry)
