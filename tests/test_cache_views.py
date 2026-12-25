# SPDX-License-Identifier: MIT
from array import array
import ctypes as C
import gc
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_deck import NativeFileSource,FileDeck,CAPTURE_LAG,CHUNK,RefillBuffers
from playlist import Track,Decoder,DecodeError,DecodeCancelled,RATE,identity
from file_timeline import FileTimeline

class Tests(unittest.TestCase):
    def test_flac_overlap_tracks_direction_owner_and_failed_refills(self):
        from unittest.mock import Mock
        from dataclasses import replace
        track=Track(Path('track'),RATE,20*RATE,2,20*RATE,(),flac=True)
        buffers=RefillBuffers()
        reader=Mock()
        def refill(first,owner=track):
            timeline=FileTimeline((owner,),repeat='OFF')
            buffers.read(timeline,reader,first,first+CHUNK+RATE+CAPTURE_LAG)
            return reader.read.call_args.args[1:]
        overlap=RATE+CAPTURE_LAG
        self.assertEqual(refill(0),(0,CHUNK+overlap))
        self.assertEqual(refill(CHUNK),(CHUNK+overlap,CHUNK))
        self.assertEqual(refill(0),(0,CHUNK))
        reader.read.side_effect=DecodeCancelled('interrupted')
        with self.assertRaises(DecodeCancelled):refill(CHUNK)
        reader.read.side_effect=None
        self.assertEqual(refill(CHUNK),(CHUNK,CHUNK+overlap))
        self.assertEqual(refill(0,replace(track)),(0,CHUNK+overlap))

    def test_file_status_retries_only_on_contention_and_never_reuses_old_fields(self):
        calls=[]
        def attempt(handle,pointer):
            calls.append('try')
            if len(calls)==1:
                pointer._obj.epoch=7
                return 1
            return 0
        def wait(handle,pointer):
            calls.append('wait')
            pointer._obj.epoch=8
        source=SimpleNamespace(handle=1,_try_status=attempt,lib=SimpleNamespace(deck_file_status=wait))
        a=NativeFileSource.status(source);b=NativeFileSource.status(source)
        self.assertEqual((a.epoch,b.epoch),(7,8))
        self.assertEqual(calls,['try','try','wait'])

    def test_window_views_keep_correct_offset_and_both_backing_buffers_alive(self):
        source=SimpleNamespace()
        def encode(program,*,skip,into):
            self.assertEqual(skip,10);self.assertIsNone(into)
            source.program=program;n=len(program)-(CAPTURE_LAG+skip)*2
            source.encoded=(C.c_float*n)(*(500+2*skip+i for i in range(n)))
            return source.encoded
        source.encode=encode;deck=FileDeck.__new__(FileDeck);deck.source=source
        playlist=SimpleNamespace(frames=1000,read=lambda decoder,start,count:array('f',range(count*2)))
        raw,encoded=deck._window(playlist,None,10,5)
        self.assertEqual(list(raw),list(range(20,30)));self.assertEqual(list(encoded),list(range(520,530)))
        source.program[20]=123.5;source.encoded[0]=456.25
        self.assertEqual(raw[0],123.5);self.assertEqual(encoded[0],456.25)
        del source.program,source.encoded;gc.collect()
        self.assertEqual(raw[-1],29);self.assertEqual(encoded[-1],529)

    def test_refill_buffers_are_worker_local_and_split_reads_at_exact_track_edges(self):
        import threading
        class Reader:
            cancelled=threading.Event()
            def read(self,track,start,count,*,into):
                self.previous=getattr(self,'last',None)
                self.last=(track,start,count)
                into[0]=start
                return into
        reader=Reader();a,b=RefillBuffers(),RefillBuffers()
        frames=RATE+CHUNK+CAPTURE_LAG
        paths=[Path(__file__).with_name(name) for name in ('test_cache_views.py','test_file_timeline.py','file_pipeline.py')]
        tracks=[Track(path,RATE,frames*2,2,frames*2,identity(path)) for path in paths]
        for repeat in ('OFF','SINGLE','ALL'):
            for order in ('FORWARD','REVERSE','RANDOM'):
                p=FileTimeline(tracks,repeat,order,seed=1,single=1)
                for index in ([1] if repeat=='SINGLE' else range(3)):
                    origin=p.initial_position(index)
                    for offset in (frames,0,17):
                        window=a.read(p,reader,origin+offset,origin+offset+frames)
                        self.assertIs(window,a.program)
                        self.assertEqual(reader.last,(p.tracks[index],offset,frames))
                        self.assertEqual(window[0],offset)
                        self.assertEqual(len(window),frames*2)
                    joined=a.read(p,reader,origin+frames+1,origin+frames*2+1)
                    if repeat=='OFF' and index==2:self.assertIsNone(joined)
                    else:
                        self.assertIs(joined,a.program)
                        following=index if repeat=='SINGLE' else (index+1)%3
                        self.assertEqual(reader.previous,(p.tracks[index],frames+1,frames-1))
                        self.assertEqual(reader.last,(p.tracks[following],0,1))
                        self.assertEqual((joined[0],joined[-2]),(frames+1,0))
                    self.assertIsNone(a.read(p,reader,origin,origin+frames-1))
        self.assertIsNot(a.program,b.read(p,reader,p.origin,p.origin+frames))
        self.assertEqual(a.program[0],frames+1)
        self.assertEqual(C.addressof(a.groove),C.addressof(C.c_float.from_buffer(a.program))+frames*8)
        self.assertEqual(C.sizeof(a.groove),CHUNK*8)

    @unittest.skipUnless(sys.byteorder=='little','native stereo floats')
    def test_refill_rejects_bad_buffers_mutation_short_reads_and_cancellation(self):
        from io import BytesIO
        from unittest.mock import Mock
        path=Path(__file__)
        track=Track(path,RATE,4,2,4,identity(path))
        decoder=Decoder()
        samples=memoryview(array('f',range(8)))
        decoder._start=Mock()
        for bad in (samples[:6],samples.toreadonly(),samples.cast('B'),samples[::2]):
            with self.assertRaises(DecodeError):decoder.read(track,0,4,into=bad)
        decoder._start.assert_not_called()
        for payload in (bytes(28),bytes(36),array('f',[float('nan')]*8).tobytes()):
            child=Mock(stdout=BytesIO(payload))
            child.wait.return_value=0
            decoder._start.return_value=child
            with self.assertRaises(DecodeError):decoder.read(track,0,4,into=samples)
        child=Mock(stdout=BytesIO(array('f',range(8)).tobytes()))
        child.wait.return_value=0
        decoder._start.return_value=child
        self.assertIs(decoder.read(track,0,4,into=samples),samples)
        self.assertEqual(list(samples),list(range(8)))
        decoder=Decoder();decoder.cancel()
        with self.assertRaises(DecodeCancelled):decoder.read(track,0,4,into=samples)
        with self.assertRaisesRegex(DecodeError,'changed'):
            decoder.read(Track(path,RATE,4,2,4,()),0,4,into=samples)
