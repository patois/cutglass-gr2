# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import SETTINGS_KEYS,settings_pages,settings_tabs
from session_controls import SessionControls
from file_browser import FileBrowser,Entry,ACTIONS
from test_controls import Audio
from deck_labels import deck_spans
from display import Display

class SettingsTests(unittest.TestCase):
    def test_about_stats_exclude_menu_and_boundary_intervals(self):
        from frame_profile import FrameProfile
        from session_app import deck_view_stats
        frames=FrameProfile()
        for interval in [.5,.8]+[.016]*28+[.020,.024]:frames.add(interval,0,0,{})
        self.assertIsNone(deck_view_stats(frames,30))
        fps,late,total=deck_view_stats(frames,31)
        self.assertAlmostEqual(fps,30/(.016*28+.044))
        self.assertEqual((late,total),(1,30))
        for _ in range(260):frames.add(.016,0,0,{})
        self.assertEqual(deck_view_stats(frames,291)[1:],(0,240))

    def test_about_stats_distinguish_inactive_unknown_and_running_output(self):
        from settings_ui import about_stats
        c=self.c
        self.assertIn('30 FRAMES',about_stats(c)[0])
        self.assertIn('WAITING',about_stats(c)[1])
        c.last_deck_stats=(59.943,2,240)
        c.main_stats=(False,288,0)
        self.assertIn('INACTIVE',about_stats(c)[1])
        c.main_stats=(True,0,1)
        self.assertIn('UNKNOWN',about_stats(c)[1])
        c.main_stats=(True,288,2)
        self.assertEqual(about_stats(c),('59.9 FPS / 2 OF 240 OVER 20 MS','6.0 MS / 2 XRUNS SINCE OPEN'))

    def test_about_is_read_only_for_touch_and_operator(self):
        from geometry import SETTINGS_PAGES
        from settings_ui import draw_settings,RELEASE
        from palette import deck_palette
        from unittest.mock import Mock
        c=self.c
        c.settings_category(3)
        page=SETTINGS_PAGES.index('ABOUT')
        x,y,w,h=dict(settings_tabs(3))[page]
        before=dict(c.values),dict(c.last_setting)
        for px,py in ((x+w/2,y+h/2),(490,342)):
            for phase in ('down','up'):c.touch((phase,1,px,py),10)
        self.push()
        self.assertEqual((c.settings_page,c.settings_level),(page,'CATEGORIES'))
        self.assertEqual(RELEASE,(Path(__file__).resolve().parents[1]/'VERSION').read_text().strip())
        d=Mock()
        draw_settings(d,c,deck_palette(c.theme,0))
        labels=[]
        for call in d.text.call_args_list:
            x,y,label,color,scale=call.args
            labels.append(label)
            self.assertLessEqual(x+len(label)*6*scale,1024)
            self.assertLessEqual(y+7*scale,600)
        for label in (RELEASE,'BUILD','sdkboi','Careware Source-Available 1.0','https://github.com/patois/cutglass-gr2'):
            self.assertIn(label,labels)
        c.turn('OP',-1,11)
        self.assertEqual(c.settings_page,3)
        c.turn('OP',1,12)
        self.assertEqual(c.settings_page,page)
        self.push(True)
        self.assertEqual(c.view,0)
        self.assertEqual((c.values,c.last_setting),before)

    def test_tools_owns_calibration_and_replaces_the_old_category_shortcut(self):
        from geometry import SETTINGS_PAGES,SETTINGS_TABS,settings_rows
        self.assertNotIn('calibration',SETTINGS_KEYS[SETTINGS_PAGES.index('DISPLAY')])
        page=SETTINGS_PAGES.index('TOOLS');self.c.settings_category(3,level='CATEGORIES');rect=dict(settings_tabs(3))[page]
        for phase in ('down','up'):self.c.touch((phase,1,rect[0]+40,rect[1]+20),10)
        self.assertEqual(self.c.settings_page,page);self.assertFalse(self.c.calibrating)
        self.push();self.assertTrue(self.c.calibrating)
        self.push(True);self.assertFalse(self.c.calibrating)
        self.assertEqual((self.c.settings_page,self.c.focus),(page,'calibration'))
        x,y,w,h=dict(settings_rows(page))['calibration']
        for phase in ('down','up'):self.c.touch((phase,2,x+w/2,y+h/2),11)
        self.assertTrue(self.c.calibrating)

    def setUp(self):
        self.actions=[];self.c=Controls(Audio(),self.actions.append);self.c.change_view(2)
    def push(self,shift=False):
        if shift:self.c.button('SHIFT',True)
        self.c.button('OP_PUSH',True)
        if shift:
            self.c.button('SHIFT',False)
            self.c.button('OP_PUSH',True) # A duplicate down cannot change the modifier.
        self.c.button('OP_PUSH',False)
    def test_hierarchy_browses_without_editing_and_parent_uses_press_time_shift(self):
        original=dict(self.c.values)
        for page in settings_pages(self.c.settings_page):
            self.assertEqual(self.c.settings_page,page)
            self.push();self.assertEqual(self.c.settings_level,'ITEMS')
            for i,key in enumerate(SETTINGS_KEYS[page]):
                self.assertEqual(self.c.focus,key);self.assertEqual(self.c.values,original)
                self.c.turn('OP',-1,10)
            self.push(True);self.assertEqual(self.c.settings_level,'CATEGORIES')
            self.c.turn('OP',-1,11)
        self.push(True);self.assertEqual(self.c.view,0);self.assertNotIn('file_mode',self.actions)
    def test_palette_preview_uses_both_actual_cached_deck_labels(self):
        from settings_ui import draw_settings
        from palette import deck_palette
        other=Controls(Audio(),lambda _:None);router=SessionControls((self.c,other))
        self.c.settings_category(3);self.c.set_theme('PAPER')
        class Drawing:
            record_labels={'PAPER/1':object(),'PAPER/2':object()}
            def __init__(self):self.previews=[]
            def text(self,*args):pass
            def rect(self,*args):pass
            def blit(self,*args):self.previews.append(args)
        d=Drawing();draw_settings(d,self.c,deck_palette(self.c.theme))
        self.assertEqual([call[0] for call in d.previews[:2]],list(d.record_labels.values()))
        self.assertIs(d.previews[-1][0],d.record_labels['PAPER/1']) # Current scratch-marker card.

    def test_physical_fader_does_not_steal_menu_navigation(self):
        focus=self.c.focus
        self.c.set('mix',.5,fader=True)
        self.assertEqual((self.c.settings_level,self.c.focus),('CATEGORIES',focus))
        self.push();focus=self.c.focus;self.c.set('mix',.7,fader=True)
        self.assertEqual((self.c.settings_level,self.c.focus),('ITEMS',focus))

    def test_enter_edit_and_done_or_parent_never_changes_transport(self):
        self.c.settings_category(3,level='CATEGORIES');self.push() # GLOBAL / DISPLAY
        self.c.turn('OP',-SETTINGS_KEYS[3].index('record_lines'),11);self.assertEqual(self.c.focus,'record_lines')
        self.push();self.assertEqual(self.c.settings_level,'EDIT')
        self.c.turn('OP',-2,12);self.assertEqual(self.c.values['record_lines'],3)
        self.push(True);self.assertEqual(self.c.settings_level,'ITEMS')
        self.push();self.push();self.assertEqual(self.c.settings_level,'ITEMS')
        self.assertNotIn('file_mode',self.actions)
        self.assertFalse(any(k in (0,1,14,15) for k,v in self.c.audio.calls))
    def test_settings_deck_switch_keeps_category_cursor_and_edit_context(self):
        controllers=[self.c,Controls(Audio(),lambda _:None)];router=SessionControls(controllers)
        for view in (0,2):
            router.scene_view=view;router.publish_view();self.c.change_view(2)
            self.c.settings_category(3);self.c.settings_index=SETTINGS_KEYS[3].index('record_lines');self.c.focus='record_lines';self.c.settings_level='EDIT'
            controllers[1].settings_category(0)
            for name,index in (('FIL',1),('WIN',0)):
                for event in (('SHIFT',True),(name,True),('SHIFT',False),(name,False)):
                    router.message(dict(type='panel',event=['button',*event]))
                target=router.current
                self.assertEqual((router.selected,target.view,target.settings_page,target.settings_index,target.settings_level,target.focus),(index,2,3,SETTINGS_KEYS[3].index('record_lines'),'EDIT','record_lines'))
                self.assertTrue(router.led_state()['SETTINGS'])
                self.assertEqual(router.scene_view,view if view==2 else index)

