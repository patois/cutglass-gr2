#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build, render and mechanically inspect the source-verified manual."""
import hashlib
from importlib.metadata import version
import json
import re
from pathlib import Path
import subprocess
import sys

import fitz
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    out=ROOT/'dist/manual';out.mkdir(parents=True,exist_ok=True)
    assets=ROOT/'docs/manual/assets'
    provenance=json.loads((assets/'provenance.json').read_text())
    for section,base in (('sources',ROOT),('screens',assets)):
        for name,want in provenance[section].items():
            if sha(base/name)!=want:raise ValueError('Recapture stale manual screen input: '+name)
    manual=(ROOT/'docs/manual/MANUAL.md').read_text()
    figures=re.findall(r'^!\[(.+?)\]\(assets/([^/]+?\.png)\)$',manual,re.M)
    if {name for _,name in figures}!=set(provenance['screens']):
        raise ValueError('Manual and captured figures disagree')
    for _,name in figures:
        x,y,w,h=provenance['regions'][name]
        with Image.open(assets/name) as image:
            if x<0 or y<0 or x+w>1024 or y+h>600 or image.size!=(w,h):
                raise ValueError('Invalid figure dimensions: '+name)
    app_revision=subprocess.check_output(['git','log','-1','--format=%h','--','app'],cwd=ROOT,text=True).strip()
    pdf=out/'cutglass-gr2-manual.pdf'
    subprocess.run([sys.executable,str(ROOT/'skills/user-manual/scripts/manual_pdf.py'),
                    '--manual',str(ROOT/'docs/manual/MANUAL.md'),'--appendix',str(ROOT/'CONTROLS.md'),
                    '--revision',app_revision,'--output',str(pdf)],check=True)
    # A shorter regenerated edition must not retain pages from an older PDF.
    for pattern in ('page-*.png','sheet-*.png','detail-*.png'):
        for stale in out.glob(pattern):stale.unlink()
    document=fitz.open(pdf);text=[];bounds=[];images=[]
    for index,page in enumerate(document):
        text.append(page.get_text())
        for block in page.get_text('dict')['blocks']:
            if 'lines' not in block:continue
            for line in block['lines']:
                for span in line['spans']:
                    x0,y0,x1,y1=span['bbox']
                    if x0<35 or x1>page.rect.width-35 or y0<20 or y1>page.rect.height-12:
                        bounds.append(dict(page=index+1,text=span['text'],box=span['bbox']))
        path=out/f'page-{index+1:03}.png'
        page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(path)
        image=Image.open(path).convert('RGB');image.thumbnail((298,422))
        thumb=Image.new('RGB',(318,452),'#d9e0e4');thumb.paste(image,((318-image.width)//2,10))
        ImageDraw.Draw(thumb).text((12,435),f'Page {index+1}',fill='black');images.append(thumb)
    # Bounded batches keep contact sheets readable; full-page renders retain detail.
    for start in range(0,len(images),9):
        batch=images[start:start+9];sheet=Image.new('RGB',(954,452*((len(batch)+2)//3)),'white')
        for index,image in enumerate(batch):sheet.paste(image,((index%3)*318,(index//3)*452))
        sheet.save(out/f'sheet-{start//9+1:02}.png')
    extracted='\n'.join(text);(out/'manual.txt').write_text(extracted)
    if bounds:raise ValueError('PDF text crosses margins: '+json.dumps(bounds[:12]))
    if len(extracted)<10000 or len(document.get_toc())<10:raise ValueError('Missing searchable reference/outline')
    if 'Contents' not in extracted or 'First five minutes' not in extracted:raise ValueError('Missing manual contents')
    # Match each rendered illustration to the corresponding source pixels
    # and keep its explanation on the same page.
    rendered=[(i,item) for i,page in enumerate(document) for item in page.get_image_info(hashes=True)]
    if len(rendered)!=len(figures):raise ValueError('Missing or duplicated manual illustration')
    for (i,item),(caption,name) in zip(rendered,figures):
        with Image.open(assets/name) as image:
            if hashlib.md5(image.convert('RGB').tobytes(),usedforsecurity=False).digest()!=item['digest']:
                raise ValueError('Unexpected embedded pixels: '+name)
        if ' '.join(caption.split()) not in ' '.join(text[i].split()):
            raise ValueError('Missing caption on illustration page: '+name)
        x0,y0,x1,y1=item['bbox']
        if x0<35 or x1>document[i].rect.width-35 or y0<20 or y1>document[i].rect.height-40:
            raise ValueError('Figure crosses page margins: '+name)
    # ReportLab emits a link on the title and another on the page number.
    # PyMuPDF exposes Fit destinations as one-based strings, GoTo as zero-based ints.
    outline=document.get_toc()
    for depth,title,page in outline:
        if not 1<=page<=len(document) or ' '.join(title.split()) not in ' '.join(text[page-1].split()):
            raise ValueError('Bookmark misses its heading: '+title)
    links=[link for i in range(1,outline[0][2]-1) for link in document[i].get_links()]
    destinations=[int(link['page']) if isinstance(link['page'],str) else link['page']+1 for link in links]
    if destinations!=[page for depth,_,page in outline if depth<=2 for _ in range(2)]:
        raise ValueError('Contents links do not match the bookmarked chapters')
    files=[ROOT/'docs/manual/MANUAL.md',ROOT/'CONTROLS.md',ROOT/'PROFILE.md',ROOT/'profiles/starting-point.json',
           ROOT/'tools/build-manual.py',ROOT/'skills/user-manual/scripts/manual_pdf.py',ROOT/'docs/manual/requirements.txt',
           *sorted(assets.glob('*'))]
    report=dict(format=1,application_revision=app_revision,
                source_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                inputs={str(p.relative_to(ROOT)):sha(p) for p in files},
                dependencies={name:version(name) for name in ('reportlab','markdown-it-py','PyMuPDF','Pillow')},
                pdf_sha256=sha(pdf),pages=len(document),illustrations=len(figures),outline_entries=len(outline),contents_links=len(links),
                searchable_characters=len(extracted),text_bounds_pass=True,
                visual_review='Requires review of these generated pages; record reviewed PDF hash separately',
                physical_walkthrough='Pending; no hardware used by this build')
    (out/'manual-build.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key] for key in ('application_revision','pdf_sha256','pages','illustrations','outline_entries','text_bounds_pass')},indent=2))


if __name__=='__main__':main()
