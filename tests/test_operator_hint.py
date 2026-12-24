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
