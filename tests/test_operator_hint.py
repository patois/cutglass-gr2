# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Performance Operator legends and track preview feedback."""
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from cutglass import operator_hint
from palette import deck_palette
from settings_ui import draw_track_preview
from test_controls import Audio


class Tests(unittest.TestCase):
    def setUp(self):
        self.c=Controls(Audio(),lambda _:None)

    def check(self,text):
        hint=operator_hint(self.c)
        self.assertIn(text,hint)
        self.assertLessEqual(len(hint),42)

    def test_mode_switch_and_deferred_requests(self):
        c=self.c
        self.check('PUSH: OPEN FILES')
        c.file_info.update(names=('A','B'))
        self.check('PUSH: FILE')
        c.file_info.update(desired=True)
        self.check('PUSH: LIVE')
        c.file_info.update(mode=True)
        self.check('TURN: TRACK / PUSH: LIVE')
        c.file_info.update(desired=False)
        self.check('TURN: TRACK / PUSH: FILE')

    def test_hand_and_source_labels_leave_space_before_clock(self):
        from cutglass import draw_readouts
        from types import SimpleNamespace
        c=self.c;c.transport_bar=True;c.fader_bar=False;c.values['scope_opacity']=0
        c.source='other'
        for held,platter,mode in ((False,False,'MOTOR ON'),(False,True,'HAND ON RIM'),
                                  (True,False,'HAND ON VINYL'),(True,True,'VINYL + RIM')):
            state=SimpleNamespace(held=held,platter_held=platter,playing=True,lag_seconds=2.,velocity=-64.)
            labels=[]
            d=SimpleNamespace(profile=None,rect=lambda *args:None,text=lambda *args:labels.append(args))
            draw_readouts(d,c,state,deck_palette(c.theme))
            self.assertEqual(labels[0][:3],(16,578,mode))
            self.assertIn('D1 / DECK 2',[label[2] for label in labels])
            row=sorted(label for label in labels if label[1]>=578)
            for (x,y,label,_,scale),following in zip(row,row[1:]):
                self.assertLessEqual(x+6*scale*len(label)+4,following[0])

    def test_preview_precedence(self):
        c=self.c
        c.file_info.update(names=('A','B'),mode=True,desired=True,selected=1)
        c.op_track_pending=(1,1)
        for action in ('LOAD NOW','QUEUE NEXT'):
            c.track_action=action
            self.check('2/2 / PUSH: '+action)
        c.shift=True
        self.check('TURN OR PUSH: INPUT')
        c.op_track_pending=None
        c.source_pending='other';c.source_manual=True
        c.encoder_popup=('OP','source',float('inf'))
        self.check('DECK 2 / PUSH TO APPLY')
        c.shift=False;c.encoder_popup=None
        self.check('TURN OR PUSH: INPUT')
        c.pressed['SETTINGS']=False
        self.check('LAST SETTING')
        c.tempo_popup=True
        self.check('PUSH: TAP')

    def test_encoder_popup_keeps_the_chosen_bounds_during_input(self):
        from contextlib import contextmanager
        from types import SimpleNamespace
        from settings_ui import draw_encoder_popup
        c=self.c;c.encoder_popup=('OP','track',float('inf'));c.values['scope_opacity']=.5
        rects=[];bounds=[]
        @contextmanager
        def region(amount,box):
            bounds.append(box)
            c.encoder_popup=('OP','pitch',float('inf'))
            yield
        d=SimpleNamespace(opacity_region=region,alpha_rect=lambda *a:rects.append(a[:4]),text=lambda *a:None)
        draw_encoder_popup(d,c,deck_palette(c.theme))
        self.assertEqual(rects[0],bounds[0])
        self.assertEqual(bounds[0][3],264)
        draw_encoder_popup(d,c,deck_palette(c.theme))
        self.assertEqual(rects[2],bounds[1])
        self.assertEqual(bounds[1][3],114)

    def test_long_track_mix_suffix_and_input_errors_fit_their_cards(self):
        from settings_ui import draw_encoder_popup,popup_bounds
        from types import SimpleNamespace
        from contextlib import nullcontext
        c=self.c
        c.route_error='INPUT ERROR '+'X'*68
        c.source_preview_error=c.route_error
        c.file_info.update(names=('A'+'ß'*110+' - NIGHT MIX.wav',),selected=0,queued_track=0)
        words=[]
        d=SimpleNamespace(opacity=lambda _:nullcontext(),alpha_rect=lambda *a:None,rect=lambda *a:None,
                          text=lambda *args:words.append(args))
        for key in ('track','queued_track','route_error','source'):
            c.encoder_popup=('OP',key,float('inf'))
            words.clear()
            draw_encoder_popup(d,c,deck_palette(c.theme))
            x,y,w,h=popup_bounds(c,key)
            for left,top,text,_,scale in words:
                self.assertGreaterEqual(left,x)
                self.assertLessEqual(left+6*len(text)*scale,x+w)
                self.assertLessEqual(top+7*scale,y+h)
            labels=''.join(row[2] for row in words)
            if key in ('route_error','source'):
                self.assertEqual(labels.count('X'*68),1)
                self.assertIn('KEEP TURNING' if key=='source' else 'INPUT UNCHANGED',labels)
            else:
                self.assertIn('1: A',labels)
                self.assertIn('MIX.WAV',labels)

    def test_preview_uses_actual_timeout(self):
        for setting,seconds in [('SHORT',3),('MEDIUM',5),('LONG',8)]:
            self.c.popup_time=setting
            d=Mock()
            draw_track_preview(d,self.c,deck_palette(self.c.theme))
            self.assertIn(f'{seconds}S IDLE',d.text.call_args.args[2])

    def test_track_rows_wrap_once_around_center(self):
        for names,selected,expected in (('ABCDE',0,[4,5,1,2,3]),('ABCDE',4,[3,4,5,1,2]),
                                        ('ABCD',0,[4,1,2,3]),('ABC',2,[2,3,1]),
                                        ('AB',1,[2,1]),('A',0,[1]),('',0,[])):
            self.c.file_info.update(names=tuple(names),selected=selected)
            d=Mock()
            draw_track_preview(d,self.c,deck_palette(self.c.theme))
            rows=[call.args[2] for call in d.text.call_args_list if call.args[2][0].isdigit()]
            self.assertEqual([int(row.split(':')[0]) for row in rows],expected)
