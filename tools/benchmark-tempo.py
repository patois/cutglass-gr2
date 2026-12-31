# SPDX-License-Identifier: MIT
"""Private annotated-corpus runner; keep manifests/audio/results outside source.

Uses the locally source-built engine/decoder. External baseline predictions
are optional JSON lists of {id, bpm}; no external library or model is imported.
"""
import argparse
import ctypes as C
import json
import math
from pathlib import Path
import resource
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from playlist import Decoder,RATE,MAX_READ
from tempo_analysis import Analyzer,TrackEvidence,ANALYZER_VERSION
from live_tempo import LiveTempoLock


def metrics(rows,tolerance=.04):
    known=[r for r in rows if r['estimated'] is not None]
    def correct(r,ratios):return any(abs(r['estimated']-r['reference']*ratio)<=r['reference']*ratio*tolerance for ratio in ratios)
    return dict(tracks=len(rows),coverage=len(known)/len(rows) if rows else 0,
                strict=sum(correct(r,(1,)) for r in known)/len(rows) if rows else 0,
                octave_tolerant=sum(correct(r,(.5,1,2)) for r in known)/len(rows) if rows else 0,
                mean_absolute_bpm_error=sum(abs(r['estimated']-r['reference']) for r in known)/len(known) if known else None)


def analyze(lib,decoder,row,live=False,whiten=False):
    track=decoder.probe(row['path']);evidence=TrackEvidence();tracker=LiveTempoLock() if live else None
    position=last=0;first=None;contour=[];value=None;confidence=0
    wall=time.monotonic();cpu=time.process_time()
    with Analyzer(lib,whiten=whiten) as analyzer:
        analyzer.live=live
        paced=bool(live and analyzer.model)
        while position<track.frames:
            count=min(RATE//2 if live else MAX_READ,track.frames-position)
            analyzer.push(decoder.read(track,position,count));position+=count
            if live:
                # push() has no capture cursor. Preserve source time for the
                # asynchronous LIVE request cadence and model-evidence age.
                analyzer.cursor[0]=position
                if paced:time.sleep(max(0.,wall+position/RATE-time.monotonic()))
            if live or position-last>=RATE*16 or position==track.frames:
                result=analyzer.result();last=position
                if live:value,confidence=tracker.observe(result,position/RATE,analyzer.epoch)
                else:evidence.add(result);value,confidence=evidence.result()
                if value and first is None:first=position/RATE
                contour.append(dict(seconds=position/RATE,bpm=value,confidence=confidence,ambiguity=result['ambiguity'],locked=tracker.locked if live else False))
    return dict(id=row['id'],split=row['split'],reference=row['bpm'],estimated=value,confidence=confidence,
                first_estimate_context_seconds=first,wall_seconds=time.monotonic()-wall,replay_paced=paced,
                cpu_seconds=time.process_time()-cpu,contour=contour)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path,help='JSON list: opaque id, path, bpm, split (development/held-out)')
    parser.add_argument('--library',type=Path,required=True);parser.add_argument('--decoder',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True);parser.add_argument('--baseline',type=Path,action='append',default=[])
    parser.add_argument('--live',action='store_true',help='Causal half-second LIVE replay; real-time paced when a model worker is present');parser.add_argument('--whiten',action='store_true')
    args=parser.parse_args();rows=json.loads(args.manifest.read_text());seen=set()
    for row in rows:
        if row['id'] in seen or row['split'] not in ('development','held-out') or not math.isfinite(row['bpm']) or not 30<=row['bpm']<=300:raise ValueError('Invalid corpus annotation')
        seen.add(row['id'])
    lib=C.CDLL(str(args.library.resolve()));results=[]
    decoder=Decoder(args.decoder)
    try:
        for row in rows:results.append(analyze(lib,decoder,row,args.live,args.whiten))
    finally:decoder.cancel()
    splits={split:metrics([r for r in results if r['split']==split]) for split in ('development','held-out')}
    baselines=[]
    for path in args.baseline:
        predictions={r['id']:r['bpm'] for r in json.loads(path.read_text())}
        comparison=[dict(r,estimated=predictions.get(r['id'])) for r in results]
        if any(r['estimated'] is not None and (not math.isfinite(r['estimated']) or r['estimated']<=0) for r in comparison):raise ValueError('Invalid baseline tempo')
        baselines.append({split:metrics([r for r in comparison if r['split']==split]) for split in splits})
    # No filenames/paths/recording data are copied into the report.
    output=dict(analyzer=ANALYZER_VERSION,whiten=args.whiten,mode='causal-replay' if args.live else 'file',
                tolerance=.04,summary=splits,baselines=baselines,tracks=results,
                process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))
    args.output.write_text(json.dumps(output,indent=2)+'\n');print(json.dumps(splits,indent=2))


if __name__=='__main__':main()
