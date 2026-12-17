# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import loading

class Display:
    def __init__(self):self.palette={};self.renderer_info={};self.presents=0;self.rects=[];self.words=[]
    def clear(self):pass
    def rect(self,x,y,w,h,color):self.rects.append((x,y,w,h))
    def line(self,*args):pass
    def text(self,x,y,text,color,scale):self.words.append((x,y,text,scale))
    def present(self):self.presents+=1

class Tests(unittest.TestCase):
    def test_progress_is_completed_work_monotonic_throttled_and_stops_before_audio(self):
        d=Display();screen=loading.LoadingScreen(d,0)
        with patch('loading.time.perf_counter',return_value=.3):screen.update(.02,'POWERING THE PIXELS',force=True)
        self.assertEqual(d.presents,1)
        with patch('loading.time.perf_counter',return_value=.31):screen.update(.3,'CONTROL PANELS')
        self.assertEqual(d.presents,1)
        with patch('loading.time.perf_counter',return_value=.5):screen.update(.2,'CONTROL PANELS')
        self.assertEqual(screen.fraction,.3)
        with patch('loading.time.perf_counter',return_value=8.):screen.finish()
        self.assertEqual(d.presents,2);self.assertEqual(d.renderer_info['startup_loading']['progress'],1)
        self.assertEqual(d.renderer_info['startup_loading']['first_frame_seconds'],.3)
    def test_all_boot_text_and_pixel_rectangles_fit_the_native_display(self):
        for progress,label in ((.02,'POWERING THE PIXELS'),(.6,'LOADING THE VINYL SHAPES'),(.95,'READYING THE SOUND')):
            d=Display();screen=loading.LoadingScreen(d,0);screen.fraction=progress;screen.draw(label)
            self.assertTrue(all(0<=x and 0<=y and w>0 and h>0 and x+w<=1024 and y+h<=600 for x,y,w,h in d.rects))
            self.assertTrue(all(0<=x and 0<=y and x+len(text)*6*scale<=1024 and y+7*scale<=600 for x,y,text,scale in d.words))

if __name__=='__main__':unittest.main()
