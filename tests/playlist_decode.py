# SPDX-License-Identifier: MIT
"""Decode synthetic files only; opens no audio, input or display devices."""
from array import array
from dataclasses import replace
import math
import random
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from playlist import Decoder,DecodeError,DecodeCancelled,Playlist,RATE,MAX_READ

def run(args):subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,check=True)
def tone(path,rate,frames,frequency=997,channels=2):
    with wave.open(str(path),'wb') as w:
        w.setparams((channels,2,rate,0,'NONE','not compressed'))
        data=array('h')
        for i in range(frames):
            data.append(round(11000*math.sin(math.tau*frequency*i/rate)))
            if channels==2:data.append(round(8000*math.cos(math.tau*613*i/rate)))
        if sys.byteorder!='little':data.byteswap()
        w.writeframes(data.tobytes())
def rms(values):return math.sqrt(sum(x*x for x in values)/max(1,len(values)))
def compare(actual,expected,tolerance=2e-6):
    assert len(actual)==len(expected),(len(actual),len(expected))
    error=rms([a-b for a,b in zip(actual,expected)])
    assert error<tolerance,('PCM RMS',error,tolerance)
    return error

def main(directory,lame):
    decoder=Decoder(directory);worst=0;fixtures=[]
    with tempfile.TemporaryDirectory(prefix='cutglass-decode-') as td:
        root=Path(td)
        for rate in (8000,44100,48000,96000,192000,384000):
            path=root/f'tone-{rate}.wav';n=round(rate*3.217)+17
            tone(path,rate,n);track=decoder.probe(path);assert track.source_frames==n
            whole=decoder.read(track,0,track.frames)
            for start in (0,17,47990,96017,track.frames-137):
                count=min(911,track.frames-start)
                part=decoder.read(track,start,count)
                worst=max(worst,compare(part,whole[start*2:(start+count)*2]))
            fixtures.append((track,whole))
        source=root/'tone-48000.wav'
        # A performance caller may supply a native scan. Validation must still
        # reject bad samples and finish the decoder process on this path.
        scans=[]
        validator=lambda samples:scans.append(len(samples)) or False
        rejecting=Decoder(directory,sample_validator=validator)
        try:
            track=rejecting.probe(source)
            try:rejecting.read(track,0,137)
            except DecodeError as error:assert 'non-finite' in str(error)
            else:raise AssertionError('Sample validator rejection was ignored')
            assert scans==[274] and not rejecting.processes
        finally:rejecting.cancel()
        for suffix,codec in (('.aiff','pcm_s16be'),('.flac','flac')):
            path=root/('converted'+suffix)
            run([str(decoder.ffmpeg),'-v','error','-i',str(source),'-c:a',codec,str(path)])
            track=decoder.probe(path);original=next(x for x in fixtures if x[0].source_rate==48000)
            assert track.frames==original[0].frames
            whole=decoder.read(track,0,track.frames);compare(whole,original[1],1e-12)
            fixtures.append((track,whole))
        # Exact pre-roll comparison using unpredictable samples so even
        # a single source-frame slip at a seek boundary is visible.
        for channels in (1,2):
            path=root/'seek.wav'
            with wave.open(str(path),'wb') as out:
                out.setparams((channels,2,44100,0,'NONE','not compressed'))
                out.writeframes(random.Random(73).randbytes(2*channels*(44100*8+129)))
            track=decoder.probe(path)
            assert track.pcm16_wave
            reference=replace(track,pcm16_wave=False)
            for start in (track.frames-1,track.frames-911,3*RATE+227,96000,95999,9601,9600,9599):
                count=min(4*RATE,track.frames-start)
                assert bytes(decoder.read(track,start,count))==bytes(decoder.read(reference,start,count)),(channels,start)
        # Compare FLAC random access against the original full-second
        # decoder preroll, including final fragments and reverse seeks.
        for rate in (8000,44100,48000,96000,192000,384000):
            path=root/'seek.flac'
            run([str(decoder.ffmpeg),'-y','-v','error','-i',str(root/f'tone-{rate}.wav'),str(path)])
            track=decoder.probe(path)
            assert track.flac
            reference=replace(track,flac=False)
            for start in (track.frames-137,96017,95999,47990,9600,9599):
                count=min(911,track.frames-start)
                assert decoder.read(track,start,count)==decoder.read(reference,start,count), (rate,start)
        # High-entropy FLAC blocks can exceed 128 KiB. Compare to the
        # original WAV, including seeks in both directions and the tail.
        for rate in (48000,384000):
            wav=root/'large-block.wav'
            with wave.open(str(wav),'wb') as out:
                out.setparams((2,2,rate,0,'NONE','not compressed'))
                out.writeframes(random.Random(70).randbytes(4*(rate*4+17)))
            path=root/'large-block.flac'
            run([str(decoder.ffmpeg),'-y','-v','error','-i',str(wav),
                 '-frame_size','32768',str(path)])
            track=decoder.probe(path)
            original=decoder.probe(wav)
            assert track.frames==original.frames
            for start in (2*RATE+140,track.frames-137,RATE+17):
                n=min(RATE,track.frames-start)
                assert decoder.read(track,start,n)==decoder.read(original,start,n),(rate,start)
        for options,name in (([],'cbr'),(['-V','2'],'vbr'),(['-t'],'no-xing')):
            path=root/(name+'.mp3');run([lame,'--silent',*options,str(source),str(path)])
            track=decoder.probe(path);whole=decoder.read(track,0,track.frames)
            if name!='no-xing':assert track.source_frames==fixtures[2][0].source_frames
            for start in (17,47990,96017,track.frames-137):
                count=min(911,track.frames-start)
                worst=max(worst,compare(decoder.read(track,start,count),whole[start*2:(start+count)*2]))
            fixtures.append((track,whole))
        # Paired analysis reads must match independently sought windows,
        # including a second region and a partial final block.
        long=root/'regions.wav';tone(long,44100,44100*33+107)
        compressed=root/'regions.mp3'
        run([lame,'--silent','-V','2',str(long),str(compressed)])
        lossless=root/'regions.flac'
        run([str(decoder.ffmpeg),'-v','error','-i',str(long),str(lossless)])
        for candidate in (long,lossless,compressed):
            track=decoder.probe(candidate)
            with_stream=Decoder(directory,sample_validator=lambda samples:True)
            with_stream.reuse_tempo=True
            starts=[];launch=with_stream._start
            def record(args):
                starts.append(args);return launch(args)
            with_stream._start=record
            for i,chunk in enumerate(with_stream.tempo_chunks(track)):
                start=i*MAX_READ
                assert len(chunk)<=MAX_READ*2
                assert chunk==decoder.read(track,start,min(MAX_READ,track.frames-start))
            assert i==4 and len(starts)==3 and not with_stream.processes
            pending=with_stream.tempo_chunks(track)
            next(pending);assert len(with_stream.processes)==1
            pending.close();assert not with_stream.processes
            pending=with_stream.tempo_chunks(track)
            next(pending);with_stream.cancel()
            try:next(pending)
            except DecodeCancelled:pass
            else:raise AssertionError('Cancelled second half decoded')
            assert not with_stream.processes
        pending=decoder.tempo_chunks(track);next(pending)
        with compressed.open('ab') as f:f.write(b'changed')
        try:next(pending)
        except DecodeError as error:assert 'changed' in str(error)
        else:raise AssertionError('Changed second half decoded')
        assert not decoder.processes
        # A continuous virtual record has no inserted gap, fade or reset at a
        # track boundary. Adjacent reads must return the same source samples.
        playlist=Playlist([t for t,_ in fixtures]);reference=array('f')
        for _,samples in fixtures:reference.extend(samples)
        assert playlist.frames==len(reference)//2
        for boundary in playlist.starts[1:]:
            for start,count in ((boundary-137,274),(boundary-1,2),(boundary,313)):
                compare(playlist.read(decoder,start,count),reference[start*2:(start+count)*2],1e-12)
        assert playlist.track_at(-1)==0 and playlist.track_at(playlist.frames)==len(fixtures)-1
        for rate in (8000,44100,48000,384000):
            path=root/'tiny.wav';tone(path,rate,17,channels=1)
            track=decoder.probe(path);samples=decoder.read(track,0,track.frames)
            assert len(samples)==track.frames*2
            assert all(samples[i]==samples[i+1] for i in range(0,len(samples),2))
        alias=root/'alias.wav';tone(alias,96000,192000,30000,channels=1)
        track=decoder.probe(alias);samples=decoder.read(track,0,track.frames)
        attenuation=rms(samples[1024:-1024]);assert attenuation<1e-4,attenuation
        # Check file identity and limits before delivering any stale samples.
        original=decoder.probe(source)
        with source.open('ab') as f:f.write(b'changed')
        try:decoder.read(original,0,1)
        except DecodeError:pass
        else:raise AssertionError('Changed file was accepted')
        try:playlist.read(decoder,0,MAX_READ+1)
        except DecodeError:pass
        else:raise AssertionError('Unbounded read was accepted')
        decoder.cancel()
        try:decoder.probe(alias)
        except DecodeCancelled:pass
        else:raise AssertionError('Cancelled decoder started another process')
    print(f'PASS: WAV/AIFF/FLAC, CBR/VBR/untagged MP3, six rates, bounded cross-track reads, seek PCM RMS {worst:.9g}, 30 kHz rejection RMS {attenuation:.9g}, mono, short files, mutation and cancellation')

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('usage: playlist_decode.py DECODER_DIRECTORY LAME_EXECUTABLE')
    main(Path(sys.argv[1]),sys.argv[2])
