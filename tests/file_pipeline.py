# SPDX-License-Identifier: MIT
"""Exercise actual decoder, worker and native cache without device I/O."""
from array import array
import ctypes as C
import math
import os
import subprocess
import wave
from pathlib import Path
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_deck import FileDeck,NativeFileSource,CAPTURE_LAG,CHUNK,RefillBuffers,FileTimeline
from playlist import Decoder,DecodeCancelled,DecodeError,RATE,MAX_READ
from playlist_decode import tone,run

def check_tempo_cache(worker,decoder_dir,other=None):
    source=worker.source
    track=worker.playlist.tracks[worker.playlist.track_at(source.status().position)]
    reader=Decoder(decoder_dir,sample_validator=source.samples_finite,
                   pipe_reader=source.read_stereo,pcm_reader=source.read_pcm16)
    expected=list(map(bytes,reader.tempo_chunks(track)))
    hits=[]
    def retained(decoder,track,start,frames):
        samples=worker.tempo_samples(decoder,track,start,frames)
        if track.direct_pcm16:
            assert samples is None
        else:
            assert samples is not None,(track,start,frames,source.status())
        hits.append(start)
        return samples
    reader.reuse_tempo=True
    reader.tempo_samples=retained
    assert list(map(bytes,reader.tempo_chunks(track)))==expected,track
    assert hits==list(range(0,track.frames,MAX_READ))
    if other is not None:
        from source_tempo import retained_reader
        via_peer=retained_reader(other,worker)
        def after_handoff(decoder,current,start,frames):
            assert other.tempo_samples(decoder,current,start,frames) is None
            samples=via_peer(decoder,current,start,frames)
            assert samples is not None
            return samples
        reader.tempo_samples=after_handoff
        assert list(map(bytes,reader.tempo_chunks(track)))==expected
    if track.frames>MAX_READ:
        # Simulate eviction after the opening half-window.
        reader.tempo_samples=lambda *args:None if args[2] else retained(*args)
        assert list(map(bytes,reader.tempo_chunks(track)))==expected
    reader.cancel()
    try:next(reader.tempo_chunks(track))
    except DecodeCancelled:pass
    else:raise AssertionError('Cancelled analysis read cached audio')

def wait(test,timeout=15):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        value=test()
        if value:return value
        time.sleep(.01)
    raise AssertionError('File worker transition timed out')

def check_pipe(source,track,decoder_dir):
    baseline=Decoder(decoder_dir,sample_validator=source.samples_finite)
    reader=Decoder(decoder_dir,sample_validator=source.samples_finite,pipe_reader=source.read_stereo,spawn=source.spawn)
    try:
        assert reader.probe(track.path)==track
        for expected,actual in zip(baseline.tempo_chunks(track),reader.tempo_chunks(track),strict=True):
            assert bytes(actual)==bytes(expected)
        launch=reader._start
        for payload in (b'\0'*31,b'\0'*33,array('f',[float('inf')]*8).tobytes()):
            reader._start=lambda args,**kw:launch([sys.executable,'-c',
                f'import os;os.write(1,{payload!r})'],**kw)
            try:reader.read(track,0,4)
            except DecodeError:pass
            else:raise AssertionError('Invalid native decoder output accepted')
            assert not reader.processes
        # A writer holding an incomplete frame must not prevent the owner
        # from taking the interpreter lock and cancelling the decoder.
        started=threading.Event();cancelled=threading.Event()
        def partial(pipe,program):
            started.set()
            return source.read_stereo(pipe,program)
        reader.pipe_reader=partial
        reader._start=lambda args,**kw:launch([sys.executable,'-c',
            'import os,time;os.write(1,b"x");time.sleep(10)'],**kw)
        def blocked():
            try:reader.read(track,0,4)
            except DecodeCancelled:cancelled.set()
        thread=threading.Thread(target=blocked);thread.start()
        assert started.wait(3)
        time.sleep(.1)
        reader.cancel();thread.join(3)
        assert cancelled.is_set() and not thread.is_alive() and not reader.processes
    finally:reader.cancel();baseline.cancel()

