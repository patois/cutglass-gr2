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
    def test_short_preroll_requires_supported_pcm_or_aligned_flac_with_tail_clearance(self):
        from dataclasses import replace
        from unittest.mock import Mock
        from playlist import Decoder as Reader
        reader=Reader()
        reader._start=Mock(side_effect=DecodeError('stop'))
        track=replace(self.track(0,20*48000),source_rate=44100,flac=True)
        wav=replace(track,flac=False,pcm16_wave=True)
        for candidate,expected in ((wav,'3.8'),(replace(wav,channels=1),'3.8'),
                (replace(wav,channels=3),'2'),(replace(wav,source_rate=48000),'2'),
                (track,'3.8'),(replace(track,flac=False),'2'),
                (replace(track,source_rate=11025),'2'),(replace(track,frames=5*48000),'2')):
            with self.assertRaisesRegex(DecodeError,'stop'):
                next(reader._chunks(candidate,4*48000-1,1))
            args=reader._start.call_args.args[0]
            self.assertEqual(args[args.index('-ss')+1],expected)
            trim=4*48000-1-round(float(expected)*48000)
            self.assertIn(f'start_sample={trim}:end_sample={trim+1},',args[args.index('-af')+1])
    def test_tagged_wave_requires_bounded_chunks_and_exact_terminal_data(self):
        import tempfile,struct
        from unittest.mock import Mock
        from playlist import Decoder as Reader,_export_header,identity
        from dataclasses import replace
        def chunk(name,payload):
            return struct.pack('<4sI',name,len(payload))+payload+bytes(len(payload)%2)
        def tagged(tags,tail=b''):
            base=_export_header(16)
            body=base[8:36]+tags+base[36:]+bytes(range(16))+tail
            return struct.pack('<4sI',b'RIFF',len(body))+body
        junk=chunk(b'JUNK',b'x')
        info=chunk(b'LIST',b'INFO'+chunk(b'ISFT',b'worker\0'))
        with tempfile.TemporaryDirectory() as td:
            path=(Path(td)/'tags.wav').resolve()
            def convert(stream,out,channels):
                self.assertEqual(stream.read(4),bytes(range(8,12)))
                return True
            reader=Reader(pcm_reader=convert)
            reader._metadata=reader._start=Mock(side_effect=DecodeError('fallback'))
            for tags in (junk,info,junk*3+info,chunk(b'JUNK',bytes(65528))):
                path.write_bytes(tagged(tags))
                track=reader.probe(path)
                self.assertTrue(track.direct_pcm16)
                self.assertFalse(track.export_layout)
                self.assertEqual((track.frames,track.pcm_offset),(4,44+len(tags)))
                if sys.byteorder=='little':reader.read(track,2,1)
            path.write_bytes(tagged(info))
            track=reader.probe(path)
            path.write_bytes(tagged(info.replace(b'INFO',b'wavl')))
            with self.assertRaisesRegex(DecodeError,'fallback'):
                reader.read(replace(track,fingerprint=identity(path)),0,1)
            for tags in (junk*5,chunk(b'JUNK',bytes(65529)),junk[:-1]+junk[:-1],
                         chunk(b'LIST',b'wavl'),chunk(b'LIST',b'in'),chunk(b'fact',bytes(4)),
                         b'JUNK'+bytes([255])*4,chunk(b'data',bytes(4))):
                path.write_bytes(tagged(tags))
                with self.assertRaisesRegex(DecodeError,'fallback'):reader.probe(path)
            path.write_bytes(tagged(info,junk))
            with self.assertRaisesRegex(DecodeError,'fallback'):reader.probe(path)

    def test_mono_probe_requires_exact_pcm16_header_and_length(self):
        import tempfile,wave
        from unittest.mock import Mock
        from playlist import Decoder as Reader
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'mono.wav'
            reader=Reader()
            reader._metadata=Mock(side_effect=DecodeError('fallback'))
            for frames in (1,2,4095,4096,4097):
                with wave.open(str(path),'wb') as out:
                    out.setparams((1,2,48000,0,'NONE','not compressed'))
                    out.writeframes(bytes(frames*2))
                track=reader.probe(path)
                self.assertEqual((track.frames,track.source_frames,track.channels),(frames,frames,1))
                self.assertTrue(track.direct_pcm16)
                self.assertFalse(track.export_layout)
            reader._metadata.assert_not_called()
            original=path.read_bytes()
            for i in range(44):
                changed=bytearray(original)
                changed[i]^=1
                path.write_bytes(changed)
                with self.assertRaisesRegex(DecodeError,'fallback'):reader.probe(path)
            for changed in (original[:-1],original[:-2],original+bytes(2)):
                path.write_bytes(changed)
                with self.assertRaisesRegex(DecodeError,'fallback'):reader.probe(path)

    @unittest.skipUnless(sys.byteorder=='little','Direct export reads require little endian')
    def test_export_requires_matching_probe_header_and_length(self):
        import tempfile,wave
        from dataclasses import replace
        from unittest.mock import Mock
        from playlist import Decoder as Reader,identity
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'export.wav'
            with wave.open(str(path),'wb') as out:
                out.setparams((2,2,48000,0,'NONE','not compressed'))
                out.writeframes(bytes(8))
            original=path.read_bytes()
            reader=Reader(pcm_reader=Mock(return_value=True))
            reader._start=Mock(side_effect=DecodeError('fallback'))
            track=Track(path,48000,2,2,2,identity(path),True)
            reader.read(track,0,2)
            reader.pcm_reader.assert_called_once()
            for other in (replace(track,pcm16_wave=False),replace(track,channels=1),
                          replace(track,source_rate=44100),replace(track,source_frames=3)):
                with self.assertRaisesRegex(DecodeError,'fallback'):reader.read(other,0,2)
            for i in range(45):
                changed=bytearray(original)
                if i==44:changed.append(0)
                else:changed[i]^=1
                path.write_bytes(changed)
                with self.assertRaisesRegex(DecodeError,'fallback'):
                    reader.read(replace(track,fingerprint=identity(path)),0,2)
            reader.pcm_reader.assert_called_once()
    @unittest.skipUnless(sys.byteorder=='little','Direct export reads require little endian')
    def test_export_changed_during_read_is_rejected(self):
        import tempfile,wave
        from playlist import Decoder as Reader,identity
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'export.wav'
            with wave.open(str(path),'wb') as out:
                out.setparams((2,2,48000,0,'NONE','not compressed'))
                out.writeframes(bytes(8))
            def replace_file(stream,program,channels):
                path.unlink()
                path.write_bytes(bytes(52))
                return True
            reader=Reader(pcm_reader=replace_file)
            track=Track(path,48000,2,2,2,identity(path),True)
            with self.assertRaisesRegex(DecodeError,'changed'):reader.read(track,0,2)
    def test_export_probe_is_exact_and_cancellable(self):
        import tempfile,wave
        from unittest.mock import Mock,patch
        from playlist import Decoder as Reader,identity,DecodeCancelled
        with tempfile.TemporaryDirectory() as td:
            path=(Path(td)/'export.WAVE').resolve()
            with wave.open(str(path),'wb') as out:
                out.setparams((2,2,48000,0,'NONE','not compressed'))
                out.writeframes(bytes(8))
            original=path.read_bytes()
            reader=Reader()
            reader._metadata=Mock(side_effect=DecodeError('fallback'))
            expected=Track(path,48000,2,2,2,identity(path),True)
            self.assertEqual(reader.probe(path),expected)
            reader._metadata.assert_not_called()
            for i in range(44):
                changed=bytearray(original)
                changed[i]^=1
                path.write_bytes(changed)
                with self.assertRaisesRegex(DecodeError,'fallback'):reader.probe(path)
            for changed in (original+b'x',original+bytes(4),original[:-4],original[:44],b''):
                path.write_bytes(changed)
                with self.assertRaisesRegex(DecodeError,'fallback'):reader.probe(path)
            path.write_bytes(original)
            with patch('playlist.identity',side_effect=[identity(path),()]):
                with self.assertRaisesRegex(DecodeError,'changed'):reader.probe(path)
            with patch('playlist.identity',return_value=(0,0,len(original),0)):
                with self.assertRaisesRegex(DecodeError,'changed'):reader.probe(path)
            reader.cancel()
            with self.assertRaises(DecodeCancelled):reader.probe(path)
    def test_repeated_mp3_headers_retain_duration_changes_and_gapless_trim(self):
        from fractions import Fraction
        from io import BytesIO
        from unittest.mock import Mock
        from playlist import Decoder as Probe
        probe=Probe()
        child=Mock()
        child.wait.return_value=0
        probe._start=Mock(return_value=child)
        def scan(lines,stream=BytesIO):
            child.stdout=stream(lines.encode())
            return probe._mp3_frames(Path("fixture.mp3"),Fraction(1,48000),48000)
        regular="packet|duration=1152\n"
        lines=("packet|duration=1152|side_data|skip_samples=529\n"+regular*1000+
               "packet|duration=576\n"*2+"side_data|discard_padding=62\n"*2+regular)
        self.assertEqual(scan(lines),1003*1152-529-124)
        class Partial(BytesIO):
            def read1(self,limit):return super().read1(min(limit,317))
        self.assertEqual(scan(lines,Partial),1003*1152-529-124)
        # Run through several complete batches and change packet timing,
        # gapless metadata and the final newline at the boundaries.
        trim="packet|duration=576|skip_samples=10|discard_padding=2\n"
        for n in (819,820,1638,1639,10000):
            lines=regular*n+trim*n+regular.rstrip()
            self.assertEqual(scan(lines),1152*(n+1)+564*n)
        self.assertEqual(scan(regular*2000+"\n"*40000+regular),2001*1152)
        with self.assertRaises(DecodeError):scan(regular*2000+"packet|size=900\n")
        with self.assertRaises(DecodeError):scan(regular*2000+"x"*65536)
        with self.assertRaises(DecodeError):scan(regular*10+"packet|size=900\n")
        with self.assertRaises(DecodeError):scan(regular*10+"x"*16385)
        from playlist import DecodeCancelled
        probe.cancel()
        with self.assertRaises(DecodeCancelled):scan(regular)
        self.assertTrue(child.stdout.closed)
    @unittest.skipUnless(sys.byteorder=='little','native float buffer')
    def test_tempo_chunks_own_their_pages_and_tiny_loops_still_repeat(self):
        import mmap,tempfile
        from io import BytesIO
        from unittest.mock import Mock
        from playlist import Decoder as Reader,identity,RATE
        tiny=Reader().tempo_buffer(RATE//4-1)
        self.assertIsInstance(tiny,array)
        self.assertEqual(len(tiny*2),4*(RATE//4-1))
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'source.flac';path.write_bytes(b'fixture')
            frames=MAX_READ+RATE//4
            track=Track(path,RATE,frames,2,frames,identity(path),flac=True)
            child=Mock();child.stdout=BytesIO();child.wait.return_value=0
            def receive(stream,samples):
                samples[0]=len(samples);samples[-1]=-len(samples)
                return True
            reader=Reader(pipe_reader=receive,sample_validator=lambda samples:True)
            reader._start=Mock(return_value=child)
            a,b=reader.tempo_chunks(track)
            self.assertTrue(child.stdout.closed)
            self.assertIsNot(a.obj,b.obj)
            for block,count in ((a,MAX_READ),(b,RATE//4)):
                self.assertIsInstance(block.obj,mmap.mmap)
                self.assertEqual((len(block),block[0],block[-1]),(count*2,count*2,-count*2))
            b[0]=1.
            self.assertEqual(a[0],2*MAX_READ)

    @unittest.skipUnless(sys.byteorder=='little','native float buffer')
    def test_reusable_tempo_pages_are_scoped_to_one_decoder(self):
        from playlist import Decoder as Reader,RATE
        a,b=Reader(),Reader()
        a.reuse_tempo=b.reuse_tempo=True
        first=a.tempo_buffer(MAX_READ)
        self.assertIsNot(first.obj,b.tempo_buffer(MAX_READ).obj)
        tail=a.tempo_buffer(RATE)
        self.assertIs(tail.obj,first.obj)
        self.assertEqual(len(tail),2*RATE)
        self.assertEqual(len(tail.obj),MAX_READ*8)

    def test_retained_tempo_checks_identity_before_and_after_each_copy(self):
        import tempfile
        from playlist import Decoder as Reader,identity
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'source.flac'
            for when in ('before','during'):
                path.write_bytes(b'old')
                track=Track(path,48000,MAX_READ+2,2,MAX_READ+2,identity(path),flac=True)
                reader=Reader()
                calls=[]
                def copy(decoder,track,start,frames):
                    calls.append(start)
                    if start:path.write_bytes(b'replacement')
                    return array('f',[0])*(frames*2)
                reader.tempo_samples=copy
                chunks=reader.tempo_chunks(track)
                self.assertEqual(len(next(chunks)),MAX_READ*2)
                if when=='before':path.write_bytes(b'replacement')
                with self.assertRaisesRegex(DecodeError,'changed'):next(chunks)
                self.assertEqual(calls,[0] if when=='before' else [0,MAX_READ])
    def test_source_replaced_during_external_decode_never_returns_samples(self):
        import tempfile
        from io import BytesIO
        from unittest.mock import Mock
        from playlist import Decoder as Reader,identity
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'source.flac'
            for total,change_at in ((2,1),(MAX_READ+2,1),(MAX_READ+2,2)):
                with self.subTest(total=total,change_at=change_at):
                    path.write_bytes(b'old')
                    track=Track(path,48000,total,2,total,identity(path),flac=True)
                    child=Mock()
                    child.stdout=BytesIO()
                    child.wait.return_value=0
                    calls=[]
                    def receive(stream,samples):
                        calls.append(len(samples))
                        if len(calls)==change_at:path.write_bytes(b'replacement')
                        return True
                    reader=Reader(pipe_reader=receive,sample_validator=lambda samples:True)
                    reader._start=Mock(return_value=child)
                    if total<=MAX_READ:
                        with self.assertRaisesRegex(DecodeError,'changed'):reader.read(track,0,total)
                    else:
                        chunks=reader.tempo_chunks(track)
                        if change_at==2:self.assertEqual(len(next(chunks)),MAX_READ*2)
                        with self.assertRaisesRegex(DecodeError,'changed'):next(chunks)
                    self.assertTrue(child.stdout.closed)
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
