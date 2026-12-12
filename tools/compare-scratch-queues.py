#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compare queue policies against fixed known gestures; opens no audio devices.

A successful exit means the measurement completed and the DEFAULT passed its
existing bounds, not that any shorter candidate is suitable for performance.
The declared queue phase and 64-frame transport are accounted for explicitly;
no correlation search chooses a favorable reference alignment.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
CASES=[{},dict(sign=-1),dict(jitter=True),dict(frequency=2,tone=4000),
       dict(frequency=7,amplitude=1400,tone=250),dict(orientation='TOP',focus='INNER',size=7),
       dict(orientation='LEFT',cycle=(192,576,480)),dict(orientation='HORIZONTAL',frequency=3,size=10)]
MODES=((False,False,False),(True,False,False),(True,True,False),(True,False,True),(True,True,True))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cc',default='cc',help='C11 compiler executable')
    parser.add_argument('--out',type=Path,required=True,help='Synthetic measurement JSON')
    args=parser.parse_args()
    spec=importlib.util.spec_from_file_location('queue_quality',ROOT/'tests/controller_audio.py')
    quality=importlib.util.module_from_spec(spec);spec.loader.exec_module(quality)
    profiles=[]
    with tempfile.TemporaryDirectory(prefix='cutglass-queue-') as scratch:
        for profile_index,(delay,reserve) in enumerate(((quality.LEAD*1000//quality.RATE,None),(24,12),(20,8))):
            executable=Path(scratch)/('queue-'+str(delay))
            defines=[] if reserve is None else ['-DDRAG_MIN_TIMELINE_DELAY=(RATE*'+str(delay)+'/1000)',
                                                  '-DDRAG_LEAD=(RATE*'+str(reserve)+'/1000)']
            subprocess.run([args.cc,'-std=c11','-O2','-Wall','-Wextra','-Werror',*defines,
                            str(ROOT/'tests/controller_audio.c'),'-o',str(executable),'-lm','-ldl','-pthread'],check=True)
            quality.LEAD=quality.RATE*delay//1000
            reports=[]
            for quantized,sparse,stabilized in MODES:
                for case in CASES:
                    report=quality.gesture(str(executable),quantized=quantized,change_only=sparse,
                                           stabilized=stabilized,validate=False,**case)
                    report['quality_failures']=quality.quality_failures(report,min(case.get('cycle',(384,480,576))))
                    reports.append(report)
            failures=[dict(case=i,gates=r['quality_failures']) for i,r in enumerate(reports) if r['quality_failures']]
            for i in range(16):
                direct,tracked=reports[8+i],reports[24+i]
                gates=[]
                if not tracked['position_rms']<direct['position_rms']*.95:gates.append('stabilized_position')
                if not tracked['pcm_rms']<direct['pcm_rms']*.995:gates.append('stabilized_pcm')
                if not (tracked['trajectory']['tracked']>0 and tracked['trajectory']['failures']==0):gates.append('tracker')
                if gates:failures.append(dict(case=24+i,gates=gates))
            profile=dict(timeline_ms=delay,reserve_ms=reserve,failures=failures,reports=reports)
            profiles.append(profile)
            print(json.dumps(dict(timeline_ms=delay,reserve_ms=reserve,cases=len(reports),failures=failures)),flush=True)
            if profile_index==0 and failures:raise RuntimeError('Default policy failed existing quality bounds')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(dict(sample_rate=48000,transport_frames=64,profiles=profiles),indent=2)+'\n')

if __name__=='__main__':main()