class BrowserTests(unittest.TestCase):
    def test_operator_reaches_every_browser_action_and_back_preserves_settings_parent(self):
        with TemporaryDirectory() as td:
            root=Path(td);a=root/'one.wav';b=root/'two.wav';a.touch();b.touch()
            browser=FileBrowser(root,root=root);browser.close() # Deterministic directory fixture, no scan thread.
            browser.entries=(Entry(a,False),Entry(b,False))
            actions=[];c=Controls(Audio(),actions.append);c.browser=browser;c.view=3;c.browser_return=2;c.settings_level='ITEMS'
            def push():c.button('OP_PUSH',True);c.button('OP_PUSH',False)
            c.turn('OP',-2,10);self.assertEqual(browser.snapshot()['action'],'PARENT')
            c.turn('OP',-1,11);self.assertEqual(browser.snapshot()['action'],'SELECT ALL')
            self.assertFalse(browser.snapshot()['selected']);push();self.assertEqual(len(browser.snapshot()['selected']),2)
            c.turn('OP',-1,12);push();self.assertFalse(browser.snapshot()['selected']) # CLEAR
            c.turn('OP',-1,13);self.assertEqual(browser.snapshot()['action'],'LOAD')
            self.assertNotIn('file_load',actions) # Selecting is harmless; loading needs confirmation.
            c.turn('OP',-1,14);push();self.assertEqual(c.view,2);self.assertEqual(c.settings_level,'ITEMS')
    def test_parent_chord_changes_directory_without_toggling_source(self):
        with TemporaryDirectory() as td:
            browser=FileBrowser(Path(td)/'child',root=td);browser.close()
            actions=[];c=Controls(Audio(),actions.append);c.browser=browser;c.view=3
            c.button('SHIFT',True);c.button('OP_PUSH',True);c.button('SHIFT',False);c.button('OP_PUSH',False)
            self.assertEqual(browser.snapshot()['path'],Path(td).resolve());self.assertNotIn('file_mode',actions)
            browser.path=browser.root;c.browser_return=2
            c.button('SHIFT',True);c.button('OP_PUSH',True);c.button('SHIFT',False);c.button('OP_PUSH',False)
            self.assertEqual(c.view,3);self.assertEqual(browser.snapshot()['path'],browser.root)

