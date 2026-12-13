# SPDX-License-Identifier: MIT
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from monitor_marks import track_marks,draw_marks

class Drawing:
    def __init__(self,bounds):self.bounds=bounds;self.words=[];self.rects=[]
    def check(self,x,y,w=0,h=0):
        left,top,right,bottom=self.bounds
        assert left<=x<=x+w<=right and top<=y<=y+h<=bottom,(x,y,w,h,self.bounds)
    def rect(self,x,y,w,h,color):self.check(x,y,w,h);self.rects.append((x,y,w,h))
    def text(self,x,y,label,color,scale):self.check(x,y,len(label)*6*scale,7*scale);self.words.append(label)
    def line(self,points,color):
        for x,y in points:self.check(x,y)

class Tests(unittest.TestCase):
    def test_finite_playlist_marks_real_starts_and_end(self):
        layout=((0,100,250),400,400,False,None)
        self.assertEqual(track_marks(layout,-50,850,900),((0,'T1'),(100,'T2'),(250,'T3'),(400,'END')))
        self.assertEqual(track_marks(layout,101,249,900),())
    def test_repeated_join_and_single_loop_positions(self):
        layout=((0,100,250),400,40000,True,None)
        self.assertEqual(track_marks(layout,249,851,900),((250,'T3'),(400,'T1'),(500,'T2'),(650,'T3'),(800,'T1')))
        self.assertEqual(track_marks(((0,),200,10000,True,2),199,601,900),((200,'LOOP'),(400,'LOOP'),(600,'LOOP')))
    def test_dense_one_frame_loops_have_bounded_work_at_large_source_positions(self):
        start=(1<<48)-100000;marks=track_marks(((0,),1,1<<48,True,0),start,start+65536,1008)
        self.assertLessEqual(len(marks),254)
        bins=[int((position-start)/65536*1008)//4 for position,_ in marks]
        self.assertEqual(len(bins),len(set(bins)));self.assertEqual(marks[0],(start,'LOOP'))
    def test_cue_is_source_anchored_and_offscreen_flags_stay_in_plot(self):
        colors=dict(dim=(60,70,80),accent=(250,200,30))
        deck=SimpleNamespace(file_info=dict(mode=True,epoch=9,boundary_layout=((0,100,250),400,400,False,None)))
        for vertical,bounds in ((False,(8,200,1016,215)),(True,(4,100,56,500))):
            for head in (50,200,350):
                for cue in (-500,0,200,1000):
                    wave=SimpleNamespace(vinyl_head=head,cue_position=cue,cue_valid=1,file_mode=1,file_epoch=9)
                    d=Drawing(bounds);draw_marks(d,deck,wave,200,*bounds,colors,vertical)
                    self.assertTrue(any('CUE' in word for word in d.words))
            wave=SimpleNamespace(vinyl_head=200,cue_position=200,cue_valid=0,file_mode=1,file_epoch=10)
            d=Drawing(bounds);draw_marks(d,deck,wave,200,*bounds,colors,vertical)
            self.assertEqual(d.words,[]);self.assertEqual(d.rects,[])
    def test_marker_tracks_head_direction_and_window_zoom(self):
        deck=SimpleNamespace(file_info=dict(mode=False));colors=dict(dim=(60,70,80),accent=(250,200,30))
        for head,frames,expected in ((1000,1000,600),(1100,1000,500),(900,1000,700),(1000,2000,550)):
            wave=SimpleNamespace(vinyl_head=head,cue_position=1100,cue_valid=1,file_mode=0)
            d=Drawing((0,0,1000,20));draw_marks(d,deck,wave,frames,0,0,1000,20,colors)
            self.assertEqual(d.rects[0],(expected-1,0,2,20))

if __name__=='__main__':unittest.main()
