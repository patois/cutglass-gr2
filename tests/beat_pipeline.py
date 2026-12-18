# SPDX-License-Identifier: MIT
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from tempo import estimate
rows=subprocess.check_output([sys.argv[1]],text=True).splitlines()
assert len(rows)==4
for name,row,native,expected in zip(('capture','vinyl at 45 RPM'),rows[::2],rows[1::2],(90,121.5)):
    bpm,confidence=estimate([float(x) for x in row.split()])
    assert bpm is not None and abs(bpm-expected)<1,(name,bpm,expected)
    native_bpm,native_confidence=map(float,native.split())
    assert abs(native_bpm-expected)<1 and native_confidence>.32,(name,native_bpm,native_confidence)
    print(f'Synthetic PCM / independent {name} beat path: {bpm:.2f} BPM, confidence {confidence:.3f}')
