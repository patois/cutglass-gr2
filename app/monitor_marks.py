# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Read-only cue and playlist landmarks in the waveform's source coordinates."""
from bisect import bisect_left
from functools import lru_cache
import math
import struct
import ctypes


def track_marks(layout,first,last,pixels):
    """Keep the first boundary in each four-pixel bin, even for tiny loops."""
    if not layout or last<=first or pixels<1:return ()
    starts,unit,total,repeating,single=layout
    if not starts or unit<=0 or total<=0:return ()
    marks=[];cursor=max(0,first);width=(last-first)*4/pixels
    for _ in range(math.ceil(pixels/4)+2):
        if cursor>last or cursor>total:break
        cycle=int(cursor//unit) if repeating else 0
        index=bisect_left(starts,cursor-cycle*unit)
        if index==len(starts):cycle+=1;index=0
        position=cycle*unit+starts[index]
        if not repeating and cycle:position=total
        if position>total:position=total
        if position>last:break
        label='END' if position==total else 'LOOP' if single is not None else 'T'+str(index+1)
        marks.append((position,label))
        if position==total:break
        bucket=math.floor((position-first)/width)
        cursor=max(position+1,first+(bucket+1)*width)
    return tuple(marks)


def dashes(axis,start,end,vertical):
    for cross in range(start,end,5):
        size=min(2,end-cross)
        yield (cross,axis,size,1) if vertical else (axis,cross,1,size)


@lru_cache(maxsize=1024)
def packed_boundary(axis,start,end,vertical):
    # A boundary only moves along the time axis. Share its SDL_Rect
    # bytes across frames, independent of track identity and color.
    return b''.join(struct.pack('@4i',*rect) for rect in dashes(axis,start,end,vertical))


def draw_boundaries(d,axes,start,end,vertical,color):
    if not axes:return
    if hasattr(d,'native_rects'):
        from display import Rect
        raw=b''.join(packed_boundary(axis,start,end,vertical) for axis in axes)
        count=len(raw)//ctypes.sizeof(Rect)
        d.native_rects((Rect*count).from_buffer_copy(raw),count,color)
    else:
        for axis in axes:
            for rect in dashes(axis,start,end,vertical):d.rect(*rect,color)


def draw_marks(d,deck,wave,frames,left,top,right,bottom,t,vertical=False):
    """Use the same locked native snapshot as the peaks; never capture touch."""
    length=(bottom-top) if vertical else (right-left)
    if length<1 or frames<1:return
    first=wave.vinyl_head-frames/2;last=first+frames
    valid=bool(getattr(wave,'cue_valid',False));cue=getattr(wave,'cue_position',0)
    if not math.isfinite(cue):valid=False
    cue_axis=(top if vertical else left)+(cue-first)/frames*length if valid else None
    cue_label_axis=max(top if vertical else left,min(bottom if vertical else right,cue_axis)) if valid else None
    info=deck.file_info;marks=()
    if getattr(wave,'file_mode',False) and info['mode'] and info.get('epoch')==getattr(wave,'file_epoch',None):
        marks=track_marks(info.get('boundary_layout'),first,last,int(length))
    axes=[];labels=[];next_label=-math.inf
    for position,label in marks:
        axis=(top if vertical else left)+(position-first)/frames*length
        axis=max(top if vertical else left,min((bottom if vertical else right)-1,int(axis)))
        axes.append(axis)
        if axis>=next_label and len(labels)<8 and (cue_label_axis is None or abs(axis-cue_label_axis)>28):
            labels.append((axis,label));next_label=axis+(18 if vertical else 64)
    if axes:draw_boundaries(d,axes,int(left if vertical else top),int(right if vertical else bottom),vertical,t['dim'])
    for axis,label in labels:
        if vertical:d.text(left+2,min(bottom-7,axis+2),label[:max(1,int((right-left-4)//6))],t['dim'],1)
        else:d.text(max(left,min(right-len(label)*6,axis+2)),top+1,label,t['dim'],1)
    if not valid:return
    color=t['accent']
    if vertical:
        axis=max(top+1,min(bottom-2,cue_axis))
        if first<=cue<=last:
            d.rect(left,axis-1,right-left,2,color)
            d.text(left+2,max(top,min(bottom-7,axis+3)),'CUE',color,1)
        else:
            center=(left+right)/2;sign=1 if cue<first else -1
            d.line([(center-3,axis+sign*4),(center,axis),(center+3,axis+sign*4)],color)
            d.text(left+2,top+7 if cue<first else bottom-14,'CUE',color,1)
    else:
        axis=max(left+1,min(right-2,cue_axis))
        if first<=cue<=last:
            d.rect(axis-1,top,2,bottom-top,color)
            d.text(max(left,min(right-18,axis+3)),bottom-7,'CUE',color,1)
        else:
            sign=1 if cue<first else -1;center=(top+bottom)/2
            d.line([(axis+sign*4,center-3),(axis,center),(axis+sign*4,center+3)],color)
            label='CUE <' if cue<first else '> CUE'
            d.text(left+7 if cue<first else right-37,bottom-7,label,color,1)
