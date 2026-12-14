# SPDX-License-Identifier: MIT
import gc
import json
from pathlib import Path
import sys
import tempfile
import unittest
import weakref

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from input_trace import InputTrace,write_metadata


class Tests(unittest.TestCase):
    def test_exact_bounded_event_order_and_empty_history(self):
        trace=InputTrace()
        self.assertEqual(trace.encoded(),b'[]')
        events=[dict(arrived=174000+i*.008,timestamp=173999.999+i*.008,type='touch_contact',
                     event=['move',3970,i%1024,i%600],precise=[i/7,i/9],quantum=[1023/799,599/479]) for i in range(4100)]
        for event in events:trace.append(event)
        self.assertEqual(len(trace),4096)
        self.assertEqual(json.loads(trace.encoded()),events[-4096:])
        self.assertEqual(list(trace),events[-4096:])

    def test_history_does_not_retain_mutable_event_graphs(self):
        class Event(dict):pass
        trace=InputTrace(2);event=Event(event=['button','PLAY',True],precise=None)
        reference=weakref.ref(event);trace.append(event)
        event['event'][2]=False
        self.assertTrue(list(trace)[0]['event'][2])
        del event;gc.collect()
        self.assertIsNone(reference())
        iterator=iter(trace);trace.append(dict(event=['button','PLAY',False]))
        self.assertEqual(len(list(iterator)),1)

    def test_metadata_preserves_header_and_complete_trace(self):
        trace=InputTrace()
        for i in range(4096):trace.append(dict(event=['move',i,23,81],timestamp=10+i*.008,label='quote " / café'))
        for header in ({},dict(frames=192000,frame_bytes=32,sample_rate=48000,values=dict(gain=.75),label='Ω')):
            with tempfile.TemporaryDirectory() as folder:
                path=Path(folder)/'metadata.json';write_metadata(path,header,trace)
                self.assertEqual(json.loads(path.read_bytes()),dict(header,input_events=list(trace)))
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'invalid.json'
            with self.assertRaises(ValueError):write_metadata(path,dict(input_events=[]),trace)
            self.assertFalse(path.exists())
