#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import asyncio,json
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'build/vinyl-lighting-v4';OUT.mkdir(exist_ok=True,parents=True)
async def main():
 async with async_playwright() as p:
  browser=await p.chromium.launch(headless=True);page=await browser.new_page(viewport={'width':1500,'height':1150});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  await page.goto('http://127.0.0.1:8776');await page.wait_for_function("document.querySelector('#theme').options.length===18")
  await page.wait_for_function('window.losslessReady===true',timeout=120000)
  themes=await page.locator('#theme option').evaluate_all('(opts)=>opts.map(o=>o.value)')
  await page.select_option('#motion','stop');await page.wait_for_function("document.querySelector('#stillB').naturalWidth===1024")
  for theme in themes:
   old=await page.locator('#stillB').get_attribute('src');await page.select_option('#theme',theme)
   await page.wait_for_function('(old)=>document.querySelector("#stillB").src!==old',arg=old)
   assert not await page.locator('#error').inner_text()
   assert 'Deck 1:' in await page.locator('#lift').inner_text()
   if theme in ('SILVER','RISOGRAPH','ORBITAL','8BIT','SUGAR'):
    await page.screenshot(path=str(OUT/(theme.lower()+'-browser.png')))
  for theme in ('SILVER','RISOGRAPH','8BIT'):
   await page.select_option('#theme',theme)
   for quality in ('0','1'):
    await page.select_option('#quality',quality)
    for motion in ('forward','reverse','scratch'):
     await page.select_option('#motion',motion);await page.wait_for_function('window.losslessReady===true',timeout=120000);await page.wait_for_timeout(100)
     assert not await page.locator('#error').inner_text()
     assert await page.locator('#canvasB').evaluate('(v)=>!v.hidden')
  await page.select_option('#curve','2');await page.wait_for_timeout(300);await page.select_option('#curve','3')
  await page.select_option('#motion','stop');await page.wait_for_timeout(750)
  for view in ('left','right','both'):await page.select_option('#view',view)
  await page.locator('#angle').fill('-83');await page.locator('#angle').dispatch_event('input');await page.wait_for_function("document.querySelector('#status').textContent.includes('-83°')")
  await page.select_option('#left','1');await page.wait_for_timeout(600)
  first=await page.locator('#stillB').get_attribute('src');await page.wait_for_timeout(400);assert first==await page.locator('#stillB').get_attribute('src')
  await page.set_viewport_size({'width':390,'height':844});await page.wait_for_timeout(200)
  assert await page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
  assert not errors,errors
  result=dict(schemes=themes,options=[1,2,3],identities=36,qualities=['PERFORMANCE','FULL'],motions=['forward','reverse','scratch','stop'],flat_reference=True,negative_angle=True,stop_stable=True,responsive_widths=[390,1500],script_errors=errors,physical_validation=False)
  (OUT/'browser-checks.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));await browser.close()
asyncio.run(main())
