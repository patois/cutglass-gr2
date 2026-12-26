# SPDX-License-Identifier: MIT
from array import array
from pathlib import Path
import sys
import tempfile
import threading
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from playlist import Track,identity,DecodeError,DecodeCancelled,RATE
from file_timeline import FileTimeline,MAX_TIMELINE

class Decoder:
    def __init__(self):self.calls=0;self.cancelled=threading.Event()
    def read(self,track,start,count,*,into=None):
        self.calls+=1
        data=array('f',(float(int(track.path.stem)*100+i) for i in range(start*2,(start+count)*2)))
        if into is None:return data
        into[:]=data
        return into

class Tests(unittest.TestCase):
    def test_cursor_order_reuse_preserves_every_identity_and_invalid_sentinels(self):
        from file_timeline import ORDERS,ordered_indices,remap_cursors
        count=93
        positions=(*range(count),-1,None,count,False)
        for old in ORDERS:
            indices=ordered_indices(count,old,51)
            for new in ORDERS:
                for seed in (51,72):
                    target=ordered_indices(count,new,seed)
                    expected=tuple(target.index(i) for i in indices)+(-1,None,count,False)
                    for active in (None,(),indices):
                        self.assertEqual(remap_cursors(count,old,51,new,seed,positions,active),expected)

    def test_optional_refill_gap_is_bounded_and_expires_without_a_waiter(self):
        from file_deck import PrefetchBudget
        budget=PrefetchBudget()
        self.assertTrue(budget.acquire(1.))
        budget.request_preview(1.01)
        budget.release(1.2)  # stale request
        self.assertTrue(budget.acquire(1.2))
        budget.request_preview(1.25)
        budget.release(1.3)
        self.assertFalse(budget.acquire(1.39))
        self.assertTrue(budget.acquire(1.4))
        budget.request_preview(1.41)
        budget.release(1.42)
        self.assertTrue(budget.acquire(1.43))  # too soon for another gap
        budget.request_preview(1.84)
        budget.frame(1.85,True,False)
        budget.release(1.87)
        self.assertFalse(budget.acquire(2.))
        self.assertTrue(budget.acquire(2.12))
        budget.release(2.15)

    def test_cache_uses_frame_pressure_before_file_cooldown(self):
        from tempo_model import AnalysisBudget
        from file_deck import PrefetchBudget
        for interval,work,xruns in ((.021,.010,0),(.017,.0151,0),(.017,.010,1)):
            analysis=AnalysisBudget(2)
            cache=PrefetchBudget()
            def frame(now,interval,work):
                pressure=analysis.frame(now,interval,work,False,True,xruns)
                cache.frame(now,False,pressure)
            frame(1.,interval,work)
            frame(1.017,.020,.015)
            self.assertFalse(cache.acquire(1.049))
            self.assertTrue(cache.acquire(1.051))
            cache.release(1.051)
            self.assertGreater(analysis.resume_at,1.3)
            # A second tight frame extends the pause while cache fills.
            frame(2.,.021,.010)
            frame(2.04,.017,.016)
            self.assertFalse(cache.acquire(2.08))
            self.assertTrue(cache.acquire(2.091))
            cache.release(2.091)

    def test_startup_gap_requires_ready_decks_and_keeps_urgent_refills(self):
        from file_deck import PrefetchBudget
        from types import SimpleNamespace
        def deck(**changes):
            info=dict(mode=True,phase='READY',loading=False,repeat='ALL',
                      first=RATE,position=9*RATE,end=21*RATE,frames=21*RATE)
            return SimpleNamespace(file_info=dict(info,**changes))
        for peer in (deck(),deck(mode=False),deck(repeat='OFF',end=10*RATE,frames=10*RATE)):
            budget=PrefetchBudget()
            budget.start_playback(1.,[deck(),peer])
            budget.frame(1.1,True,False)
            budget.frame(2.,False,True)
            self.assertFalse(budget.acquire(5.99))
            self.assertTrue(budget.urgent(8*RATE,RATE,21*RATE,0))
            self.assertTrue(budget.urgent(14*RATE,RATE,21*RATE,21*RATE))
            self.assertTrue(budget.acquire(6.))
            budget.release(6.)
        for peer in (deck(loading=True),deck(phase='LOADING'),deck(phase='ERROR'),
                     deck(end=21*RATE-1),deck(first=RATE+1),deck(position=21*RATE)):
            budget=PrefetchBudget()
            budget.start_playback(1.,[deck(),peer])
            self.assertTrue(budget.acquire(1.))
        budget=PrefetchBudget()
        budget.start_playback(1.,[deck(mode=False),deck(mode=False)])
        self.assertTrue(budget.acquire(1.))

    def test_prefetch_yields_to_gestures_late_frames_and_other_deck(self):
        from file_deck import PrefetchBudget
        budget=PrefetchBudget()
        budget.frame(1.,True,False)
        budget.frame(1.1,False,True)
        self.assertFalse(budget.acquire(1.2))
        self.assertTrue(budget.acquire(1.26))
        self.assertFalse(budget.acquire(1.27))
        budget.slot.release()
        budget.frame(2.,False,True)
        self.assertFalse(budget.acquire(2.03))
        self.assertTrue(budget.acquire(2.1))
        budget.slot.release()
        for head in (RATE,19*RATE):
            self.assertEqual(budget.urgent(head,0,20*RATE,-RATE),head==RATE)
            self.assertEqual(budget.urgent(head,0,20*RATE,20*RATE),head==19*RATE)

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.tracks=[]
        for i,frames in enumerate((3,2,4)):
            path=self.root/f'{i+1}.wav';path.write_bytes(b'fixture')
            self.tracks.append(Track(path,48000,frames,2,frames,identity(path)))
    def tearDown(self):self.temp.cleanup()
    def test_stage_owns_zero_tail_and_can_cancel_between_tracks(self):
        from file_deck import RefillBuffers,CAPTURE_LAG
        timeline=FileTimeline(self.tracks)
        reader=Decoder()
        cancelled=RefillBuffers(lead=0,count=timeline.frames,stage_current=lambda:reader.calls==0)
        with self.assertRaises(DecodeCancelled):
            cancelled.read(timeline,reader,0,timeline.frames)
        self.assertEqual(reader.calls,1)
        fresh=RefillBuffers(lead=0,count=timeline.frames,stage_current=lambda:True)
        actual=fresh.read(timeline,reader,0,timeline.frames)
        expected=timeline.read(Decoder(),0,timeline.frames)
        self.assertEqual(actual,expected+array('f',[0])*(2*CAPTURE_LAG))
        self.assertEqual(len(fresh.groove),2*timeline.frames)
        self.assertIsNot(actual.obj,cancelled.program.obj)
        actual[-1]=1.
        self.assertIsNone(fresh.read(timeline,reader,0,timeline.frames))

    def test_refill_across_tracks_validates_the_whole_unpublished_join(self):
        from dataclasses import replace
        from file_deck import RefillBuffers,CHUNK,CAPTURE_LAG
        frames=RATE+CHUNK+CAPTURE_LAG
        tracks=[replace(t,frames=2*RATE) for t in self.tracks]
        playlist=FileTimeline(tracks)
        buffers=RefillBuffers()
        class Reader(Decoder):
            change=False
            def read(self,track,start,count,*,into):
                self.calls+=1
                into[:]=array('f',[float(track.path.stem)])*(count*2)
                if self.change and track==tracks[-1]:tracks[0].path.write_bytes(b'changed upstream source')
                return into
        reader=Reader()
        # A superseded request stops before the next decode. The prefix
        # must not be used as consecutive FLAC history on a later refill.
        with self.assertRaises(DecodeCancelled):
            buffers.read(playlist,reader,0,frames,(None,None,lambda:reader.calls==0))
        self.assertEqual(reader.calls,1)
        self.assertIsNone(buffers.previous)
        program=buffers.read(playlist,reader,0,frames)
        self.assertEqual(reader.calls,4)
        self.assertEqual([program[i] for i in (0,4*RATE-1,4*RATE,8*RATE-1,8*RATE,-1)],[1,1,2,2,3,3])
        reader.change=True
        with self.assertRaisesRegex(DecodeError,'changed'):
            buffers.read(playlist,reader,0,frames)
        self.assertIsNone(buffers.previous)

    def test_repeated_refills_preserve_phase_memo_and_validation(self):
        from dataclasses import replace
        from file_deck import RefillBuffers,CHUNK,CAPTURE_LAG
        from file_timeline import MEMO_FRAMES
        frames=RATE+CHUNK+CAPTURE_LAG
        buffers=RefillBuffers()
        for length in (1,9,MEMO_FRAMES,MEMO_FRAMES+1,CHUNK,CHUNK+1,frames):
            loop=FileTimeline([replace(self.tracks[0],frames=length)],'SINGLE')
            reader=Decoder()
            for phase in (0,length-1,length//2,length//2+1):
                start=loop.origin+phase
                expected=loop.read(Decoder(),start,frames)
                self.assertIs(buffers.read(loop,reader,start,start+frames),buffers.program)
                self.assertEqual(bytes(buffers.program),bytes(expected))
            self.assertEqual(reader.calls,1 if length<=MEMO_FRAMES else 4)
        loop=FileTimeline(self.tracks,'ALL','REVERSE')
        reader=Decoder()
        start=loop.origin-1
        self.assertEqual(buffers.read(loop,reader,start,start+frames),loop.read(Decoder(),start,frames))
        reader.cancelled.set()
        with self.assertRaises(DecodeCancelled):buffers.read(loop,reader,start,start+frames)
        reader.cancelled.clear()
        self.tracks[1].path.write_bytes(b'changed source')
        with self.assertRaisesRegex(DecodeError,'changed'):buffers.read(loop,reader,start,start+frames)

    def test_partial_refill_shape_and_final_padding(self):
        from file_deck import RefillBuffers,CAPTURE_LAG,CHUNK
        from dataclasses import replace
        frames=3*RATE+CAPTURE_LAG-1
        timeline=FileTimeline([replace(self.tracks[0],frames=frames)])
        start=RATE
        buffers=RefillBuffers.for_refill(None,start,2*RATE,frames+1)
        self.assertIs(buffers,RefillBuffers.for_refill(buffers,start,2*RATE,frames+1))
        self.assertIsNot(buffers,RefillBuffers.for_refill(buffers,start-1,2*RATE,frames+1))
        self.assertIsNot(buffers,RefillBuffers.for_refill(buffers,start,CHUNK,frames+CHUNK))
        for _ in range(2):
            new=RefillBuffers.for_refill(buffers,start,2*RATE,frames)
            self.assertIsNot(new,buffers)
            raw=new.read(timeline,Decoder(),0,frames)
            self.assertEqual(len(new.groove),4*RATE)
            self.assertEqual(raw[-3],100+2*frames-1)
            self.assertEqual(tuple(raw[-2:]),(0,0))
            raw[-1]=1.
            buffers=new

    def test_small_repeat_window_never_rotates_the_saved_period(self):
        from file_deck import RefillBuffers,CAPTURE_LAG
        timeline=FileTimeline(self.tracks,'ALL')
        count=(timeline.logical_frames+1)//2
        reader=Decoder()
        for phase in (1,0,timeline.logical_frames-1):
            start=timeline.origin+phase
            frames=count+CAPTURE_LAG
            buffers=RefillBuffers(lead=0,count=count,stage_current=lambda:True)
            actual=buffers.read(timeline,reader,start,start+frames)
            self.assertEqual(bytes(actual),bytes(timeline.read(Decoder(),start,frames)))
        self.assertEqual(reader.calls,len(self.tracks))

    def test_whole_period_borrows_groove_storage_only_until_encoding(self):
        from dataclasses import replace
        from file_deck import RefillBuffers,CHUNK,CAPTURE_LAG
        from types import SimpleNamespace
        buffers=RefillBuffers()
        frames=RATE+CHUNK+CAPTURE_LAG
        class Reader(Decoder):
            def read(self,track,start,count,*,into):
                self.borrowed=into.obj
                return super().read(track,start,count,into=into)
        tracks=[replace(t,frames=RATE) for t in self.tracks]
        playlist=FileTimeline(tracks,'ALL','REVERSE')
        first=playlist.origin-1
        reader=Reader()
        status=SimpleNamespace(first=0,end=0)
        cache=(None,status,lambda:reader.calls<1)
        with self.assertRaises(DecodeCancelled):
            buffers.read(playlist,reader,first,first+frames,cache)
        self.assertEqual(reader.calls,1)
        program=buffers.read(playlist,reader,first,first+frames)
        self.assertIs(reader.borrowed,buffers.groove)
        self.assertEqual(reader.calls,4)
        buffers.groove[0]=buffers.groove[1]=0
        self.assertEqual(bytes(program),bytes(playlist.read(Decoder(),first,frames)))

    def test_cached_track_bounds_are_half_open_in_both_directions(self):
        for repeat in ('OFF','SINGLE','ALL'):
            for order in ('FORWARD','REVERSE','RANDOM'):
                p=FileTimeline(self.tracks,repeat,order,97,1)
                first=p.origin
                for direction in (1,-1):
                    for step in range(72):
                        pos=max(0,first+direction*step*.25)
                        cycle=0 if repeat=='OFF' else int(pos)//p.logical_frames*p.logical_frames
                        start=cycle
                        for index in ([1] if repeat=='SINGLE' else range(len(p.tracks))):
                            end=start+p.tracks[index].frames
                            if pos<end or end==p.frames:break
                            start=end
                        self.assertEqual(p.instance(pos),(index,start,end,end<p.frames))
                        if start<=pos<end:self.assertIs(p.instance(start),p.instance(end-.25))
                        self.assertEqual(p.track_at(pos),index)

    def test_queued_single_does_not_inherit_the_previous_track_interval(self):
        source=FileTimeline([self.tracks[0],self.tracks[0]],'SINGLE')
        old=source.instance(source.origin)
        next_loop=source.for_single(1,capacity=RATE*16)
        self.assertEqual(next_loop.origin,source.origin)
        self.assertEqual(next_loop.instance(source.origin),(1,*old[1:]))
        self.assertIs(source.instance(source.origin),old)

    def test_single_queue_reuses_order_and_rebuilds_only_loop_coordinates(self):
        from unittest.mock import patch
        tracks=(*self.tracks,self.tracks[0])
        for order in ('FORWARD','REVERSE','RANDOM'):
            old=FileTimeline(tracks,'SINGLE',order,78,0)
            original=old.boundary_layout
            for i,identity_index in enumerate(old.indices):
                self.assertEqual(old.position_for_identity(identity_index),i)
                expected=FileTimeline(tracks,'SINGLE',order,78,i,capacity=RATE*3600)
                with patch('file_timeline.ordered_indices',side_effect=AssertionError('reordered')):
                    queued=old.for_single(i,capacity=RATE*3600)
                for key in ('tracks','paths','names','indices','canonical','positions'):
                    self.assertIs(getattr(queued,key),getattr(old,key))
                for key in ('boundary_layout','frames','origin','logical_frames','starts','single'):
                    self.assertEqual(getattr(queued,key),getattr(expected,key))
                self.assertIsNot(queued.unit,old.unit)
                self.assertEqual(queued.unit.tracks,expected.unit.tracks)
                self.assertEqual(old.boundary_layout,original)
                self.assertEqual(old.single,0)
            for i in (-1,4,True):
                with self.assertRaises(DecodeError):old.for_single(i,capacity=RATE)
            self.assertEqual(old.position_for_identity(99),0)

    def test_repeat_changes_reuse_order_and_reset_interval_without_touching_playback(self):
        from unittest.mock import patch
        from file_timeline import ORDERS,REPEATS
        tracks=(*self.tracks,self.tracks[0])
        for order in ORDERS:
            for source in REPEATS:
                old=FileTimeline(tracks,source,order,99,1)
                span=old.instance(old.origin)
                for target in REPEATS:
                    single=2 if target=='SINGLE' else 0
                    expected=FileTimeline(tracks,target,order,99,single,capacity=RATE*3600)
                    with patch('file_timeline.ordered_indices',side_effect=AssertionError('reordered')):
                        new=old.for_repeat(target,single,capacity=RATE*3600)
                    self.assertIsNot(old,new)
                    for key in ('canonical','tracks','names','paths','positions','indices'):
                        self.assertIs(getattr(new,key),getattr(old,key))
                    self.assertEqual(new.unit is old.unit,'SINGLE' not in (source,target))
                    for key in ('frames','origin','logical_frames','starts','single','boundary_layout'):
                        self.assertEqual(getattr(new,key),getattr(expected,key))
                    for pos in (0,old.origin,new.origin,new.origin+1,new.frames-1):
                        self.assertEqual(new.instance(pos),expected.instance(pos))
                    self.assertIs(old.instance(old.origin),span)
                    self.assertEqual(old.repeat,source)
        with self.assertRaises(DecodeError):old.for_repeat('unknown',capacity=RATE)

    def test_failed_boundary_allocation_discards_the_native_stage_once(self):
        from unittest.mock import Mock
        from file_deck import NativeFileSource
        src=NativeFileSource.__new__(NativeFileSource)
        src.capacity=RATE;src.lib=Mock()
        src.lib.deck_file_stage.return_value=17
        for error in (MemoryError,DecodeError):
            src.lib.deck_file_discard.reset_mock()
            if error is MemoryError:src.lib.deck_file_stage_layout.side_effect=error
            else:
                src.lib.deck_file_stage_layout.side_effect=None
                src.lib.deck_file_stage_layout.return_value=0
            with self.assertRaises(error):src.stage(100,0,((0,),100))
            src.lib.deck_file_discard.assert_called_once_with(17)
        src.lib.deck_file_stage_layout.return_value=1
        src.lib.deck_file_discard.reset_mock()
        self.assertEqual(src.stage(100,0,((0,),100)),17)
        src.lib.deck_file_discard.assert_not_called()

    def test_empty_worker_sleeps_until_signalled_and_retries_failed_cleanup(self):
        from unittest.mock import Mock,patch
        from file_deck import FileDeck
        deck=FileDeck.__new__(FileDeck)
        deck.lock=threading.Lock();deck.stop=threading.Event()
        deck.playlist=deck.queue_job=deck.seek_request=None
        deck.retired=[10];deck.source=Mock();deck.decoder_factory=Mock()
        deck.source.queue_retired.side_effect=[11,MemoryError,12,None,None]
        released=[];waits=[]
        def release(handle):
            self.assertFalse(deck.lock.locked())
            released.append(handle)
        def wait(timeout):
            waits.append(timeout)
            if len(waits)==1:self.assertEqual(released,[10,11])
            elif len(waits)==2:
                # Cancellation hands the worker another retired window.
                deck.retired.append(13)
            else:deck.stop.set()
        deck.source.discard.side_effect=release
        deck.cache_event=Mock();deck.cache_event.wait.side_effect=wait
        with patch('file_deck._background_priority'):deck._cache_loop()
        self.assertEqual(waits,[.25,None,None])
        self.assertEqual(released,[10,11,12,13])
        deck.source.status.assert_not_called()
        deck.decoder_factory.return_value.cancel.assert_called_once()

    def test_fully_cached_worker_sleeps_except_during_pending_work(self):
        from unittest.mock import Mock,patch
        from file_deck import FileDeck,FileStatus
        deck=FileDeck.__new__(FileDeck)
        deck.lock=threading.Lock();deck.operation=threading.Lock();deck.stop=threading.Event()
        deck.playlist=FileTimeline(self.tracks)
        deck.queue_job=deck.seek_request=deck.prefetch=None
        deck.phase='READY';deck.desired=True;deck.retired=[]
        deck.source=Mock(capacity=100);deck.decoder_factory=Mock()
        status=FileStatus(mode=1,first=0,end=deck.playlist.frames)
        deck.source.status.return_value=status
        deck.source.queue_retired.side_effect=[None,MemoryError,None,None,None,None]
        waits=[]
        def wait(timeout=None):
            waits.append(timeout)
            if len(waits)==2:deck.phase='LOADING'
            if len(waits)==3:deck.phase='READY';deck.desired=False
            if len(waits)==4:
                status.mode=0;status.queued=42
                deck.queue_job=dict(id=42,ready=True)
            if len(waits)==5:deck.queue_job=None
            if len(waits)==6:deck.stop.set()
        deck.cache_event=Mock();deck.cache_event.wait.side_effect=wait
        with patch('file_deck._background_priority'):deck._cache_loop()
        self.assertEqual(waits,[None,.05,.05,.05,.05,None])
        deck.source.mode.assert_called_once_with(False)
        deck.decoder_factory.return_value.cancel.assert_called_once()

    def test_consumed_single_queue_before_tempo_read_or_cancel(self):
        from types import SimpleNamespace
        from file_deck import FileDeck,FileStatus
        for read_first in (True,False):
            with self.subTest(read_first=read_first):
                status=FileStatus(mode=1)
                def cancel(*args):status.queue_consumed=37
                deck=FileDeck.__new__(FileDeck)
                deck.lock=threading.Lock();deck.cache_event=threading.Event()
                deck.source=SimpleNamespace(status=lambda:status,queue_request=cancel)
                deck.playlist=FileTimeline(self.tracks,repeat='SINGLE')
                deck.policy=('SINGLE','FORWARD',0,0)
                target=FileTimeline(self.tracks,repeat='SINGLE',single=2)
                deck.queue_job=dict(id=37,index=2,timeline=target)
                if read_first:
                    status.queue_consumed=37
                    self.assertEqual(deck.tempo_track(),(True,self.tracks[2],True))
                else:
                    with deck.lock:deck._cancel_queue_locked()
                self.assertTrue(deck.cache_event.is_set())
                self.assertIs(deck.playlist,target)
                self.assertEqual(deck.policy[-1],2)
                self.assertIsNone(deck.queue_job)

    def test_requeue_uses_new_track_boundary_if_audio_switched_during_cancel(self):
        from types import SimpleNamespace
        from file_deck import FileDeck,FileStatus
        old=FileTimeline(self.tracks,repeat='SINGLE')
        new=FileTimeline(self.tracks,repeat='SINGLE',single=2)
        before=FileStatus(mode=1,position=old.origin,epoch=4)
        after=FileStatus(mode=1,position=new.origin+1,epoch=5,queue_consumed=37)
        requests=[]
        def request(boundary,ident):requests.append((boundary,ident))
        source=SimpleNamespace(status=lambda:after if requests else before,queue_request=request)
        deck=FileDeck.__new__(FileDeck)
        deck.__dict__.update(source=source,playlist=old,policy=('SINGLE','FORWARD',0,0),
            sequence=7,selected=2,queue_serial=37,queue_job=dict(id=37,index=2,timeline=new),
            lock=threading.Lock(),cache_event=threading.Event(),phase='READY')
        self.assertTrue(deck.confirm_selected('QUEUE NEXT'))
        self.assertEqual(requests,[(0,0),(new.origin+4,38)])
        self.assertIs(deck.queue_job['timeline'],new)
        self.assertEqual(deck.queue_job['epoch'],5)

    def test_busy_budget_follows_overlapping_jobs_without_diagnostic_snapshots(self):
        from types import SimpleNamespace
        from file_deck import FileDeck,FileStatus
        deck=FileDeck.__new__(FileDeck)
        deck.__dict__.update(source=SimpleNamespace(status=FileStatus),lock=threading.Lock(),
            work=dict(load=dict(phase='idle'),cache=dict(phase='idle')),diagnostics_enabled=False,
            playlist=None,queue_job=None,selected=0,request=None,phase='EMPTY',error='',desired=False,
            progress=(0,0),policy=('OFF','FORWARD',0,0))
        for load,phase,busy in ((True,'decode',True),(False,'encode',True),(True,'prepared',True),
                               (False,'publish',True),(False,'idle',False),(True,'error',False)):
            deck.loader=threading.current_thread() if load else None
            deck._work(phase)
            state=deck.snapshot()
            self.assertIs(state['worker_busy'],busy)
            self.assertNotIn('work',state)
        deck.diagnostics_enabled=True
        details=deck.snapshot()['work']
        self.assertEqual(details['load']['phase'],'error')
        deck._work('publish')
        self.assertEqual(details['load']['phase'],'error')

    def test_monitor_boundaries_match_ordered_timeline_instances(self):
        from monitor_marks import track_marks
        for order in ('FORWARD','REVERSE','RANDOM'):
            for repeat in ('OFF','ALL','SINGLE'):
                timeline=FileTimeline(self.tracks,order=order,repeat=repeat,seed=97,single=1)
                first=max(0,timeline.origin-7);last=min(timeline.frames,first+30)
                expected=[]
                for position in range(first,last+1):
                    if position==timeline.frames:expected.append((position,'END'))
                    elif timeline.instance(position)[1]==position:
                        expected.append((position,'LOOP' if repeat=='SINGLE' else 'T'+str(timeline.instance(position)[0]+1)))
                self.assertEqual(list(track_marks(timeline.boundary_layout,first,last,1000)),expected)
    def test_orders_retain_canonical_paths_and_shuffle_is_fixed(self):
        forward=FileTimeline(self.tracks);reverse=FileTimeline(self.tracks,order='REVERSE')
        self.assertEqual(reverse.indices,(2,1,0));self.assertEqual(forward.paths,reverse.paths)
        a=FileTimeline(self.tracks,order='RANDOM',seed=991);b=FileTimeline(self.tracks,order='RANDOM',seed=991)
        self.assertEqual(a.indices,b.indices);self.assertEqual(sorted(a.indices),[0,1,2])
        self.assertEqual(list(reverse.read(Decoder(),0,5)),[300,301,302,303,304,305,306,307,200,201])
    def test_all_repeat_has_no_inserted_samples_in_either_direction(self):
        p=FileTimeline(self.tracks,repeat='ALL');d=Decoder()
        unit=[100,101,102,103,104,105,200,201,202,203,300,301,302,303,304,305,306,307]
        for offset in (-19,-3,0,2,7,9,21):
            start=p.origin+offset
            expected=[unit[(start*2+i)%len(unit)] for i in range(80)]
            self.assertEqual(list(p.read(d,start,40)),expected)
        self.assertGreaterEqual(p.origin,RATE*3600);self.assertLess(p.origin,RATE*3600+p.unit.frames)
        self.assertLessEqual(p.frames,MAX_TIMELINE);self.assertEqual(p.origin%9,0)
        self.assertEqual(d.calls,3)  # one bounded memo, not one decode per loop
        self.assertEqual(p.instance(p.origin+3),(1,p.origin+3,p.origin+5,True))
        self.assertEqual(p.instance(p.origin-1),(2,p.origin-4,p.origin,True))
    def test_short_repeat_reads_own_their_samples_at_every_phase(self):
        for length in (1,2,7,30):
            t=self.tracks[0]
            track=Track(t.path,RATE,length,2,length,t.fingerprint)
            p=FileTimeline((track,),repeat='SINGLE')
            d=Decoder()
            for phase in range(length):
                for size in (1,length-phase,length,length+1,2*length,3*length+1):
                    result=p.read(d,p.origin+phase,size)
                    self.assertEqual(list(result),[100+(phase*2+i)%(length*2) for i in range(2*size)])
                    result[0]=-1
                    result.append(-1)
            self.assertEqual(d.calls,1)
    def test_full_period_decode_is_local_to_one_window(self):
        from file_timeline import MEMO_FRAMES
        from playlist import MAX_READ
        t=self.tracks[0];length=MEMO_FRAMES+1
        track=Track(t.path,RATE,length,2,length,t.fingerprint)
        unit=Decoder().read(track,0,length)
        for policy,tracks,order in (('SINGLE',(track,),'FORWARD'),('ALL',(track,self.tracks[1]),'REVERSE')):
            p=FileTimeline(tracks,repeat=policy,order=order)
            period=unit if policy=='SINGLE' else array('f',[200,201,202,203])+unit
            n=p.unit.frames
            expected=period*5
            d=Decoder()
            for phase,count in ((0,n+1),(1,n),(-1,MAX_READ),(n//2,2*n+3)):
                offset=(phase%n)*2
                before=d.calls
                result=p.read(d,p.origin+phase,count)
                self.assertEqual(d.calls-before,len(tracks))
                self.assertEqual(result.tobytes(),expected[offset:offset+count*2].tobytes())
                result.append(-1)
                self.assertFalse(hasattr(d,'_cutglass_repeat_unit'))
    def test_full_period_rechecks_changes_before_reuse(self):
        from file_timeline import MEMO_FRAMES
        t=self.tracks[0];n=MEMO_FRAMES+1
        track=Track(t.path,RATE,n,2,n,t.fingerprint)
        p=FileTimeline((track,),repeat='SINGLE')
        class Changing(Decoder):
            def read(self,track,start,count):
                samples=super().read(track,start,count)
                if self.calls==1:self.cancelled.set()
                else:track.path.write_bytes(b'changed source')
                return samples
        d=Changing()
        with self.assertRaises(DecodeCancelled):p.read(d,p.origin-1,n+1)
        d.cancelled.clear()
        with self.assertRaisesRegex(DecodeError,'changed'):p.read(d,p.origin-1,n+1)
    def test_partial_wrap_reads_only_requested_ends(self):
        from file_timeline import MEMO_FRAMES
        t=self.tracks[0];n=MEMO_FRAMES+20
        track=Track(t.path,RATE,n,2,n,t.fingerprint)
        p=FileTimeline((track,),repeat='SINGLE')
        d=Decoder()
        samples=p.read(d,p.origin-2,5)
        self.assertEqual(d.calls,2)
        self.assertEqual(samples,d.read(track,n-2,2)+d.read(track,0,3))
    def test_single_track_changes_require_explicit_replacement(self):
        p=FileTimeline(self.tracks,repeat='SINGLE',single=1);d=Decoder()
        self.assertEqual(list(p.read(d,p.origin-1,5)),[202,203,200,201,202,203,200,201,202,203])
        self.assertEqual(p.track_at(p.origin+13),1);self.assertIsNone(p.seek_position(0,p.origin))
        self.assertEqual(p.seek_position(1,p.origin+3),p.origin+2)
        previous=FileTimeline(self.tracks);target,new=FileTimeline(self.tracks,order='REVERSE').remap(previous,3.5)
        self.assertEqual((target,new),(1,4.5))
    def test_retained_repeat_checks_only_the_requested_files_across_wrap(self):
        d=Decoder()
        self.tracks[1].path.write_bytes(b'changed source')
        for order in ('FORWARD','REVERSE','RANDOM'):
            for repeat in ('ALL','SINGLE'):
                for single in range(3):
                    p=FileTimeline(self.tracks,order=order,repeat=repeat,seed=97,single=single)
                    for start in range(p.origin-5,p.origin+6):
                        for end in range(start+1,start+11):
                            if any(p.tracks[p.track_at(i)]==self.tracks[1] for i in range(start,end)):
                                with self.assertRaises(DecodeError):p.check_retained(d,start,end)
                            else:p.check_retained(d,start,end)
        d.cancelled.set()
        for length in (1,10):
            with self.assertRaises(DecodeCancelled):p.check_retained(d,p.origin,p.origin+length)

    def test_cancel_during_stat_stops_before_next_file_or_reuse(self):
        from unittest.mock import patch
        from file_deck import RefillBuffers
        timeline=FileTimeline(self.tracks,repeat='ALL')
        start=timeline.origin
        for length in (1,timeline.logical_frames-1,timeline.logical_frames,None):
            for superseded in (False,True):
                reader=Decoder()
                checked=[]
                def current():return not (superseded and checked)
                def inspect(path):
                    checked.append(path)
                    if not superseded:reader.cancelled.set()
                    return identity(path)
                with patch('file_timeline.identity',inspect),self.assertRaises(DecodeCancelled):
                    if length is None:
                        buffers=RefillBuffers(stage_current=current)
                        buffers.read(timeline,reader,start,start+buffers.frames)
                    else:timeline.check_retained(reader,start,start+length,current)
                self.assertEqual(checked,[self.tracks[0].path])
                self.assertEqual(reader.calls,0)

    def test_short_loop_memo_rejects_replaced_request_or_changed_prefix(self):
        from file_deck import RefillBuffers
        timeline=FileTimeline(self.tracks,repeat='ALL')
        start=timeline.origin
        reader=Decoder()
        buffers=RefillBuffers(stage_current=lambda:reader.calls==0)
        with self.assertRaises(DecodeCancelled):
            buffers.read(timeline,reader,start,start+buffers.frames)
        self.assertEqual(reader.calls,1)
        self.assertFalse(hasattr(reader,'_cutglass_repeat_unit'))
        class Changing(Decoder):
            def read(inner,track,offset,count):
                data=super().read(track,offset,count)
                if track is self.tracks[-1]:self.tracks[0].path.write_bytes(b'changed earlier track')
                return data
        reader=Changing()
        with self.assertRaisesRegex(DecodeError,'changed'):timeline.read(reader,start,1)
        self.assertFalse(hasattr(reader,'_cutglass_repeat_unit'))

    def test_memo_still_detects_mutation_and_cancellation(self):
        p=FileTimeline(self.tracks,repeat='ALL');d=Decoder();p.read(d,p.origin,10)
        d.cancelled.set()
        with self.assertRaises(DecodeCancelled):p.read(d,p.origin,10)
        d.cancelled.clear();self.tracks[0].path.write_bytes(b'changed source')
        with self.assertRaises(DecodeError):p.read(d,p.origin,10)
    def test_bounds_and_one_frame_record(self):
        p=FileTimeline(self.tracks,repeat='ALL');d=Decoder()
        for start,count in ((-1,1),(0,-1),(0,RATE*8+1),(p.frames,1),(True,1)):
            with self.assertRaises(DecodeError):p.read(d,start,count)
        self.assertEqual(list(p.read(d,p.frames,0)),[])
        track=self.tracks[0];one=Track(track.path,48000,1,2,1,track.fingerprint)
        self.assertEqual(FileTimeline((one,)).initial_position(),0)
    def test_settings_choices_are_discrete_and_remain_settings_only(self):
        from controls import Controls
        from test_controls import Audio
        actions=[];c=Controls(Audio(),actions.append);c.change_view(2);c.settings_level='EDIT';c.focus='playback_policy'
        c.turn('OP',-4,10);self.assertEqual(c.repeat,'ALL');self.assertEqual(actions[-1],'playlist_policy')
        c.focus='playback_policy';c.turn('OP',-4,11);self.assertEqual(c.order,'RANDOM');seed=c.shuffle_seed
        c.restore(dict(repeat='SINGLE',order='RANDOM',shuffle_seed=seed))
        self.assertEqual((c.repeat,c.order,c.shuffle_seed),('SINGLE','RANDOM',seed))
        c.change_view(0);c.focus='playback_policy';actions.clear();c.shift=True;c.turn('OP',-1,12)
        self.assertEqual(c.repeat,'SINGLE');self.assertEqual(actions,['input_manual'])

if __name__=='__main__':unittest.main()
