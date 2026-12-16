#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Optional Playwright checks of the isolated review; no physical claims."""
import argparse
import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright
THEMES=('SILVER','CLUB','CLASSIC','EMBER','ARCTIC','PLUM','SIGNAL','DESERT','PAPER','NOIR','DUB','BAUHAUS','RISOGRAPH','ORBITAL','INDUSTRIAL','ARCADE','SUGAR','8BIT')
MONITORS=('OFF','HORIZONTAL L/R','HORIZONTAL STACKED','VERTICAL LEFT','VERTICAL RIGHT','VERTICAL L/R')

async def main(url,out):
    out.mkdir(exist_ok=True,parents=True)
    async with async_playwright() as p:
        browser=await p.chromium.launch(headless=True)
        page=await browser.new_page(viewport={'width':1500,'height':1000},device_scale_factor=1)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        await page.goto(url)
        await page.wait_for_function("document.querySelector('#performance').naturalWidth===1024")
        async def change(id,value):
            previous=await page.locator('#status').inner_text()
            await page.select_option('#'+id,str(value))
            await page.wait_for_function('(s)=>document.querySelector("#status").textContent!==s',arg=previous)
            assert not await page.locator('#error').inner_text()
        for i,theme in enumerate(THEMES):
            if i:await change('theme',theme)
            await change('size',(12,10,7)[i%3])
            await change('monitor',MONITORS[i%6])
            await change('deck',i%2)
            await change('view','single' if i%2 else 'combined')
            for held in (1,2,3,0):await change('held',held)
            dimensions=await page.locator('#performance').evaluate('(im)=>({w:im.getBoundingClientRect().width,h:im.getBoundingClientRect().height,nw:im.naturalWidth,nh:im.naturalHeight})')
            assert dimensions['nw']==1024 and dimensions['nh']==600
            assert abs(dimensions['w']/dimensions['h']-1024/600)<.01
            if theme in ('SILVER','SUGAR','RISOGRAPH','ORBITAL','8BIT'):
                await page.screenshot(path=str(out/(theme.lower()+'.png')))
        await change('view','combined');await change('size',12);await change('monitor','OFF')
        for motion in ('forward','reverse','scratch'):
            await change('motion',motion)
            await page.wait_for_timeout(500)
            assert not await page.locator('#error').inner_text()
            await change('motion','stop')
        await page.locator('#black').check()
        previous=await page.locator('#status').inner_text();await change('theme','SUGAR')
        await page.screenshot(path=str(out/'black.png'))
        await page.set_viewport_size({'width':390,'height':844})
        await page.wait_for_timeout(100)
        assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        await page.screenshot(path=str(out/'narrow.png'))
        response=await page.request.get(url+'/frame.png?full=9')
        assert response.status==400
        assert not errors,errors
        await browser.close()
    result={'schemes':18,'held_states_per_scheme':4,'sizes_exercised':[7,10,12],'monitor_layouts_exercised':list(MONITORS),'motions_exercised':['stationary','forward','reverse','scratch'],'responsive_widths':[390,1500],'script_errors':errors,'instrument_performance_claim':False}
    (out/'checks.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--url',default='http://127.0.0.1:8772');p.add_argument('--output',type=Path,default=Path('build/appearance-prototype/browser-checks'));a=p.parse_args();asyncio.run(main(a.url,a.output))