def check_launch(source):
    if source.spawn is None:return
    before=len(os.listdir('/proc/self/fd'))
    decoder=Decoder(spawn=source.spawn)
    read,write=os.pipe()
    try:
        os.set_inheritable(write,True)
        name='folder with spaces / ü;*.wav'
        script=('import os,sys; assert not os.read(0,1); '
                'assert not os.path.exists("/proc/self/fd/"+sys.argv[1]); '
                'os.write(1,os.fsencode(sys.argv[2]))')
        child=decoder._start([sys.executable,'-c',script,str(write),name])
        try:
            assert child.stdout.read()==os.fsencode(name)
            assert child.wait()==0
        finally:decoder._finish(child)
    finally:os.close(read);os.close(write)
    for _ in range(5):
        try:decoder._start(['/nonexistent/cutglass-decoder'])
        except DecodeError:pass
        else:raise AssertionError('Missing decoder started')
    child=decoder._start([sys.executable,'-c','import time;time.sleep(10)'])
    try:
        try:child.wait(timeout=.005)
        except subprocess.TimeoutExpired:pass
        else:raise AssertionError('Missing decoder timeout')
    finally:decoder._finish(child)
    assert child.wait()<0
    entered=threading.Event();resume=threading.Event();done=threading.Event()
    def blocked(fd,args):
        entered.set()
        assert resume.wait(3)
        return source.spawn(fd,args)
    decoder.spawn=blocked
    def start():
        try:decoder._start([sys.executable,'-c','import time;time.sleep(10)'])
        except DecodeCancelled:done.set()
    worker=threading.Thread(target=start);worker.start()
    try:
        assert entered.wait(3)
        decoder.cancel()
    finally:resume.set();worker.join(3)
    assert done.is_set() and not decoder.processes
    assert len(os.listdir('/proc/self/fd'))==before
    print('PASS: native launch, descriptor isolation, timeout, cancellation during launch and cleanup')

def check_overlap(worker,reader,timeline):
    sizes=[]
    original=reader.read
    def counted(track,start,count,**kw):
        sizes.append(count)
        return original(track,start,count,**kw)
    scratch=RefillBuffers()
    for seconds in (1,5,9,5,1,7):
        start=timeline.origin+seconds*RATE+227
        expected=worker._window(timeline,reader,start,CHUNK)
        reader.read=counted
        try:actual=worker._window(timeline,reader,start,CHUNK,scratch)
        finally:reader.read=original
        assert tuple(map(bytes,actual))==tuple(map(bytes,expected)),seconds
    full=RATE+CHUNK+CAPTURE_LAG
    assert sizes==[full,CHUNK,CHUNK,CHUNK,CHUNK,full],sizes
    print('PASS: consecutive WAV windows in both directions, seek fallback and exact groove bytes',timeline.tracks[0].source_rate)

