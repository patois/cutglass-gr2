# SPDX-License-Identifier: MIT
"""Check real chunked cache publication, including prepends and ring wrap."""
from array import array
import ctypes as C
from pathlib import Path
import sys
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_deck import NativeFileSource
from playlist import DecodeCancelled


def value(frame,ch,groove=False):
    return C.c_float(((frame*(29 if groove else 17)+ch*(7 if groove else 11))%997)/(5000 if groove else 10000)).value


def buffers(start,count):
    raw=array('f',(value(frame,ch) for frame in range(start,start+count) for ch in range(2)))
    groove=(C.c_float*(count*2))(*(value(frame,ch,True) for frame in range(start,start+count) for ch in range(2)))
    return raw,groove


def main(library):
    lib=C.CDLL(str(Path(library).resolve()));p=C.c_void_p
    for name,args,result in (('pipeline_open',[],p),('pipeline_close',[p],None),('pipeline_cached',[p,C.c_uint64,p],C.c_int)):
        f=getattr(lib,name);f.argtypes=args;f.restype=result
    handle=lib.pipeline_open();assert handle
    source=NativeFileSource(SimpleNamespace(lib=lib,handle=handle,policy={'total_bytes':2*1024**3}),cache_frames=8192)
    stage=None
    def verify(first,end):
        status=source.status();assert (status.first,status.end)==(first,end),(status.first,status.end,first,end)
        # A contended first attempt must return a fresh blocking read.
        original=source._try_status
        try:
            source._try_status=lambda *_:False
            fallback=source.status()
        finally:source._try_status=original
        assert all(getattr(status,k)==getattr(fallback,k) for k,_ in status._fields_)
        for frame in range(first,end):
            out=(C.c_float*4)();assert lib.pipeline_cached(handle,frame,out)
            assert tuple(out)==tuple(value(frame,ch,g) for g in (False,True) for ch in range(2)),frame
    try:
        stage=source.stage(100000,7000)
        source.publish(7000,*buffers(7000,2000),stage=stage)
        epoch=source.adopt(stage,True,8000,True,stop=True);assert epoch;stage=None
        verify(7000,9000)
        source.publish(5463,*buffers(5463,1537),epoch=epoch);verify(5463,9000)
        source.publish(9000,*buffers(9000,2049),epoch=epoch);verify(5463,11049)
        source.publish(1366,*buffers(1366,4097),epoch=epoch);verify(1366,9558)
        calls=[0]
        def current():calls[0]+=1;return calls[0]==1
        try:source.publish(341,*buffers(341,1025),epoch=epoch,current=current)
        except DecodeCancelled:pass
        else:raise AssertionError('Cancelled prepend accepted')
        assert calls[0]==2;verify(1365,9557)
        try:source.publish(9557,*buffers(9557,513),epoch=epoch-1)
        except DecodeCancelled:pass
        else:raise AssertionError('Stale epoch accepted')
        verify(1365,9557)
        # Optimized publication reduces Python/native crossings while retaining
        # the same native cells, reverse prepend order and bounded cancellation.
        stage=source.stage(100000,50000,((0,1000),2000))
        source.publish_window(50000,*buffers(50000,8192),stage=stage)
        epoch=source.adopt(stage,True,51000,True,stop=True);assert epoch;stage=None
        verify(50000,58192)
        calls[0]=0
        try:source.publish_window(58192,*buffers(58192,8193),epoch=epoch,current=current)
        except DecodeCancelled:pass
        else:raise AssertionError('Cancelled batched append accepted')
        assert calls[0]==2;verify(58192,66384)
        calls[0]=0
        try:source.publish_window(49999,*buffers(49999,8193),epoch=epoch,current=current)
        except DecodeCancelled:pass
        else:raise AssertionError('Cancelled batched prepend accepted')
        assert calls[0]==2;verify(58191,66383)
        try:source.publish_window(66383,*buffers(66383,8192),epoch=epoch-1)
        except DecodeCancelled:pass
        else:raise AssertionError('Stale batched epoch accepted')
        verify(58191,66383)
        copy=array('f',[0])*16384
        source.repeat_read(epoch,2000,58191,copy,lambda:True)
        assert copy==buffers(58191,8192)[0]
        for token,unit,start in ((epoch-1,2000,58191),(epoch,1000,58191),
                                 (epoch,2000,58190),(epoch,2000,58192)):
            try:source.repeat_read(token,unit,start,copy,lambda:True)
            except DecodeCancelled:pass
            else:raise AssertionError('Invalid repeat read accepted')
        calls[0]=0
        try:source.repeat_read(epoch,2000,58191,array('f',[0])*16386,current)
        except DecodeCancelled:pass
        else:raise AssertionError('Cancelled repeat read accepted')
        assert calls[0]==2
        verify(58191,66383)
        print('PASS: staged append, active prepend/append, partial chunks, bidirectional ring eviction, cancellation and stale-epoch preservation; every retained raw/groove sample')
    finally:
        if stage:source.discard(stage)
        lib.pipeline_close(handle)


if __name__=='__main__':main(sys.argv[1])
