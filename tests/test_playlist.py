# SPDX-License-Identifier: MIT
from array import array
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from playlist import Track,Playlist,MAX_READ,DecodeError
class Decoder:
    def __init__(self):self.calls=[]
    def read(self,track,start,count):
        self.calls.append((track.name,start,count))
        return array('f',(float(int(track.name)*100+i) for i in range(start*2,(start+count)*2)))
class Tests(unittest.TestCase):
    def track(self,n,frames):return Track(Path(str(n)),48000,frames,2,frames,())
    def test_repeated_mp3_headers_retain_duration_changes_and_gapless_trim(self):
        from fractions import Fraction
        from io import StringIO
        from unittest.mock import Mock
        from playlist import Decoder as Probe
        probe=Probe()
        child=Mock()
        child.wait.return_value=0
        probe._start=Mock(return_value=child)
        def scan(lines):
            child.stdout=StringIO(lines)
            return probe._mp3_frames(Path("fixture.mp3"),Fraction(1,48000),48000)
        regular="packet|duration=1152\n"
        lines=("packet|duration=1152|side_data|skip_samples=529\n"+regular*1000+
               "packet|duration=576\n"*2+"side_data|discard_padding=62\n"*2+regular)
        self.assertEqual(scan(lines),1003*1152-529-124)
        with self.assertRaises(DecodeError):scan(regular*10+"packet|size=900\n")
        with self.assertRaises(DecodeError):scan(regular*10+"x"*16385)
    def test_virtual_record_crosses_multiple_tracks_without_inserted_samples(self):
        p=Playlist((self.track(1,3),self.track(2,2),self.track(3,5)));d=Decoder()
        self.assertEqual(p.starts,(0,3,5));self.assertEqual(p.frames,10)
        self.assertEqual(list(p.read(d,2,5)),[104,105,200,201,202,203,300,301,302,303])
        self.assertEqual(d.calls,[('1',2,1),('2',0,2),('3',0,2)])
        self.assertEqual([p.track_at(i) for i in (0,2,3,4,5,9)], [0,0,1,1,2,2])
    def test_invalid_or_unbounded_windows_do_not_start_decoder(self):
        p=Playlist((self.track(1,MAX_READ+100),));d=Decoder()
        for start,count in ((-1,2),(0,-1),(0,MAX_READ+1),(MAX_READ,101),(0.5,2),(0,True)):
            with self.assertRaises(DecodeError):p.read(d,start,count)
        self.assertEqual(d.calls,[])
        self.assertEqual(list(p.read(d,MAX_READ+100,0)),[])
    def test_empty_and_unrepresentable_timelines_are_refused(self):
        with self.assertRaises(DecodeError):Playlist(())
        with self.assertRaises(DecodeError):Playlist((self.track(1,2**52),self.track(2,1)))
if __name__=='__main__':unittest.main()
