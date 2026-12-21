# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from capture_health import CaptureHealth,waiting_source

class Tests(unittest.TestCase):
    def streams(self,frames=100,active=1):return {name:dict(frames=frames,active=active,error=0,valid=1) for name in ('analog','usb')}
    def test_open_capture_without_progress_is_waiting_despite_stale_valid_flag(self):
        h=CaptureHealth();s=self.streams();self.assertFalse(h.update(s,10)['usb']['waiting'])
        self.assertFalse(h.update(s,11)['usb']['waiting'])
        self.assertTrue(h.update(s,12)['usb']['waiting'])
        s['usb']['frames']+=128;status=h.update(s,13)
        self.assertFalse(status['usb']['waiting']);self.assertTrue(status['analog']['waiting'])
    def test_reopen_counter_reset_and_inactive_capture(self):
        h=CaptureHealth();s=self.streams(active=0);self.assertTrue(h.update(s,1)['usb']['waiting'])
        s=self.streams(frames=0);self.assertFalse(h.update(s,2)['usb']['waiting'])
        self.assertTrue(h.update(s,4)['usb']['waiting'])
        s['usb']['frames']=256;self.assertFalse(h.update(s,5)['usb']['waiting'])
        s['usb']['frames']=0;self.assertFalse(h.update(s,6)['usb']['waiting'])
    def test_silence_with_real_frames_is_not_missing_input_and_file_is_independent(self):
        h=CaptureHealth()
        for second in range(10):self.assertFalse(h.update(self.streams(second*48000),second)['usb']['waiting'])
        c=SimpleNamespace(source='usb',file_info={'mode':False},capture_health={'usb':{'waiting':True}})
        self.assertEqual(waiting_source(c),'USB')
        c.file_info['mode']=True;self.assertEqual(waiting_source(c),'')
        c.file_info['mode']=False;c.source='other';self.assertEqual(waiting_source(c),'')
    def test_gap_counted_once_and_resume_keeps_evidence(self):
        h=CaptureHealth()
        def usb(t,n,active=1):return h.update(self.streams(n,active),t)['usb']
        usb(0,0)
        self.assertFalse(usb(3,0)['stalled'])
        usb(4,128)
        self.assertTrue(usb(6,128)['stalled'])
        self.assertEqual(usb(7,128)['stalls'],1)
        resumed=usb(8,256)
        self.assertEqual(resumed['last_gap_seconds'],4)
        self.assertEqual(resumed['resumptions'],1)
        self.assertFalse(resumed['stalled'])
        self.assertEqual(usb(10,256)['stalls'],2)
        self.assertFalse(usb(11,0)['stalled'])
        self.assertEqual(usb(12,128)['resumptions'],1)
        self.assertFalse(usb(14,128,0)['stalled'])
        self.assertEqual(usb(16,128)['stalls'],2)

    def test_missing_optional_status_has_no_spurious_warning(self):
        self.assertEqual(waiting_source(SimpleNamespace(source='usb',file_info={'mode':False})), '')

if __name__=='__main__':unittest.main()