def check_pcm(source,path,decoder_dir,channels,tagged=False):
    base=Decoder(decoder_dir,sample_validator=source.samples_finite,pipe_reader=source.read_stereo)
    reader=Decoder(decoder_dir,sample_validator=source.samples_finite,pipe_reader=source.read_stereo,pcm_reader=source.read_pcm16)
    data=array('h',range(-32768,32768))
    with wave.open(str(path),'wb') as w:
        w.setparams((channels,2,RATE,0,'NONE','not compressed'))
        w.writeframes((data*(12*channels)).tobytes()+bytes(2*channels))
    if tagged:
        raw=path.read_bytes()
        tags=b'JUNK\x03\0\0\0abc\0LIST\x10\0\0\0INFOINAM\x04\0\0\0cut\0'
        path.write_bytes(raw[:4]+(len(raw)+len(tags)-8).to_bytes(4,'little')+raw[8:36]+tags+raw[36:])
    track=base.probe(path)
    def unexpected(*args,**kwargs):raise AssertionError('unexpected decoder launch')
    reader._start=unexpected
    reader._metadata=unexpected
    assert reader.probe(path)==track and track.direct_pcm16 and track.channels==channels
    assert track.export_layout==(channels==2 and not tagged)
    for start,count in ((0,1),(1023,2049),(48001,MAX_READ),(track.frames-1,1),(track.frames-55555,55555)):
        expected=base.read(track,start,count)
        into=memoryview(array('f',[0])*(count*2))
        assert reader.read(track,start,count,into=into) is into
        assert bytes(into)==bytes(expected)
    reader.reuse_tempo=True
    for expected,actual in zip(base.tempo_chunks(track),reader.tempo_chunks(track),strict=True):
        assert bytes(actual)==bytes(expected)
    worker=FileDeck.__new__(FileDeck)
    worker.source=source
    timeline=FileTimeline((track,))
    buffers=RefillBuffers()
    expected=worker._window(timeline,base,2*RATE,CHUNK,buffers)
    saved=tuple(map(bytes,expected))
    actual=worker._window(timeline,reader,2*RATE,CHUNK,buffers)
    assert saved==tuple(map(bytes,actual))
    # Cancellation between slices and short reads cannot publish a prefix.
    with path.open('rb') as stream:
        stream.seek(-1,2)
        assert not source.read_pcm16(stream,memoryview(array('f',[0.,0.])),channels)
    def interrupted(stream,program,n):
        assert n==channels and source.read_pcm16(stream,program,n)
        reader.cancel()
        return True
    reader.pcm_reader=interrupted
    try:reader.read(track,0,MAX_READ)
    except DecodeCancelled:pass
    else:raise AssertionError
    reader.cancel()
    try:reader.read(track,0,1)
    except DecodeCancelled:pass
    else:raise AssertionError
    print('PASS: PCM16 direct reads, seeks, tempo chunks, cancellation, short reads, channels',channels)

