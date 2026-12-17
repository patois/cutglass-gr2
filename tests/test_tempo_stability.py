# SPDX-License-Identifier: MIT
"""Known-clock percussion features, independent of the display/tracker model."""
from pathlib import Path
import math,random,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from tempo import estimate
from tempo_lock import TempoLock

def percussion(bpm,seconds=28):
    rng=random.Random(137);count=round(seconds*100);data=[rng.random()*.018 for _ in range(count)]
    beat=6000/bpm;number=0
    while number*beat<count:
        position=number*beat+rng.uniform(-.35,.35)
        amplitude=(1. if number%4==0 else .8) if number%19!=11 else .12
        for offset,amp,width in ((0,amplitude,.65),(beat/2,.22,.45)):
            center=position+offset
            for i in range(max(0,int(center)-3),min(count,int(center)+4)):
                data[i]+=amp*math.exp(-.5*((i-center)/width)**2)
        number+=1
    return data

class Tests(unittest.TestCase):
    def test_known_tempo_drum_patterns_acquire_and_remain_stable(self):
        for bpm in (112,128,140,160):
            with self.subTest(bpm=bpm):
                data=percussion(bpm);tracker=TempoLock();locked=[]
                for end in range(800,len(data)+1,100):
                    value,confidence=estimate(data[end-800:end]);result,_=tracker.update(value,confidence,end/100,'usb')
                    if tracker.locked:locked.append(result)
                self.assertTrue(tracker.locked)
                self.assertLess(abs(locked[-1]-bpm),.6)
                self.assertLess(max(locked)-min(locked),.2)

if __name__=='__main__':unittest.main()
