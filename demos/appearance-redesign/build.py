#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build the isolated review on a workstation/builder, never on the instrument.

Native Debian 12 ARM64: install python3-venv, cc, libsdl2-2.0-0, binutils,
ca-certificates and xz-utils in the builder. No root filesystem changes here.
"""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
ROOT=Path(__file__).resolve().parents[2]
FONT_URL='https://deb.debian.org/debian/pool/main/f/fonts-liberation2/fonts-liberation2_2.1.5-1_all.deb'
FONT_SHA256='35ffaa54f117e633e89a5da89af235a073b34dbe582726fbf6989568f7fd9bda'

def run(*args,**kwargs):subprocess.run(list(map(str,args)),check=True,**kwargs)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--serve',action='store_true');p.add_argument('--port',type=int,default=8772);a=p.parse_args()
    if not (3,10)<=sys.version_info[:2]<(3,14):raise SystemExit('Use Python 3.10–3.13 (Debian 12 supplies 3.11).')
    out=ROOT/'build/appearance-prototype';out.mkdir(exist_ok=True,parents=True)
    env=out/'review-venv';python=env/'bin/python'
    if not python.exists():run(sys.executable,'-m','venv',env)
    if shutil.which('uv'):run('uv','pip','install','--python',python,'numpy==2.2.6','Pillow==11.3.0')
    else:run(python,'-m','pip','install','numpy==2.2.6','Pillow==11.3.0')
    source=Path(__file__).parent
    run('cc','-std=c11','-O2','-Wall','-Wextra','-Werror','-shared','-fPIC',source/'lighting.c','-o',out/'lighting.dylib','-lm')
    run('cc','-std=c11','-O2','-Wall','-Wextra','-Werror',source/'check.c','-o',out/'check','-lm')
    run(out/'check')
    package=out/'fonts.deb'
    if not package.exists():
        with urllib.request.urlopen(FONT_URL,timeout=60) as response:package.write_bytes(response.read())
    if hashlib.sha256(package.read_bytes()).hexdigest()!=FONT_SHA256:raise ValueError('Font package checksum mismatch')
    fonts=out/'fonts';fonts.mkdir(exist_ok=True)
    with (out/'font-data.tar.xz').open('wb') as target:run('ar','-p',package,'data.tar.xz',stdout=target)
    run('tar','-xJf',out/'font-data.tar.xz','-C',fonts)
    cache=out/'theme-art'
    run(sys.executable,ROOT/'tools/prepare-theme-art.py','--output',cache)
    run(python,source/'prepare.py','--output',out/'assets','--cache',cache,'--fonts',fonts/'usr/share/fonts/truetype/liberation2','--library',out/'lighting.dylib')
    run(python,source/'check.py')
    run(python,source/'render.py','--gallery')
    if a.serve:run(python,source/'render.py','--port',a.port)
if __name__=='__main__':main()
