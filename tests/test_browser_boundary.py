# SPDX-License-Identifier: MIT
from pathlib import Path
import tempfile,time,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_browser import FileBrowser,Entry,ACTIONS,draw_browser
from controls import Controls
from test_controls import Audio

class Tests(unittest.TestCase):
 def test_root_parent_and_symlink_escape(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td).resolve()/'media';root.mkdir();outside=root.parent/'outside';outside.mkdir()
   (outside/'secret.wav').touch();(root/'escape').symlink_to(outside,target_is_directory=True)
   (root/'escape.wav').symlink_to(outside/'secret.wav');(root/'inside.wav').touch()
   b=FileBrowser(outside,root=root)
   try:
    self.assertEqual(b.path,root);b.open();end=time.monotonic()+2
    while b.snapshot()['loading'] and time.monotonic()<end:time.sleep(.005)
    self.assertEqual([e.name for e in b.snapshot()['entries']],['..','inside.wav'])
    b.action('PARENT');self.assertEqual(b.path,root)
    b.open(root/'escape');self.assertEqual(b.path,root)
    b.set_selection([outside/'secret.wav',root/'inside.wav']);self.assertEqual(b.snapshot()['selected'],(root/'inside.wav',))
    b.toggle(root/'escape.wav');self.assertEqual(len(b.snapshot()['selected']),1)
   finally:b.close()
 def test_independent_pressed_buttons_cancel_and_no_open_popup(self):
  with tempfile.TemporaryDirectory() as td:
   b=FileBrowser(td,root=td);b.close();c=Controls(Audio(),lambda _:None);c.browser=b
   c.button_popup=('old','old',999999);c.open_browser();self.assertIsNone(c.button_popup)
   for ident,index in ((1,1),(2,2)):
    x,y,w,h,name=ACTIONS[index];c.browser_touch('down',ident,x+10,y+10)
   self.assertEqual(b.snapshot()['pressed'],frozenset(('SELECT ALL','CLEAR SELECTION')))
   c.browser_touch('cancel',1,0,0);self.assertEqual(b.snapshot()['pressed'],frozenset(('CLEAR SELECTION',)))
   x,y,w,h,name=ACTIONS[2];c.browser_touch('move',2,0,0);self.assertFalse(b.snapshot()['pressed'])
   c.browser_touch('move',2,x+10,y+10);self.assertIn(name,b.snapshot()['pressed'])
   c.reset_input();self.assertFalse(b.snapshot()['pressed'])
 def test_clear_action_is_distinct_from_close_and_selection(self):
  with tempfile.TemporaryDirectory() as td:
   b=FileBrowser(td,root=td);b.close();a=[];c=Controls(Audio(),a.append);c.browser=b;c.view=3
   b.set_selection([Path(td)/'one.wav']);c.browser_action('CLEAR SELECTION')
   self.assertNotIn('file_clear',a);self.assertFalse(b.snapshot()['selected'])
   b.set_selection([Path(td)/'two.wav']);c.browser_action('CLOSE')
   self.assertFalse(b.snapshot()['selected']);self.assertNotIn('file_load',a)

 def test_draw_has_held_feedback_and_explicit_labels(self):
  class Drawing:
   def __init__(self):self.rects=[];self.words=[]
   def rect(self,*v):self.rects.append(v)
   def text(self,x,y,text,*args):self.words.append(text)
   def line(self,*args):pass
  with tempfile.TemporaryDirectory() as td:
   b=FileBrowser(td,root=td);b.close();t={key:key for key in ('ink','text','dim','accent','panel','active','raised','vinyl')}
   b.press(1,'SELECT ALL');d=Drawing();draw_browser(d,b,t)
   x,y,w,h,name=ACTIONS[1];self.assertIn((x,y,w,h,'raised'),d.rects)
   for label in ('SELECT ALL','CLEAR SELECTION','CLOSE'):self.assertIn(label,d.words)
   self.assertIn('LOAD 0',d.words)
   b.press(1);d=Drawing();draw_browser(d,b,t,shift=True);self.assertIn((x,y,w,h,'panel'),d.rects)
   self.assertIn('APPEND 0',d.words);self.assertNotIn('LOAD 0',d.words)

 def test_load_confirmation_cancels_underlying_holds(self):
  with tempfile.TemporaryDirectory() as td:
   b=FileBrowser(td,root=td);b.close();c=Controls(Audio(),lambda _:None);c.browser=b;c.view=3
   b.set_selection([Path(td)/'one.wav']);b.press(2,'PARENT');c.browser_action('LOAD')
   self.assertIsNotNone(c.load_question);self.assertFalse(b.snapshot()['pressed'])
   c.answer_load(False);self.assertFalse(b.snapshot()['pressed'])

 def test_touch_load_keeps_press_time_append_choice_through_confirmation(self):
  with tempfile.TemporaryDirectory() as td:
   b=FileBrowser(td,root=td);b.close();calls=[];c=Controls(Audio(),lambda name:calls.append((c.load_paths,c.load_append)) if name=='file_load' else None);c.browser=b;c.view=3
   for shifted in (False,True):
    c.view=3;c.shift=shifted;b.set_selection([Path(td)/'one.wav'])
    x,y,w,h,name=ACTIONS[3];c.browser_touch('down',1,x+10,y+10)
    c.shift=not shifted;c.browser_touch('up',1,x+10,y+10)
    self.assertEqual(c.question_kind,'append' if shifted else 'load')
    b.set_selection([Path(td)/'two.wav']);c.shift=False;c.answer_load(True)
    self.assertEqual(calls[-1],((Path(td).resolve()/'one.wav',),shifted))
    self.assertFalse(c.load_append)

 def test_shift_preset_and_focused_operator_append_use_press_time_modifier(self):
  with tempfile.TemporaryDirectory() as td:
   b=FileBrowser(td,root=td);b.close();c=Controls(Audio(),lambda _:None);c.browser=b
   for button in ('PRESET','OP_PUSH'):
    c.view=3;c.shift=True;b.set_selection([Path(td)/'one.wav'])
    with b.lock:b.cursor=len(b.entries)+3
    c.button(button,True);c.shift=False;c.button(button,False)
    self.assertEqual(c.question_kind,'append');c.answer_load(False)

 def test_parent_row_is_always_first_in_root_child_empty_loading_and_error(self):
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as td:
   root=Path(td).resolve();child=root/'child';child.mkdir();(root/'a.wav').touch()
   b=FileBrowser(root,root=root)
   def ready():
    end=time.monotonic()+2
    while b.snapshot()['loading'] and time.monotonic()<end:time.sleep(.005)
    self.assertFalse(b.snapshot()['loading'])
   try:
    for folder in (root,child):
     b.open(folder);self.assertEqual(b.snapshot()['entries'][0].name,'..');ready()
     entry=b.snapshot()['entries'][0];self.assertTrue(entry.parent);self.assertTrue(entry.directory)
     self.assertEqual(entry.path,root)
     b.action('SELECT ALL');self.assertNotIn(entry.path,b.snapshot()['selected'])
     b.activate(entry);ready();self.assertEqual(b.path,root)
    b.action('PARENT');ready();expected=b.path
    b.activate(b.snapshot()['entries'][0]);ready();self.assertEqual(b.path,expected)
    with patch('file_browser.os.scandir',side_effect=PermissionError('unavailable')):
     b.open(child);ready();self.assertEqual([e.name for e in b.snapshot()['entries']],['..'])
     self.assertIn('unavailable',b.snapshot()['error'])
   finally:b.close()
