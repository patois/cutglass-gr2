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
    self.assertEqual([e.name for e in b.snapshot()['entries']],['inside.wav'])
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
   self.assertEqual(b.snapshot()['pressed'],frozenset(('SELECT ALL','CLEAR PLAYLIST')))
   c.browser_touch('cancel',1,0,0);self.assertEqual(b.snapshot()['pressed'],frozenset(('CLEAR PLAYLIST',)))
   x,y,w,h,name=ACTIONS[2];c.browser_touch('move',2,0,0);self.assertFalse(b.snapshot()['pressed'])
   c.browser_touch('move',2,x+10,y+10);self.assertIn(name,b.snapshot()['pressed'])
   c.reset_input();self.assertFalse(b.snapshot()['pressed'])
 def test_clear_action_is_distinct_from_close_and_selection(self):
  with tempfile.TemporaryDirectory() as td:
   b=FileBrowser(td,root=td);b.close();a=[];c=Controls(Audio(),a.append);c.browser=b;c.view=3
   b.set_selection([Path(td)/'one.wav']);c.browser_action('CLEAR PLAYLIST')
   self.assertIn('file_clear',a);self.assertFalse(b.snapshot()['selected'])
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
   for label in ('SELECT ALL','CLEAR PLAYLIST','CLOSE'):self.assertIn(label,d.words)
   b.press(1);d=Drawing();draw_browser(d,b,t);self.assertIn((x,y,w,h,'panel'),d.rects)

 def test_load_confirmation_cancels_underlying_holds(self):
  with tempfile.TemporaryDirectory() as td:
   b=FileBrowser(td,root=td);b.close();c=Controls(Audio(),lambda _:None);c.browser=b;c.view=3
   b.set_selection([Path(td)/'one.wav']);b.press(2,'PARENT');c.browser_action('LOAD')
   self.assertIsNotNone(c.load_question);self.assertFalse(b.snapshot()['pressed'])
   c.answer_load(False);self.assertFalse(b.snapshot()['pressed'])