class ColorTests(unittest.TestCase):
    def test_every_theme_highlights_the_selected_deck(self):
        from palette import THEMES,PALETTES,deck_palette
        for theme in THEMES:
            for index in (0,1):
                palette=deck_palette(theme,index)
                self.assertEqual(palette['accent'],palette['live'] if index==0 else palette['vinyl'])
                self.assertEqual((palette['live'],palette['vinyl']),(PALETTES[theme]['live'],PALETTES[theme]['vinyl']))
                self.assertNotEqual(palette['active'],palette['ink'])

    def test_all_theme_text_and_focus_contrast(self):
        from palette import PALETTES,deck_palette
        def luminance(rgb):
            c=[v/255 for v in rgb];c=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c]
            return sum(v*w for v,w in zip(c,(.2126,.7152,.0722)))
        def contrast(a,b):
            low,high=sorted((luminance(a),luminance(b)));return (high+.05)/(low+.05)
        for name in PALETTES:
            palette=PALETTES[name]
            for ink in ('text','dim'):
                for background in ('ink','panel','raised'):
                    self.assertGreaterEqual(contrast(palette[ink],palette[background]),4.5,(name,ink,background))
            for index in (0,1):
                theme=deck_palette(name,index)
                self.assertGreaterEqual(contrast(theme['accent'],theme['ink']),4.5,name)
                self.assertGreaterEqual(contrast(theme['accent'],theme['active']),4.5,name)

    def test_deck_labels_use_both_colors_without_changing_text_or_advance(self):
        first=(1,2,3);second=(4,5,6);neutral=(7,8,9)
        for label in ('DECK 1','Deck2','D1 / D2','DECK 1+2','1+2','DECK 1/2'):
            spans=deck_spans(label,neutral,(first,second))
            self.assertEqual(''.join(text for text,_ in spans),label)
            for text,ink in spans:
                if '1' in text:self.assertEqual(ink,first)
                if '2' in text:self.assertEqual(ink,second)
        self.assertEqual(deck_spans('D12 / TRACK 21',neutral,(first,second)),[('D12 / TRACK 21',neutral)])
        spans=deck_spans('BOTH DECKS',neutral,(first,second))
        self.assertIn(('BOTH',first),spans);self.assertIn(('DECKS',second),spans)
        d=Display.__new__(Display);d.deck_colors=(first,second);runs=[]
        d.text_run=lambda x,y,text,color,scale:runs.append((x,text,color))
        d.text(10,20,'D1 / D2',neutral,2)
        self.assertEqual(runs[-1][0]+len(runs[-1][1])*12,10+len('D1 / D2')*12)

if __name__=='__main__':unittest.main()