def main(library,decoder_dir):
    lib=C.CDLL(str(Path(library).resolve()));p=C.c_void_p
    for name,args,result in (('pipeline_open',[],p),('pipeline_playing',[p],C.c_int),('pipeline_close',[p],None),('pipeline_tick',[p,C.c_int],None),('pipeline_cached',[p,C.c_uint64,p],C.c_int),('deck_set',[p,C.c_int,C.c_double],None)):
        fn=getattr(lib,name);fn.argtypes=args;fn.restype=result
    handle=lib.pipeline_open();assert handle
    source=NativeFileSource(SimpleNamespace(lib=lib,handle=handle,policy={'total_bytes':2*1024**3}),cache_frames=RATE*5)
    check_launch(source)
    counts=[0]
    class CountingDecoder(Decoder):
        def read(self,*args):counts[0]+=1;return super().read(*args)
    factory=lambda:CountingDecoder(decoder_dir,sample_validator=source.samples_finite);deck=FileDeck(source,factory)
    try:
        with tempfile.TemporaryDirectory(prefix='cutglass-pipeline-') as td:
            for channels in (1,2):
                for tagged in (False,True):check_pcm(source,Path(td)/'direct.wav',decoder_dir,channels,tagged)
            # Compare entire raw and groove windows before and after overwriting
            # one worker's decode storage. Include reverse order and a wrap.
            long_path=Path(td)/'refill.wav';tone(long_path,44100,44100*17)
            reader=Decoder(decoder_dir,sample_validator=source.samples_finite)
            timeline=FileTimeline((reader.probe(long_path),),repeat='ALL')
            check_pipe(source,timeline.tracks[0],decoder_dir)
            scratch=RefillBuffers()
            # Exercise exact short-loop encoding at different phases,
            # including periods that straddle the two-second memo limit.
            for frames in (503, RATE//2, 2*RATE+13, 3*RATE):
                loop_path=Path(td)/f'cycle-{frames}.wav'
                tone(loop_path,RATE,frames)
                loop=FileTimeline((reader.probe(loop_path),),repeat='ALL')
                for delta in (0,-233,44123):
                    start=loop.origin+delta
                    ref=deck._window(loop,reader,start,CHUNK)
                    candidate=deck._window(loop,reader,start,CHUNK,scratch)
                    assert all(bytes(a)==bytes(b) for a,b in zip(ref,candidate)),(frames,delta)
            print('PASS: short-loop filter history and full stereo groove bytes at twelve phases')
            for seconds in (6,2,15,3):
                start=timeline.origin+seconds*RATE
                # Compare against full encoding including the discarded
                # second, independently of both window preparation paths.
                full=timeline.read(reader,start-RATE,RATE+CHUNK+CAPTURE_LAG)
                expected=bytes(source.encode(full))[RATE*8:]
                ref=deck._window(timeline,reader,start,CHUNK)
                assert bytes(ref[1])==expected
                candidate=deck._window(timeline,reader,start,CHUNK,scratch)
                assert all(bytes(a)==bytes(b) for a,b in zip(ref,candidate))
                assert candidate[0].obj is scratch.program.obj
            flac=long_path.with_suffix('.flac')
            run([str(reader.ffmpeg),'-v','error','-i',str(long_path),str(flac)])
            reader.pipe_reader=source.read_stereo
            check_overlap(deck,reader,timeline)
            export=Path(td)/'fixed.wav'
            tone(export,RATE,RATE*15)
            reader.pcm_reader=source.read_pcm16
            fixed=reader.probe(export)
            assert fixed.export_layout
            check_overlap(deck,reader,FileTimeline((fixed,)))
            reader.pcm_reader=None
            lossless=FileTimeline((reader.probe(flac),),repeat='ALL')
            for seconds in (2,6,10,6,2,9):
                start=lossless.origin+seconds*RATE
                ref=deck._window(timeline,reader,start,CHUNK)
                candidate=deck._window(lossless,reader,start,CHUNK,scratch)
                assert all(bytes(a)==bytes(b) for a,b in zip(ref,candidate)),seconds
            # Compare exactly sized staging with independent reads, including
            # no preroll, partial preroll, joined tracks and zero lookahead.
            for record in (FileTimeline(timeline.tracks),FileTimeline(lossless.tracks),
                           FileTimeline(timeline.tracks+lossless.tracks),timeline,lossless):
                for start in (record.origin,record.origin+RATE//2,record.origin+15*RATE,
                              record.origin+17*RATE-7):
                    count=min(CHUNK,record.frames-start)
                    buffers=RefillBuffers(lead=min(start,RATE),count=count,stage_current=lambda:True)
                    ref=deck._window(record,reader,start,count)
                    staged=deck._window(record,reader,start,count,buffers)
                    assert staged[0].obj is buffers.program.obj
                    assert all(bytes(a)==bytes(b) for a,b in zip(ref,staged)),(record.repeat,start,count)
            # Match variable cache jobs, including the first reverse
            # refill and tails with one, some or all lookahead frames absent.
            for record in (FileTimeline(timeline.tracks),FileTimeline(lossless.tracks)):
                length=record.frames
                recent=None
                for start,count in ((0,CHUNK),(RATE//2,CHUNK-7),
                                    (length-CHUNK-CAPTURE_LAG+1,CHUNK),
                                    (length-CHUNK-17,CHUNK),(length-RATE,RATE),
                                    (length-1,1)):
                    recent=RefillBuffers.for_refill(recent,start,count,length)
                    ref=deck._window(record,reader,start,count)
                    partial=deck._window(record,reader,start,count,recent)
                    assert partial[0].obj is recent.program.obj
                    assert all(bytes(a)==bytes(b) for a,b in zip(ref,partial)),(start,count)
            print('PASS: direct partial WAV and FLAC refills through the last sample')
            print('PASS: staged WAV and FLAC windows across joins, wraps, partial preroll and zero tails')
            reader.cancel()
            del ref,candidate,scratch
            # Run the production cache loop with native synchronous publication.
            # The first window is staged. Three full refills share buffers and
            # the last partial second gets a fresh padded window.
            h=lib.pipeline_open();assert h
            large=NativeFileSource(SimpleNamespace(lib=lib,handle=h,policy={}),cache_frames=RATE*18)
            worker=FileDeck(large,lambda:Decoder(decoder_dir,sample_validator=large.samples_finite,pipe_reader=large.read_stereo))
            try:
                worker.load([long_path])
                wait(lambda:large.status().end==RATE*17)
                work=worker.snapshot()['work']
                assert work['load']['buffered_jobs']==1 and work['cache']['buffered_jobs']==4,work
                plain=FileTimeline(timeline.tracks)
                for seconds in (4,8,12,16):
                    begin=seconds*RATE
                    raw,groove=deck._window(plain,factory(),begin,min(CHUNK,RATE*17-begin))
                    for offset in (0,1,RATE-1):
                        sample=(C.c_float*4)()
                        assert lib.pipeline_cached(h,begin+offset,sample)
                        for ch in range(2):
                            assert sample[ch]==raw[offset*2+ch]
                            assert sample[ch+2]==groove[offset*2+ch]
                check_tempo_cache(worker,decoder_dir,deck)
                epoch=large.status().epoch
                worker.load([flac])
                wait(lambda:large.status().epoch!=epoch and large.status().end==RATE*17)
                assert large.tempo_read(factory(),epoch,0,4096) is None
                assert worker.tempo_samples(factory(),timeline.tracks[0],0,4096) is None
                check_tempo_cache(worker,decoder_dir,deck)
            finally:worker.close();lib.pipeline_close(h)
            # Neither track can supply a whole preroll + refill. After the
            # first turn, both directions can reuse the retained stereo PCM.
            pair=[]
            for i,rate in enumerate((44100,48000)):
                path=Path(td)/f'repeat-{i}.wav'
                tone(path,rate,rate*4+rate//2-379*i,frequency=613+i*137)
                pair.append(path)
            h=lib.pipeline_open();assert h
            cache=NativeFileSource(SimpleNamespace(lib=lib,handle=h,policy={}),cache_frames=RATE*32)
            worker=FileDeck(cache,lambda:Decoder(decoder_dir,sample_validator=cache.samples_finite,pipe_reader=cache.read_stereo))
            try:
                worker.configure(repeat='ALL',order='REVERSE')
                worker.load(pair)
                wait(lambda:cache.status().end-cache.status().first==cache.capacity)
                status=cache.status()
                check_tempo_cache(worker,decoder_dir)
                stats=worker.snapshot()['work']['cache']
                assert stats['repeat_jobs']>=3,stats
                scratch=RefillBuffers()
                reader=Decoder(decoder_dir,sample_validator=cache.samples_finite)
                for start in (status.first-CHUNK,status.end,status.first-CHUNK-471):
                    ref=worker._window(worker.playlist,reader,start,CHUNK)
                    joined=worker._window(worker.playlist,reader,start,CHUNK,scratch)
                    assert joined[0].obj is scratch.program.obj and not scratch.repeated
                    assert all(bytes(a)==bytes(b) for a,b in zip(ref,joined))
                    copied=worker._window(worker.playlist,reader,start,CHUNK,scratch,(cache,status,lambda:True))
                    assert scratch.repeated
                    assert all(bytes(a)==bytes(b) for a,b in zip(ref,copied))
                reader.cancel()
                worker.configure(repeat='SINGLE',order='FORWARD')
                wait(lambda:cache.status().epoch!=status.epoch and cache.status().end-cache.status().first==cache.capacity)
                check_tempo_cache(worker,decoder_dir)
                print('PASS: retained tempo PCM, epoch replacement, partial fallback and repeat policies')
                print('PASS: cross-track repeat reads, byte-identical raw and groove',stats['repeat_jobs'],stats['jobs'])
            finally:worker.close();lib.pipeline_close(h)
            paths=[]
            for i,rate in enumerate((44100,48000,96000,48000,44100,48000)):
                path=Path(td)/f'track-{i}.wav';tone(path,rate,rate*2,frequency=613+i*137);paths.append(path)
            reader=Decoder(decoder_dir,sample_validator=source.samples_finite)
            for loop in (FileTimeline((reader.probe(pair[0]),),'SINGLE'),
                         FileTimeline((reader.probe(paths[0]),),'SINGLE'),
                         FileTimeline(tuple(map(reader.probe,paths[:2])),'ALL','REVERSE')):
                for start in (loop.origin-1,loop.origin+RATE+19,loop.origin+RATE-19):
                    ref=deck._window(loop,reader,start,CHUNK)
                    tiled=deck._window(loop,reader,start,CHUNK,scratch)
                    assert tiled[0].obj is scratch.program.obj
                    assert all(bytes(a)==bytes(b) for a,b in zip(ref,tiled))
            reader.cancel()
            # Keep live held during a complete load. The staged record must not
            # take over until the hand is released; capture still advances.
            lib.pipeline_tick(handle,200);lib.deck_set(handle,10,1)
            deck.load(paths);time.sleep(.4);assert not source.status().mode
            lib.pipeline_tick(handle,50);lib.deck_set(handle,10,0)
            wait(lambda:deck.snapshot()['phase']=='READY');s=source.status();assert s.mode and s.total==RATE*12
            assert lib.pipeline_playing(handle)
            assert source.status().position==0
            lib.pipeline_tick(handle,8);assert source.status().position>0
            boundary=deck.snapshot();assert boundary['track_start']==0 and boundary['track_end']==RATE*2 and boundary['has_next']
            # Read the cross-track source and phase-encoded groove directly
            # from native retained cells against an independent full decode.
            decoder=factory();playlist=deck.playlist
            raw=playlist.read(decoder,0,RATE*5+CAPTURE_LAG);encoded=source.encode(raw)
            for frame in (0,1000,RATE*2-1,RATE*2,RATE*2+1):
                values=(C.c_float*4)()
                wait(lambda:lib.pipeline_cached(handle,frame,values))
                for ch in range(2):
                    assert abs(values[ch]-raw[frame*2+ch])<1e-7
                    assert abs(values[ch+2]-encoded[frame*2+ch])<1e-6
            # A stationary head near a former cache edge must settle, rather
            # than alternately decoding/evicting the two sides forever.
            assert source.seek(RATE*3.8)
            boundary=deck.snapshot();assert boundary['current']==1 and boundary['track_start']==RATE*2 and boundary['track_end']==RATE*4
            wait(lambda:source.status().first+source.capacity//4<=source.status().position<=source.status().end-source.capacity//4)
            time.sleep(.15);settled=counts[0];time.sleep(.35);assert counts[0]==settled
            assert source.seek(0);wait(lambda:source.status().first==0 and source.status().end>=RATE*2)
            original=deck.snapshot()['paths'];deck.load([Path(td)/'missing.wav'])
            wait(lambda:deck.snapshot()['phase']=='ERROR');assert source.status().mode and deck.snapshot()['paths']==original and lib.pipeline_playing(handle)
            # Operator-style selection is silent; confirmation seeks. A distant
            # track is prepared off the active cache and adopted once ready.
            deck.select(4);assert source.status().position==0;assert deck.seek_selected()
            wait(lambda:abs(source.status().position-RATE*8)<1)
            assert source.status().mode and not source.status().loading
            lib.deck_set(handle,10,1);before=source.status().position;lib.pipeline_tick(handle,200)
            assert source.status().position==before
            lib.deck_set(handle,10,0);deck.set_mode(False);assert not source.status().mode
            deck.set_mode(True);assert source.status().mode and source.status().position==before
            # Latest replacement wins and all retained metadata/PCM agree.
            deck.load(paths[:2]);deck.load(paths[3:])
            wait(lambda:deck.snapshot()['phase']=='READY' and len(deck.snapshot()['names'])==3)
            assert source.status().total==RATE*6 and source.status().position==0
            assert lib.pipeline_playing(handle)
            lib.pipeline_tick(handle,64);advanced=source.status().position;time.sleep(.4)
            assert source.status().position==advanced  # no duplicate queued adoption/reset
            # The renderer crosses repeated joins in continuous coordinates;
            # no UI tick or transport seek is needed at a cycle boundary.
            deck.configure(repeat='ALL')
            wait(lambda:deck.snapshot()['phase']=='READY' and deck.playlist.repeat=='ALL')
            repeating=deck.playlist;join=repeating.origin+repeating.unit.frames
            lib.pipeline_tick(handle,400)
            assert lib.pipeline_playing(handle)
            assert source.seek(join-128)
            wait(lambda:not source.status().loading)
            lib.pipeline_tick(handle,4)
            assert source.status().position>join and deck.snapshot()['current']==0
            assert deck.snapshot()['frames']==RATE*6 and deck.snapshot()['paths']==tuple(str(p) for p in paths[3:])
            truth=repeating.unit.read(decoder,0,repeating.unit.frames)
            program=array('f',truth[-RATE*4:]);program.extend(truth[:(RATE*2+CAPTURE_LAG)*2]);encoded=source.encode(program)
            for delta in (-1000,-1,0,1,1000):
                values=(C.c_float*4)();wait(lambda:lib.pipeline_cached(handle,join+delta,values))
                for ch in range(2):
                    assert abs(values[ch]-truth[((repeating.unit.frames+delta)%repeating.unit.frames)*2+ch])<1e-7
                    assert abs(values[ch+2]-encoded[(RATE*2+delta)*2+ch])<1e-6
            assert source.seek(join+128);lib.deck_set(handle,13,-2);lib.pipeline_tick(handle,4)
            assert source.status().position<join
            lib.deck_set(handle,13,1);assert source.seek(join+1000)
            deck.configure(repeat='SINGLE')
            wait(lambda:deck.snapshot()['phase']=='READY' and deck.playlist.repeat=='SINGLE')
            old=deck.playlist;position=source.status().position;deck.select(2)
            assert deck.playlist is old and source.status().position==position
            lib.deck_set(handle,10,1);assert deck.seek_selected();time.sleep(.25)
            assert deck.playlist is old and source.status().position==position
            lib.deck_set(handle,10,0)
            wait(lambda:deck.snapshot()['phase']=='READY' and deck.playlist is not old and deck.snapshot()['current']==2)
            repeated_track=deck.playlist.tracks[2].path
            deck.configure(order='REVERSE')
            wait(lambda:deck.snapshot()['phase']=='READY' and deck.playlist.order=='REVERSE')
            assert deck.snapshot()['current']==0 and deck.playlist.tracks[0].path==repeated_track
            assert deck.snapshot()['selected']==0
            deck.configure(order='RANDOM',seed=991)
            wait(lambda:deck.snapshot()['phase']=='READY' and deck.playlist.order=='RANDOM')
            order=deck.playlist.indices
            deck.configure(repeat='OFF')
            wait(lambda:deck.snapshot()['phase']=='READY' and deck.playlist.repeat=='OFF')
            assert deck.playlist.indices is order and deck.playlist.tracks[deck.snapshot()['current']].path==repeated_track
            unit=deck.playlist.unit
            deck.configure(repeat='ALL')
            wait(lambda:deck.snapshot()['phase']=='READY' and deck.playlist.repeat=='ALL')
            assert deck.playlist.unit is unit and deck.playlist.indices is order
            assert deck.playlist.tracks[deck.snapshot()['current']].path==repeated_track
            deck.configure(repeat='SINGLE',order='REVERSE');wait(lambda:deck.snapshot()['phase']=='READY')
            deck.load(paths[:2]);wait(lambda:deck.snapshot()['phase']=='READY' and deck.snapshot()['paths']==tuple(str(p) for p in paths[:2]))
            assert deck.snapshot()['current']==0 and deck.playlist.tracks[0].path==paths[1]
            # Even an inaudible member must pass the fingerprint check
            # before a repeat edit reuses the active ordering.
            old=deck.playlist;before=source.status().position
            with paths[0].open('ab') as changed:changed.write(b'changed')
            deck.configure(repeat='ALL')
            wait(lambda:deck.snapshot()['phase']=='ERROR')
            assert 'changed' in deck.snapshot()['error']
            assert deck.playlist is old and source.status().position==before
            decoder.cancel()
        print('PASS: asynchronous staged file adoption, held load/capture, raw/groove track joins, failed-load preservation, selected-track seek, source resume and latest replacement')
    finally:deck.close();lib.pipeline_close(handle)
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
