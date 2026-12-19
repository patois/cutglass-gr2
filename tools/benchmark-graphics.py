#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compare native graphics bytes and compute cost; opens no display/audio/input.

Build baseline/candidate shared libraries from their source with the same
compiler and flags. Both must export the option4_* and retained-style APIs.
Results describe this compute-only process, never instrument FPS or latency.
"""
import argparse
import ctypes as C
import json
from pathlib import Path
import platform
import statistics
import time

MAXIMUM=9246
SIGNATURE=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int]*4


def prepare(path,normals=None):
    lib=C.CDLL(str(path.resolve()))
    for name in ('style_surface','deck_pressing_surface_vertices','option4_surface'):
        f=getattr(lib,name);f.argtypes=SIGNATURE;f.restype=C.c_int
    f=lib.option4_prepare;f.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_int];f.restype=C.c_int
    lib.option4_normals_size.restype=C.c_size_t
    if normals is not None:
        f=lib.option4_normals_import;f.argtypes=[C.c_void_p,C.c_size_t];f.restype=C.c_int
        assert f(normals,len(normals))
    pixels=(C.c_uint32*(248*248))()
    for theme in range(18):
        for deck in (0,1):
            for black in (0,1):
                for y in range(248):
                    for x in range(248):
                        r=40+(x*2+y+theme*3+deck)%180;g=30+(x+y*3+black*19)%200
                        pixels[y*248+x]=0xff000000|r<<16|g<<8|(r//2)
                assert lib.option4_prepare(theme,deck,black,pixels,248)
    if normals is None:
        normals=C.create_string_buffer(lib.option4_normals_size())
        f=lib.option4_normals_export;f.argtypes=[C.c_void_p,C.c_size_t];f.restype=C.c_int
        assert f(normals,len(normals))
    return lib,normals


def compare(baseline,candidate,runs):
    old,normals=prepare(baseline);new,_=prepare(candidate,normals)
    a=C.create_string_buffer(MAXIMUM*20);b=C.create_string_buffer(MAXIMUM*20);cases=0
    for name in ('style_surface','deck_pressing_surface_vertices','option4_surface'):
        before,after=getattr(old,name),getattr(new,name)
        for theme in range(18):
            for deck in (0,1):
                for radius in (87.3,125.4,150.8):
                    for black in (0,1):
                        for full in (0,1):
                            for angle in (0.,.713,-1.426,6.283185307179586,1000000.125):
                                for camera in ((512.,300.,1.3,1.1),(-83.25,117.5,.4,2.7)):
                                    args=(*camera,radius,angle,theme,deck,full,black)
                                    n=before(a,MAXIMUM,*args);m=after(b,MAXIMUM,*args)
                                    if n!=m or C.string_at(a,n*20)!=C.string_at(b,m*20):
                                        raise AssertionError((name,args,n,m))
                                    cases+=1
    rows=[]
    for name in ('deck_pressing_surface_vertices','option4_surface'):
        for full in (0,1):
            samples=[[],[]]
            for repeat in range(5):
                # Alternate execution order to reduce warm-up/order bias.
                for index in ((0,1) if repeat%2==0 else (1,0)):
                    fn=getattr((old,new)[index],name);output=(a,b)[index]
                    for i in range(8):fn(output,MAXIMUM,512,300,1.3,1.1,150.8,i*.013,0,0,full,0)
                    start=time.process_time()
                    for i in range(runs):fn(output,MAXIMUM,512,300,1.3,1.1,150.8,i*.013,0,0,full,0)
                    samples[index].append((time.process_time()-start)*1e6/runs)
            before,after=map(statistics.median,samples)
            rows.append(dict(function=name,quality='FULL' if full else 'PERFORMANCE',baseline_us=before,candidate_us=after,speedup=before/after))
    return dict(scope='Source-built compute-only process; no instrument FPS/audio/input measurement',platform=platform.platform(),exact_vertex_cases=cases,runs_per_sample=runs,samples=rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline',type=Path);parser.add_argument('candidate',type=Path)
    parser.add_argument('--runs',type=int,default=200);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if not 1<=args.runs<=100000:parser.error('runs must be 1..100000')
    report=compare(args.baseline,args.candidate,args.runs)
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
