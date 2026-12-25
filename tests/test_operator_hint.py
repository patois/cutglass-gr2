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
        for held,platter in ((False,False),(False,True),(True,False)):
            state=SimpleNamespace(held=held,platter_held=platter,playing=True,lag_seconds=2.,velocity=-64.)
            labels=[]
            d=SimpleNamespace(profile=None,rect=lambda *args:None,text=lambda *args:labels.append(args))
            draw_readouts(d,c,state,deck_palette(c.theme))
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

    def test_preview_uses_actual_timeout(self):
        for setting,seconds in [('SHORT',3),('MEDIUM',5),('LONG',8)]:
            self.c.popup_time=setting
            d=Mock()
            draw_track_preview(d,self.c,deck_palette(self.c.theme))
            self.assertIn(f'{seconds}S IDLE',d.text.call_args.args[2])
