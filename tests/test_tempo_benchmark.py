# SPDX-License-Identifier: MIT
"""A model replay must preserve asynchronous LIVE source time."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('tempo_benchmark',Path(__file__).resolve().parents[1]/'tools/benchmark-tempo.py')
benchmark=importlib.util.module_from_spec(spec);spec.loader.exec_module(benchmark)


class Tests(unittest.TestCase):
    def test_live_model_replay_paces_chunks_and_updates_capture_cursor(self):
        clock=[0.];observed=[];waits=[]
        class Analysis:
            def __init__(self,*args,**kwargs):self.model=object();self.cursor=[0];self.live=False;self.epoch=(0,0)
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def push(self,data):pass
            def result(self):
                observed.append((self.live,self.cursor[0],clock[0]))
                return dict(bpm=None,confidence=0.,ambiguity=0.,context_seconds=clock[0],candidates=[])
        class Decode:
            def probe(self,path):return SimpleNamespace(frames=benchmark.RATE*3//2)
            def read(self,*args):return ()
        def sleep(seconds):waits.append(seconds);clock[0]+=seconds
        with patch.object(benchmark,'Analyzer',Analysis),patch.object(benchmark.time,'monotonic',side_effect=lambda:clock[0]),patch.object(benchmark.time,'sleep',side_effect=sleep):
            result=benchmark.analyze(None,Decode(),dict(path='unused',id='fixture',split='held-out',bpm=120),live=True)
        self.assertEqual(waits,[.5,.5,.5])
        self.assertEqual(observed,[(True,benchmark.RATE//2,.5),(True,benchmark.RATE,1.),(True,benchmark.RATE*3//2,1.5)])
        self.assertTrue(result['replay_paced']);self.assertEqual(result['wall_seconds'],1.5)


if __name__=='__main__':unittest.main()
