# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded background decoding for a gapless, 48 kHz stereo virtual record.

This module never runs in the audio renderer. Each read is at most eight
seconds; the native record cache owns retention independently of file length.
"""
from array import array
from bisect import bisect_right
from dataclasses import dataclass
from fractions import Fraction
import ctypes as C
import json
import math
import mmap
import os
from pathlib import Path
import select
import signal
import struct
import subprocess
import sys
import threading

RATE=48000
EXTENSIONS=frozenset(('.wav','.wave','.aif','.aiff','.aifc','.flac','.mp3'))
MAX_READ=RATE*8

class DecodeError(ValueError):pass
class DecodeCancelled(DecodeError):pass

def audio_path(filename,media_root=None):
    path=Path(filename).expanduser().resolve(strict=True)
    if media_root is not None and not path.is_relative_to(media_root):
        raise DecodeError('Choose files inside /media')
    return path

def identity(path):return _fingerprint(path.stat())

def _fingerprint(s):
    return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns

def _pcm_prefix(channels):
    stride=2*channels
    return struct.pack('<8sIHHIIHH',b'WAVEfmt ',16,1,channels,RATE,RATE*stride,stride,16)

def _export_header(size,channels=2):
    return struct.pack('<4sI',b'RIFF',36+size)+_pcm_prefix(channels)+struct.pack('<4sI',b'data',size)

_PCM_PREFIXES={_pcm_prefix(n):n for n in (1,2)}
_MAX_PCM_OFFSET=44+65536

def _pcm_layout(stream,total):
    """Recognize a bounded PCM subset. Never scan for signatures in audio."""
    header=stream.read(44)
    if (len(header)!=44 or header[:4]!=b'RIFF' or
            struct.unpack_from('<I',header,4)[0]!=total-8):return None
    channels=_PCM_PREFIXES.get(header[8:36])
    if not channels:return None
    chunk=header[36:]
    offset=44
    for index in range(5):
        if len(chunk)!=8:return None
        kind,size=struct.unpack('<4sI',chunk)
        if kind==b'data':
            stride=2*channels
            if size and size%stride==0 and offset+size==total:
                return channels,size//stride,offset
            return None
        if index==4:return None
        offset+=size+(size&1)+8
        if offset>_MAX_PCM_OFFSET or offset>=total:return None
        if kind==b'LIST':
            if size<4 or stream.read(4)!=b'INFO':return None
        elif kind!=b'JUNK':return None
        stream.seek(offset-8)
        chunk=stream.read(8)

@dataclass(frozen=True)
class Track:
    path:Path
    source_rate:int
    source_frames:int
    channels:int
    frames:int
    fingerprint:tuple
    pcm16_wave:bool=False
    flac:bool=False
    pcm_offset:int=44
    @property
    def name(self):return self.path.name
    @property
    def export_layout(self):return self.channels==2 and self.pcm_offset==44 and self.direct_pcm16
    @property
    def direct_pcm16(self):
        size=self.frames*2*self.channels
        return (self.pcm16_wave and self.channels in (1,2) and self.source_rate==RATE
                and self.source_frames==self.frames and size<=0xffffffff-36
                and 44<=self.pcm_offset<=_MAX_PCM_OFFSET
                and self.fingerprint[2]==self.pcm_offset+size)

class _DecoderChild:
    """One reader owns wait/reap. Cancellation only signals a pinned child."""
    def __init__(self,spawn,args,bufsize):
        if any('\0' in arg for arg in args):raise ValueError('Embedded null byte')
        argv=(C.c_char_p*(len(args)+1))(*map(os.fsencode,args))
        self.lock=threading.Lock()
        self.result=None
        reader,writer=os.pipe()
        try:
            self.stdout=os.fdopen(reader,'rb',buffering=bufsize)
            try:
                self.pid=spawn(writer,argv)
                if self.pid<0:raise OSError(-self.pid,os.strerror(-self.pid))
                try:self.fd=os.pidfd_open(self.pid)
                except BaseException:
                    # No waiter has access to this child yet.
                    try:os.kill(self.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    os.waitpid(self.pid,0)
                    raise
            except BaseException:
                self.stdout.close()
                raise
        finally:os.close(writer)
    def _signal(self,sig):
        with self.lock:
            if self.fd is not None:
                try:signal.pidfd_send_signal(self.fd,sig)
                except ProcessLookupError:pass
    def terminate(self):self._signal(signal.SIGTERM)
    def kill(self):self._signal(signal.SIGKILL)
    def wait(self,timeout=None):
        if self.result is not None:return self.result
        if timeout is not None:
            poll=select.poll()
            poll.register(self.fd,select.POLLIN)
            if not poll.poll(math.ceil(timeout*1000)):
                raise subprocess.TimeoutExpired('decoder',timeout)
        _,status=os.waitpid(self.pid,0)
        self.result=os.waitstatus_to_exitcode(status)
        with self.lock:
            os.close(self.fd)
            self.fd=None
        return self.result

class Decoder:
    def __init__(self,directory=None,*,sample_validator=None,pipe_reader=None,pcm_reader=None,spawn=None):
        root=Path(directory) if directory is not None else Path(__file__).with_name('decoder')
        self.ffmpeg=root/'ffmpeg';self.ffprobe=root/'ffprobe'
        self.cancelled=threading.Event();self.lock=threading.Lock();self.processes=set()
        self.spawn=spawn
        self.tempo_samples=None
        self.reuse_tempo=False;self._tempo_space=None
        self.sample_validator=sample_validator
        self.pipe_reader=pipe_reader;self.pcm_reader=pcm_reader
    def tempo_buffer(self,frames):
        # The reader fills anonymous pages outside the interpreter lock.
        # Tiny loops need array multiplication and big-endian reads byteswap.
        if frames<RATE//4 or sys.byteorder!='little':return array('f',[0.])*(frames*2)
        if not self.reuse_tempo:
            return memoryview(mmap.mmap(-1,frames*8,flags=mmap.MAP_PRIVATE)).cast('f')
        if self._tempo_space is None:
            self._tempo_space=memoryview(mmap.mmap(-1,MAX_READ*8,flags=mmap.MAP_PRIVATE)).cast('f')
        return self._tempo_space[:frames*2]
    def cancel(self):
        self.cancelled.set()
        with self.lock:
            for p in self.processes:p.terminate()
    def _start(self,args,**kwargs):
        if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
        try:
            if self.spawn is None:
                p=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,**kwargs)
            else:p=_DecoderChild(self.spawn,args,kwargs.get('bufsize',-1))
        except OSError as err:
            if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled') from err
            raise DecodeError('Audio decoder is unavailable') from err
        # A newer request must be able to cancel while exec is still waiting
        # for storage. Register or retire the new child under the same policy.
        try:
            try:os.setpriority(os.PRIO_PROCESS,p.pid,getattr(self,'decoder_nice',10))
            except (AttributeError,OSError):pass
            with self.lock:
                if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
                self.processes.add(p)
        except BaseException:
            self._finish(p)
            raise
        return p
    def _finish(self,p):
        p.terminate()
        try:p.wait(timeout=3)
        except subprocess.TimeoutExpired:p.kill();p.wait()
        if p.stdout:p.stdout.close()
        with self.lock:self.processes.discard(p)
        if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
    def _metadata(self,path):
        p=self._start([str(self.ffprobe),'-v','error','-select_streams','a:0',
            '-show_entries','stream=codec_name,sample_rate,channels,duration_ts,time_base:format=format_name',
            '-of','json',str(path)])
        try:
            raw=p.stdout.read(65537)
            if len(raw)>65536:raise DecodeError('Audio metadata exceeds its limit')
            code=p.wait()
            if code:raise DecodeError('Cannot read this audio file')
            return json.loads(raw)
        except (ValueError,TypeError) as err:
            if isinstance(err,DecodeError):raise
            raise DecodeError('Invalid audio metadata') from err
        finally:self._finish(p)
    def _mp3_frames(self,path,time_base,rate):
        # Scan packet headers without decoding PCM. Duration includes codec
        # priming/padding; the side data gives the samples the decoder removes.
        p=self._start([str(self.ffprobe),'-v','error','-select_streams','a:0',
            '-show_packets','-show_entries','packet=duration:packet_side_data=skip_samples,discard_padding',
            '-of','compact=p=1:nk=0',str(path)])
        ticks=skip=padding=0;previous=None
        try:
            # Read bounded groups of complete packet reports. A long MP3
            # usually has one exact repeated line between its trim records.
            # Fold only identical groups, preserving all three sample counts.
            while block:=p.stdout.read1(8192):
                # ffprobe flushes packet reports individually. After a
                # partial read, let it fill more of the pipe instead of
                # waking Python for every compressed frame.
                if len(block)<8192 and self.cancelled.wait(.0003):
                    raise DecodeCancelled('File loading cancelled')
                if not block.endswith(b'\n'):block+=p.stdout.readline(16385)
                block=block.decode('ascii')
                if previous is not None:
                    copies=len(block)//len(previous)
                    if block==previous*copies:
                        ticks+=duration*copies;skip+=leading*copies;padding+=trailing*copies
                        continue
                for line in block.splitlines(keepends=True):
                    if len(line)>16384:raise DecodeError('Invalid MP3 packet metadata')
                    if line!=previous:
                        values={key.rsplit(':',1)[-1]:value for item in line.strip().split('|') if '=' in item for key,value in (item.split('=',1),)}
                        duration=0
                        if line.startswith('packet|'):
                            if 'duration' not in values:raise DecodeError('MP3 packet duration is unavailable')
                            duration=int(values['duration'])
                        leading=int(values.get('skip_samples',0));trailing=int(values.get('discard_padding',0))
                        previous=line
                    ticks+=duration;skip+=leading;padding+=trailing
            if p.wait():raise DecodeError('Cannot scan MP3 frames')
            count=ticks*time_base*rate-skip-padding
            if count.denominator!=1:raise DecodeError('MP3 sample duration is inconsistent')
            return int(count)
        finally:self._finish(p)
    def probe(self,filename,*,media_root=None):
        path=audio_path(filename,media_root)
        if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
        if not path.is_file() or path.suffix.lower() not in EXTENSIONS:raise DecodeError('Choose WAV, FLAC, AIFF or MP3 audio')
        before=identity(path)
        # Exact PCM lengths allow a frame count without a probe process.
        size=before[2]-44
        if path.suffix.lower() in ('.wav','.wave') and 0<size<=0xffffffff-36 and size%2==0:
            if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
            with path.open('rb',buffering=0) as stream:
                if _fingerprint(os.fstat(stream.fileno()))!=before:
                    raise DecodeError('Audio file changed while loading')
                layout=_pcm_layout(stream,before[2])
            if layout:
                if identity(path)!=before:raise DecodeError('Audio file changed while loading')
                if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
                channels,frames,offset=layout
                return Track(path,RATE,frames,channels,frames,before,pcm16_wave=True,pcm_offset=offset)
        meta=self._metadata(path)
        try:
            stream=meta['streams'][0];kind=meta['format']['format_name']
            if kind not in ('wav','aiff','flac','mp3'):raise DecodeError('Unsupported audio container')
            rate=int(stream['sample_rate']);channels=int(stream['channels']);clock=Fraction(stream['time_base'])
            if not 8000<=rate<=384000 or not 1<=channels<=32:raise DecodeError('Unsupported sample rate or channel count')
            count=self._mp3_frames(path,clock,rate) if kind=='mp3' else Fraction(stream['duration_ts'])*clock*rate
            if count<=0 or int(count)!=count:raise DecodeError('Audio sample count is unavailable')
            count=int(count);frames=(count*RATE+rate-1)//rate
            if frames>2**52:raise DecodeError('Audio timeline is too long')
        except (KeyError,IndexError,TypeError,ZeroDivisionError) as err:raise DecodeError('Audio sample duration is unavailable') from err
        if identity(path)!=before:raise DecodeError('Audio file changed while loading')
        return Track(path,rate,count,channels,frames,before,
                     pcm16_wave=kind=='wav' and stream.get('codec_name')=='pcm_s16le',
                     flac=kind=='flac' and stream.get('codec_name')=='flac')
    def read(self,track,start,count,*,into=None):
        if type(start) is not int or type(count) is not int or start<0 or count<0 or count>MAX_READ or start+count>track.frames:
            raise DecodeError('Invalid file window')
        if identity(track.path)!=track.fingerprint:raise DecodeError('Audio file changed; reload the playlist')
        if into is not None:
            if (not isinstance(into,memoryview) or into.format!='f' or into.ndim!=1 or
                    into.readonly or not into.c_contiguous or len(into)!=count*2):
                raise DecodeError('Invalid stereo decode buffer')
            if sys.byteorder!='little':raise DecodeError('Native decode buffer requires little endian')
        if not count:return array('f') if into is None else into
        return next(self._chunks(track,start,count,into))
    def _pcm16(self,track,start,count,into,tempo):
        # Revalidate the exact format before reading any samples.
        if not track.direct_pcm16:return None
        stride=2*track.channels
        if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
        with track.path.open('rb',buffering=0) as stream:
            if _fingerprint(os.fstat(stream.fileno()))!=track.fingerprint:
                raise DecodeError('Audio file changed; reload the playlist')
            if _pcm_layout(stream,track.fingerprint[2])!=(track.channels,track.frames,track.pcm_offset):return None
            stream.seek(track.pcm_offset+start*stride)
            result=into
            if result is None:result=self.tempo_buffer(count) if tempo else array('f',[0.])*(count*2)
            with memoryview(result) as samples:
                for i in range(0,count*2,RATE*2):
                    if not self.pcm_reader(stream,samples[i:i+RATE*2],track.channels):
                        raise DecodeError('Decoded audio length differs from the playlist')
                    if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
        if identity(track.path)!=track.fingerprint:raise DecodeError('Audio file changed; reload the playlist')
        return result
    def tempo_chunks(self,track):
        # With reuse_tempo, consume each view before advancing the iterator.
        # At most one process per analysis window. The caller advances
        # only after the next eight-second block has been admitted.
        for start in range(0,track.frames,2*MAX_READ):
            end=min(start+2*MAX_READ,track.frames)
            while start<end:
                if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
                if identity(track.path)!=track.fingerprint:raise DecodeError('Audio file changed; reload the playlist')
                frames=min(MAX_READ,end-start)
                samples=self.tempo_samples(self,track,start,frames) if self.tempo_samples else None
                if samples is None:
                    # Decode the entire remaining window on the first miss.
                    yield from self._chunks(track,start,end-start,tempo=True)
                    break
                if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
                if identity(track.path)!=track.fingerprint:raise DecodeError('Audio file changed; reload the playlist')
                yield samples
                del samples
                start+=frames
    def _chunks(self,track,start,count,into=None,*,tempo=False):
        if self.pcm_reader and sys.byteorder=='little' and track.pcm16_wave:
            first=self._pcm16(track,start,min(MAX_READ,count),into,tempo)
            if first is not None:
                yield first
                del first
                if count>MAX_READ:
                    tail=count-MAX_READ
                    yield self.read(track,start+MAX_READ,tail,into=self.tempo_buffer(tail))
                return
        # PCM needs no decoder priming. At 44.1 kHz each tenth of a
        # second aligns exactly with both clocks. Keep at least 100 ms
        # for the resampler. FLAC frames also decode independently.
        # Seeking into a short final FLAC block can yield different tail
        # samples. Keep the original seek for at least one maximum block.
        short_seek=(track.pcm16_wave and track.source_rate==44100 and track.channels in (1,2)) or (
            track.flac and track.source_rate%10==0 and (track.frames-start)*track.source_rate>65535*RATE)
        step=RATE//10 if short_seek else RATE
        seek=max(0,start//step-1)*step
        offset=start-seek
        # Explicit zero extension lets the resampler drain even for a record
        # shorter than its kernel. Trim keeps that extension off the timeline.
        mono='pan=stereo|c0=c0|c1=c0,' if track.channels==1 else ''
        filters=mono+f'apad=pad_len=4096,aresample={RATE}:filter_size=64:phase_shift=10:cutoff=0.96,atrim=start_sample={offset}:end_sample={offset+count},asetpts=N/SR/TB'
        args=[str(self.ffmpeg),'-v','error','-nostdin','-threads','1','-filter_threads','1']
        if seek:args+=['-ss',str(seek/RATE) if short_seek else str(seek//RATE)]
        # Small raw packets can make FFmpeg lose the timestamp when it
        # seeks across large FLAC blocks. Keep this demuxer option local.
        if track.flac and seek:args+=['-raw_packet_size','32768']
        args+=['-i',str(track.path),'-map','0:a:0','-vn','-sn','-dn','-af',filters,
               '-ac','2','-ar',str(RATE),'-c:a','pcm_f32le','-f','f32le','pipe:1']
        p=self._start(args,bufsize=0) if self.pipe_reader else self._start(args)
        try:
            while count:
                # The pipe backpressures FFmpeg while the analyzer is paused.
                # Never allocate an entire 16-second region in Python.
                frames=min(count,MAX_READ)
                result=into
                if result is None:result=self.tempo_buffer(frames) if tempo else array('f',[0.])*(frames*2)
                complete=(self.pipe_reader(p.stdout,result) if self.pipe_reader else
                          p.stdout.readinto(result)==frames*8)
                if not complete:
                    raise DecodeError('Decoded audio length differs from the playlist')
                if sys.byteorder!='little':result.byteswap()
                valid=self.sample_validator(result) if self.sample_validator is not None else all(math.isfinite(value) for value in result)
                if not valid:raise DecodeError('Audio contains non-finite samples')
                count-=frames
                if not count:break
                # A path can change while the child holds the old file open.
                # Check both before exposing a chunk and on resuming the pipe.
                if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
                if identity(track.path)!=track.fingerprint:raise DecodeError('Audio file changed; reload the playlist')
                yield result
                del result
                if self.cancelled.is_set():raise DecodeCancelled('File loading cancelled')
                if identity(track.path)!=track.fingerprint:raise DecodeError('Audio file changed; reload the playlist')
            if p.stdout.read(1) or p.wait():raise DecodeError('Decoded audio length differs from the playlist')
        finally:
            # Release a writer blocked by an abandoned half-window before
            # waiting for process exit. Only this reader owns the pipe.
            if count:p.stdout.close()
            self._finish(p)
        if identity(track.path)!=track.fingerprint:raise DecodeError('Audio file changed; reload the playlist')
        yield result


class Playlist:
    """Immutable track offsets; no PCM allocation proportional to total length."""
    def __init__(self,tracks):
        self.tracks=tuple(tracks)
        if not self.tracks:raise DecodeError('The playlist is empty')
        self.starts=[];length=0
        for track in self.tracks:
            self.starts.append(length);length+=track.frames
        if length>2**52:raise DecodeError('Playlist timeline is too long')
        self.starts=tuple(self.starts);self.frames=length
        self.paths=tuple(str(t.path) for t in self.tracks);self.names=tuple(t.name for t in self.tracks)
    def track_at(self,frame):return max(0,min(len(self.tracks)-1,bisect_right(self.starts,frame)-1))
    def read(self,decoder,start,count,*,current=None):
        if type(start) is not int or type(count) is not int or start<0 or count<0 or count>MAX_READ or start+count>self.frames:
            raise DecodeError('Invalid playlist window')
        output=array('f');end=start+count
        while start<end:
            if current and not current():raise DecodeCancelled('File loading cancelled')
            index=self.track_at(start);track=self.tracks[index];offset=start-self.starts[index]
            n=min(end-start,track.frames-offset)
            chunk=decoder.read(track,offset,n)
            if n==count:return chunk
            output.extend(chunk);start+=n
        return output
