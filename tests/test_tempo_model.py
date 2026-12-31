# SPDX-License-Identifier: MIT
"""Model timing, bounded work and cancellation; no learned weights needed."""
from array import array
import math
import random
from pathlib import Path
import struct
import sys
import threading
from types import SimpleNamespace
import time
import unittest
from unittest.mock import patch,MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from tempo_model import FRAMES,ModelPool,ModelSlot,Pending,beat_timing,refine


def curve(bpm,plateau=1):
    data=[-8.]*800;period=3000/bpm
    for k in range(math.ceil(800/period)):
        at=round(11+k*period)
        for i in range(at,min(800,at+plateau)):
            if i>=0:data[i]=8.
    return data


class Tests(unittest.TestCase):
    def test_budget_prioritizes_audio_input_cache_and_display_and_expires(self):
        from tempo_model import AnalysisBudget
        budget=AnalysisBudget(2)
        with patch('tempo_model.time.monotonic') as clock:
            clock.return_value=1.
            self.assertFalse(budget.available())
            budget.frame(1.,.017,.010,False,False,0)
            self.assertTrue(budget.available())
            for i,args in enumerate(((.021,.01,False,False),(.017,.016,False,False),
                                     (.017,.012,True,False),(.017,.012,False,True)),2):
                clock.return_value=i
                budget.frame(i,*args,0)
                self.assertFalse(budget.available())
                budget.frame(i+.01,.017,.01,False,False,0)
                clock.return_value=i+.01
                self.assertFalse(budget.available())
                budget.frame(i+.7,.017,.01,False,False,0)
                clock.return_value=i+.7
                self.assertTrue(budget.available())
            budget.frame(6.,.017,.01,False,False,1)
            budget.frame(14.,.017,.01,False,False,1)
            clock.return_value=14.
            self.assertFalse(budget.available())
            budget.frame(16.,.017,.01,False,False,1)
            clock.return_value=16.
            self.assertTrue(budget.available())
            clock.return_value=17.
            self.assertFalse(budget.available())

    def test_loading_keeps_longer_late_frame_hold(self):
        from tempo_model import AnalysisBudget
        budget=AnalysisBudget(2)
        budget.frame(1.,.026,.018,False,True,0)
        self.assertEqual(budget.reason,'late frame')
        with patch('tempo_model.time.monotonic') as clock:
            for now,ready in ((1.36,False),(1.499,False),(1.5,True)):
                budget.frame(now,.017,.01,False,False,0)
                clock.return_value=now
                self.assertEqual(budget.available(),ready)
                self.assertEqual(budget.preview_available(),ready)

    def test_file_wait_excludes_deferrals_and_checks_source_ownership(self):
        budget=MagicMock()
        budget.available.return_value=False
        future=Pending()
        with patch.object(future.ready,'wait',side_effect=[False,False]),patch('tempo_model.time.monotonic',side_effect=[0.,80.]):
            with self.assertRaisesRegex(RuntimeError,'source changed'):
                future.result(1,budget=budget,cancelled=MagicMock(side_effect=[False,False,True]))
        budget.available.return_value=True
        with patch.object(future.ready,'wait',return_value=False),patch('tempo_model.time.monotonic',side_effect=[0.,2.]):
            with self.assertRaisesRegex(RuntimeError,'timed out'):future.result(1,budget=budget)

    def test_running_model_yields_and_resumes_even_on_shutdown(self):
        import signal
        for shutdown in (True,False):
            gate=threading.Event()
            budget=MagicMock(diagnostics_enabled=True)
            budget.available=gate.is_set
            pool=ModelPool([],budget=budget,autostart=False)
            child=MagicMock()
            stopped=threading.Event()
            child.send_signal.side_effect=lambda sig:stopped.set()
            worker=threading.Thread(target=pool.yield_to_playback,args=(child,),daemon=True)
            worker.start()
            try:
                self.assertTrue(stopped.wait(1))
                child.send_signal.assert_called_once_with(signal.SIGSTOP)
            finally:
                if shutdown:pool.close()
                else:gate.set()
                worker.join(1)
            self.assertFalse(worker.is_alive())
            self.assertEqual(child.send_signal.call_args.args,(signal.SIGCONT,))
            self.assertFalse(pool.status()['paused'])
            self.assertEqual(pool.status()['pauses'],1)

    def test_closed_budget_starts_no_process_and_close_cancels(self):
        from tempo_model import AnalysisBudget
        pool=ModelPool([],budget=AnalysisBudget(2))
        with patch('tempo_model.subprocess.Popen') as launch:
            try:
                future=pool.submit(object(),bytes(FRAMES*8))
                self.assertFalse(future.ready.wait(.12))
            finally:pool.close()
            launch.assert_not_called()
            self.assertTrue(future.ready.is_set())

    def test_model_affinity_respects_allowed_cpus_inheritance_and_opt_out(self):
        for allowed,disabled,target in (({3,5,7,9},False,{3}),({5},False,None),({0,1,2,3},True,None)):
            with self.subTest(allowed=allowed,disabled=disabled):
                process=MagicMock(pid=321);pool=ModelPool([],autostart=False)
                with patch('tempo_model.subprocess.Popen',return_value=process),patch.object(pool,'read',return_value=struct.pack('=I',0x43544d31)),patch('tempo_model.os.setpriority',side_effect=PermissionError,create=True),patch('tempo_model.os.sched_getaffinity',return_value=allowed,create=True),patch('tempo_model.os.sched_setaffinity',create=True) as pin,patch.dict('tempo_model.os.environ',{'GR2_CPU_SEPARATION':'0' if disabled else '1'}):
                    pool.open()
                    if target is None:pin.assert_not_called()
                    else:pin.assert_called_once_with(321,target)
    def test_quarter_note_timing_includes_fast_and_slow_music(self):
        for bpm in (40,60,74,90,128,148,170,208,239):
            with self.subTest(bpm=bpm):
                value,quality=beat_timing(curve(bpm))
                self.assertIsNotNone(value);self.assertLess(abs(value-bpm),max(.6,bpm*.005));self.assertGreater(quality,.8)
    def test_timing_with_missing_and_inserted_predictions(self):
        # Synthetic 50 Hz logits, independent of the model and native DSP.
        for mode, minimum, max_wrong in (
            ('clean',201,0), ('miss',175,5), ('extra',190,7),
            ('mixed',110,8), ('random',0,0), ('drift',201,0)
        ):
            correct = wrong = 0
            for bpm in range(40,241):
                rng = random.Random(bpm)
                data = [-8.]*800
                period = 3000/bpm
                if mode == 'random':
                    for i in rng.sample(range(800),32):
                        data[i] = 8.
                else:
                    t = 11
                    while t < 793:
                        if mode not in ('miss','mixed') or rng.random() > .18:
                            data[round(t)] = 8.
                        if (mode in ('extra','mixed') and rng.random() < .18
                                and t+period*.5 < 799):
                            data[round(t+period*.5)] = 6.
                        t += period*(1+rng.uniform(-.05,.05) if mode == 'drift' else 1)
                value, _ = beat_timing(data)
                if value is not None:
                    if mode != 'random' and abs(value/bpm-1) < .04:
                        correct += 1
                    else:
                        wrong += 1
            self.assertGreaterEqual(correct,minimum,mode)
            self.assertLessEqual(wrong,max_wrong,mode)

    def test_grid_recovers_native_candidate_despite_prediction_gaps(self):
        data = curve(120)
        for i in range(86,794,100):
            data[i] = -8.
        timing = beat_timing(data)
        self.assertAlmostEqual(timing[0],120)
        native = dict(bpm=60,confidence=.5,candidates=[(60,.5,1.),(120,.6,.8)])
        self.assertEqual(refine(native,timing,0)['bpm'],120)
        self.assertIsNone(refine(native,timing,41)['bpm'])

    def test_local_maximum_plateaus_are_one_beat(self):
        for width in (2,3,4):
            value,quality=beat_timing(curve(90,width));self.assertLess(abs(value-90),.5);self.assertGreater(quality,.8)
    def test_nonrhythmic_nonfinite_and_insufficient_predictions_are_unknown(self):
        for data in ([0.]*800,[-3.]*800,[math.nan]*800,[math.inf]*800,[0.]*799,[-3.]*700+[3.]*100):
            self.assertEqual(beat_timing(data),(None,0.))
    def test_cancellation_cannot_be_overwritten_by_late_completion(self):
        future=Pending();future.finish();future.finish((90,.9))
        with self.assertRaises(RuntimeError):future.result(0)
    def test_queue_is_bounded_replaces_owner_and_prioritizes_live(self):
        pool=ModelPool([],autostart=False);pcm=bytes(FRAMES*8);owners=[object()for _ in range(5)]
        try:
            old=pool.submit(owners[0],pcm);pool.submit(owners[1],pcm)
            pool.submit(owners[2],pcm,live=True);pool.submit(owners[3],pcm)
            self.assertIsNone(pool.submit(owners[4],pcm))
            replacement=pool.submit(owners[0],pcm)
            with self.assertRaises(RuntimeError):old.result(0)
            owner,_,_=pool.pop();self.assertIs(owner,owners[2])
            pool.cancel(owners[0])
            with self.assertRaises(RuntimeError):replacement.result(0)
        finally:pool.close()
    def test_worker_protocol_and_one_process_reuse(self):
        command=[sys.executable,'-u','-c',
            'import sys,struct;from array import array;'
            'sys.stdout.buffer.write(struct.pack("=I",0x43544d31));sys.stdout.buffer.flush();'
            '\nwhile True:\n h=sys.stdin.buffer.read(4)\n if not h:break\n'
            ' n=struct.unpack("=I",h)[0]*8\n data=sys.stdin.buffer.read(n)\n'
            ' if len(data)!=n:break\n'
            ' out=array("f",[-8.]*800)\n'
            ' for i in range(10,800,25):out[i]=8.\n'
            ' sys.stdout.buffer.write(out.tobytes());sys.stdout.buffer.flush()']
        budget=MagicMock(display_cpu=None,diagnostics_enabled=True)
        budget.available.return_value=True
        pool=ModelPool(command,budget=budget)
        try:
            for _ in range(2):
                value,q=pool.submit(object(),bytes(FRAMES*8)).result(5)
                self.assertEqual(value,120);self.assertGreater(q,.9)
                if _==0:pid=pool.process.pid
                else:self.assertEqual(pool.process.pid,pid)
            budget.diagnostics_enabled=False
            self.assertEqual(pool.submit(object(),bytes(FRAMES*8)).result(5)[0],120)
            self.assertEqual(pool.status()['completed_requests'],2)
            self.assertEqual(pool.status()['failed_requests'],0)
            self.assertTrue(pool.status()['ready'])
        finally:pool.close()
        self.assertFalse(pool.thread.is_alive())
    def test_completed_transfer_releases_snapshot_before_idle_wait(self):
        import weakref
        released=threading.Event()
        child=[sys.executable,'-u','-c',
            'import sys,struct;sys.stdout.buffer.write(struct.pack("=I",0x43544d31));'
            'n=struct.unpack("=I",sys.stdin.buffer.read(4))[0];'
            'assert len(sys.stdin.buffer.read(n*8))==n*8;sys.stdout.buffer.write(bytes(3200))']
        pool=ModelPool(child)
        try:
            view=memoryview(bytes(FRAMES*8))
            observer=weakref.ref(view,lambda _:released.set())
            job=pool.submit(object(),view)
            del view
            self.assertEqual(job.result(5),(None,0.))
            self.assertTrue(released.wait(1))
            self.assertIsNone(observer())
        finally:pool.close()

    def test_retired_request_frees_worker_for_next_source(self):
        import tempfile
        # The first child stalls either before accepting its full snapshot
        # or before returning logits. Its replacement serves the new source.
        script="""
from pathlib import Path
import struct,sys,time
flag=Path(sys.argv[1])
def send(data):
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()
send(struct.pack('=I',0x43544d31))
count=struct.unpack('=I',sys.stdin.buffer.read(4))[0]*8
stall=not flag.exists()
if not stall or sys.argv[2]=='response':
    data=sys.stdin.buffer.read(count)
    assert len(data)==count
if stall:
    flag.touch()
    time.sleep(30)
else:
    send(bytes(800*4))
"""
        for phase in ('snapshot','response','paused'):
            with self.subTest(phase=phase),tempfile.TemporaryDirectory() as directory:
                marker=Path(directory)/'started'
                gate=threading.Event();gate.set()
                budget=MagicMock(display_cpu=None,diagnostics_enabled=True)
                budget.available=gate.is_set
                pool=ModelPool([sys.executable,'-u','-c',script,str(marker),phase],budget=budget)
                owner=object()
                def wait_for(predicate):
                    until=time.monotonic()+3
                    while not predicate() and time.monotonic()<until:time.sleep(.01)
                    self.assertTrue(predicate())
                try:
                    stale=pool.submit(owner,bytes(FRAMES*8))
                    wait_for(marker.exists)
                    if phase=='paused':
                        gate.clear()
                        wait_for(lambda:pool.status()['paused'])
                    next_job=pool.submit(object(),bytes(FRAMES*8),live=True)
                    pool.cancel(owner)
                    with self.assertRaises(RuntimeError):stale.result(0)
                    if phase=='paused':
                        wait_for(lambda:not pool.status()['active_request'])
                        self.assertFalse(next_job.ready.is_set())
                        gate.set()
                    self.assertEqual(next_job.result(5),(None,0.))
                    self.assertEqual(pool.status()['completed_requests'],1)
                    self.assertEqual(pool.status()['failed_requests'],0)
                finally:pool.close()
                self.assertFalse(pool.thread.is_alive())

    def test_close_interrupts_backend_that_does_not_read_snapshot(self):
        command=[sys.executable,'-u','-c','import sys,struct,time;sys.stdout.buffer.write(struct.pack("=I",0x43544d31));sys.stdout.buffer.flush();time.sleep(30)']
        pool=ModelPool(command);future=pool.submit(object(),bytes(FRAMES*8))
        try:
            deadline=time.monotonic()+3
            while pool.process is None and time.monotonic()<deadline:threading.Event().wait(.01)
            start=time.monotonic();pool.close();self.assertLess(time.monotonic()-start,3)
            with self.assertRaises(RuntimeError):future.result(0)
            self.assertFalse(pool.thread.is_alive())
        finally:pool.close()
    def test_direct_pulse_is_preserved_and_stale_model_needs_current_support(self):
        native=dict(bpm=180,confidence=.8,candidates=[(180,.8,2.),(90,.6,1.)],direct_pulse=True)
        self.assertIs(refine(native,(90,.9),0),native)
        native['direct_pulse']=False;result=refine(native,(90,.9),10)
        self.assertEqual(result['bpm'],90);self.assertEqual(len(result['candidates']),2)
        unrelated=dict(bpm=120,confidence=.8,candidates=[(120,.8,2.)])
        self.assertIsNone(refine(unrelated,(90,.9),10)['bpm'])
        self.assertIsNone(refine(native,(None,0),0)['bpm'])
        self.assertIsNone(refine(native,(90,.9),41)['bpm'])
    def test_model_may_resolve_recent_missing_quarter_only_with_related_source_pulse(self):
        native=dict(bpm=85,confidence=.8,candidates=[(85,.8,2.)])
        self.assertEqual(refine(native,(170,.9),0)['bpm'],170)
        self.assertIsNone(refine(native,(170,.9),9)['bpm'])
    def test_strong_native_grid_needs_bass_support_to_override_model_level(self):
        native=dict(bpm=60,confidence=.8,ambiguity=.1,bass_support=1.,candidates=[(60,.8,4.),(120,.7,.5)])
        kept=refine(native,(120,.99),0);self.assertEqual(kept['bpm'],60);self.assertLess(kept['candidates'][0][2],4.)
        native['candidates'][1]=(120,.9,.5)
        self.assertEqual(refine(native,(120,.99),0)['bpm'],120)
        expired=refine(native,(120,.99),41)
        self.assertEqual(expired['bpm'],60);self.assertEqual(expired['model_quality'],0.)
        native['candidates'][1]=(120,.7,.5)
        native['bass_support']=.2
        self.assertEqual(refine(native,(120,.99),0)['bpm'],120)
    def test_confirmed_live_grid_skips_snapshot_only_while_unambiguous(self):
        pool=ModelPool([],autostart=False)
        beat=SimpleNamespace(occupancy=1.,alignment=.99)
        native=dict(bpm=90,confidence=.8,ambiguity=.1,bass_support=.95,context_seconds=16,
                    candidates=[(90,.8,2.),(180,.4,.2)],live_window=SimpleNamespace(drums={90:beat}))
        try:
            for field in ('occupancy','alignment','bass_support','confidence','ambiguity'):
                slot=ModelSlot(pool);snapshot=MagicMock(return_value=bytes(FRAMES*8))
                result=slot.result(native,FRAMES,'live',snapshot,live=True)
                self.assertEqual(result['bpm'],90)
                snapshot.assert_not_called()
                if field in ('occupancy','alignment'):
                    changed=SimpleNamespace(**{**vars(beat),field:.5})
                    uncertain=dict(native,live_window=SimpleNamespace(drums={90:changed}))
                else:uncertain=dict(native,**{field:.5})
                slot.result(uncertain,FRAMES+24000,'live',snapshot,live=True)
                snapshot.assert_called_once_with()
                self.assertIsNotNone(slot.future)
                slot.close()
            # FILE admission remains independent of the LIVE-only shortcut.
            with self.assertRaises(MemoryError):
                ModelSlot(pool).result(native,FRAMES,'file',MagicMock(side_effect=MemoryError))
        finally:pool.close()

    def test_live_snapshot_failure_keeps_spectral_data_and_spaces_retries(self):
        pool=ModelPool([],autostart=False)
        native=dict(bpm=180,confidence=.8,context_seconds=16,candidates=[(180,.8,2.),(90,.6,1.)])
        try:
            for error in (MemoryError,OSError):
                slot=ModelSlot(pool);snapshot=MagicMock(side_effect=error)
                with patch('tempo_model.time.monotonic',return_value=10) as clock:
                    for tick in range(10):
                        clock.return_value=10+tick*.5
                        result=slot.result(native,FRAMES+tick*24000,'live',snapshot,live=True)
                        self.assertEqual(result['bpm'],180)
                        self.assertLess(result['confidence'],.45)
                        self.assertFalse(slot.future)
                    snapshot.assert_called_once_with()
                    clock.return_value=15
                    slot.result(native,FRAMES+240000,'live',lambda:bytes(FRAMES*8),live=True)
                    self.assertIsNotNone(slot.future)
                    slot.close()
                    with self.assertRaises(error):
                        ModelSlot(pool).result(native,FRAMES,'file',snapshot)
        finally:pool.close()

    def test_epoch_invalidates_pending_and_completed_model_results(self):
        pool=ModelPool([],autostart=False);slot=ModelSlot(pool)
        native=dict(bpm=180,confidence=.8,context_seconds=16,candidates=[(180,.8,2.),(90,.6,1.)])
        try:
            slot.result(native,FRAMES,'first',lambda:bytes(FRAMES*8),live=True);old=slot.future
            provisional=slot.result(native,FRAMES,'first',lambda:None,live=True)
            self.assertLess(provisional['confidence'],.45)
            self.assertTrue(all(q<.45 for _,q,_ in provisional['candidates']))
            slot.result(native,FRAMES,'second',lambda:bytes(FRAMES*8),live=True)
            old.finish((90,.9));self.assertIsNone(slot.latest)
            slot.future.finish((90,.9));result=slot.result(native,FRAMES+24000,'second',lambda:None,live=True)
            self.assertEqual(result['bpm'],90)
            slot.reset('third');self.assertIsNone(slot.latest)
        finally:pool.close()
    def test_nonrhythmic_source_cancels_stale_work_without_new_inference(self):
        pool=ModelPool([],autostart=False);slot=ModelSlot(pool)
        native=dict(bpm=90,confidence=.8,context_seconds=16,candidates=[(90,.8,2.)])
        try:
            slot.result(native,FRAMES,'source',lambda:bytes(FRAMES*8),live=True);old=slot.future
            silent=dict(bpm=None,confidence=0.,context_seconds=16,candidates=[])
            result=slot.result(silent,FRAMES+24000,'source',lambda:self.fail('Unexpected inference snapshot'),live=True)
            self.assertIsNone(result['bpm']);self.assertIsNone(slot.future);self.assertIsNone(slot.latest)
            self.assertFalse(pool.pending)
            with self.assertRaises(RuntimeError):old.result(0)
        finally:pool.close()


if __name__=='__main__':unittest.main()
