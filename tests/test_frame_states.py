# SPDX-License-Identifier: MIT
"""One shared status/routes read per frame, retaining independent deck metadata."""
import ctypes as C
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from audio import Audio,Status
from session import DualAudio,SessionStatus,Routes

class Tests(unittest.TestCase):
    def fixture(self):
        calls=[]
        class Native:
            def deck_panel_bits(self,handle):
                calls.append(('panel',handle));return int(handle==1)
            def deck_status(self,handle,value,history):
                calls.append(('deck',handle));s=C.cast(value,C.POINTER(Status)).contents
                s.position=handle*17;s.playing=handle==1
            def session_status(self,handle,value):
                calls.append(('shared',handle));s=C.cast(value,C.POINTER(SessionStatus)).contents
                s.mix=.37;s.gain=s.hf_gain=1;s.deck1_gain=.6;s.deck2_gain=.4
                s.stream[0].xruns=2;s.stream[0].delay=211;s.stream[0].valid=1
                s.stream[1].xruns=3;s.stream[1].active=1;s.stream[1].delay=87
                s.stream[2].xruns=5;s.stream[2].active=0;s.stream[2].delay=99
            def session_frame_states(self,handle,shared,routes,left,right):
                calls.append(('frame',handle))
                self.session_status(handle,shared)
                self.session_routes(handle,routes)
                self.deck_status(1,left,None)
                self.deck_status(2,right,None)
            def session_routes(self,handle,value):
                calls.append(('routes',handle));r=C.cast(value,C.POINTER(Routes)).contents;r.capture[0]=0;r.capture[1]=1
        session=DualAudio.__new__(DualAudio);session.lib=Native();session.handle=17;session.sharp=0;session.lag=1
        session._try_frame=lambda *args:False
        decks=[]
        for index in range(2):
            deck=Audio.__new__(Audio);deck.owner=session;deck.deck_index=index;deck.handle=index+1;deck.lib=session.lib;deck._panel_bits=session.lib.deck_panel_bits;decks.append(deck)
        session.decks=tuple(decks)
        return session,calls

    def test_shared_snapshot_preserves_deck_heads_and_capture_routes(self):
        session,calls=self.fixture();states=session.frame_states()
        self.assertEqual(calls,[('frame',17),('shared',17),('routes',17),('deck',1),('deck',2)])
        a,b=states
        self.assertEqual((a.position,b.position),(17,34))
        self.assertEqual((a.playing,b.playing),(True,False))
        self.assertEqual((a.xruns,b.xruns),(5,7))
        self.assertEqual((a.capture_delay_frames,b.capture_delay_frames),(87,99))
        self.assertEqual((a.recording,b.recording),(1,0))
        self.assertEqual(a.output_delay_frames,211);self.assertEqual(b.output_delay_frames,211)
        self.assertEqual(a.mix,b.mix)
        a.position=900
        self.assertEqual(b.position,34)

    def test_stream_fields_follow_routing_even_when_reusing_deck_status(self):
        session,calls=self.fixture()
        state=Status();shared=SessionStatus();routes=Routes()
        shared.gain=shared.hf_gain=1
        for i,stream in enumerate(shared.stream):
            stream.buffer=288+i;stream.period=72+i;stream.avail=80-i
            stream.delay=-2+i;stream.valid=int(i!=1)
            stream.xruns=2+i;stream.active=int(i!=2)
        def fields(prefix):
            return tuple(getattr(state,prefix+'_'+key) for key in
                         ('buffer_frames','period_frames','avail_frames','delay_frames','delay_valid'))
        for source in (0,1,2,1,0):
            routes.capture[1]=source
            session.decorate_status(state,1,shared=shared,routes=routes)
            self.assertEqual(fields('output'),(288,72,80,-2,1))
            self.assertEqual(fields('capture'),((289,73,79,-1,0),(290,74,78,0,1),(0,0,0,0,0))[source])
            self.assertEqual((state.xruns,state.recording),((5,1),(6,0),(2,1))[source])
        self.assertEqual(calls,[])

    def test_partial_snapshot_is_discarded_and_success_never_retries(self):
        session,calls=self.fixture()
        def busy(handle,shared,routes,left,right):
            C.cast(left,C.POINTER(Status)).contents.position=999
            return False
        session._try_frame=busy
        self.assertEqual(session.frame_states()[0].position,17)
        calls.clear()
        def ready(*args):
            session.lib.session_frame_states(*args)
            return True
        session._try_frame=ready
        self.assertEqual(session.frame_states()[1].position,34)
        self.assertEqual(calls.count(('frame',17)),1)

    def test_panel_status_reads_fresh_transport_without_shared_pcm_queries(self):
        session,calls=self.fixture()
        self.assertTrue(session.decks[0].panel_status().playing)
        self.assertFalse(session.decks[1].panel_status().playing)
        self.assertEqual(calls,[('panel',1),('panel',2)])

    def test_ready_panel_samples_native_bits_each_time(self):
        session,calls=self.fixture()
        deck=session.decks[0]
        words=iter((2,1,3,0))
        deck._panel_bits=lambda handle:next(words)
        self.assertEqual([deck.panel_status() for _ in range(4)],[(0,1),(1,0),(1,1),(0,0)])
        self.assertEqual(calls,[])

    def test_standalone_status_still_refreshes_shared_state(self):
        session,calls=self.fixture();session.decks[1].status()
        self.assertEqual(calls,[('deck',2),('shared',17),('routes',17)])

    def test_projected_chassis_reuse_is_per_side_and_tracks_caps_and_camera(self):
        from geometry import Geometry
        audio=Audio.__new__(Audio)
        audio.theme_chassis_buffer=[object(),object()]
        audio.theme_chassis_keys=[None,None]
        calls=[]
        def draw(buffer,capacity,*args):
            calls.append(args)
            return 228
        audio.theme_chassis_native=draw
        g=Geometry()
        for _ in range(3):
            for side in (0,1):
                self.assertEqual(audio.custom_chassis_vertices(g,'TECHNO',side),(audio.theme_chassis_buffer[side],228))
        self.assertEqual(len(calls),2)
        audio.custom_chassis_vertices(g,'TECHNO',0,held=1)
        g.pan_x+=1
        audio.custom_chassis_vertices(g,'TECHNO',0,held=1)
        audio.custom_chassis_vertices(g,'SILVER',0,held=1)
        self.assertEqual(len(calls),5)
