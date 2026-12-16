#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import asyncio,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"build/vinyl-lighting-v3"
OUT.mkdir(exist_ok=True,parents=True)
from playwright.async_api import async_playwright
async def main():
 async with async_playwright() as p:
  browser=await p.chromium.launch(headless=True);page=await browser.new_page(viewport={'width':1500,'height':1100});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  await page.goto('http://127.0.0.1:8775');await page.wait_for_function("document.querySelector('#a').videoWidth===1024 && document.querySelector('#b').currentTime>0.1")
  assert not await page.locator('#error').inner_text()
  await page.screenshot(path=str(OUT/'browser-forward.png'))
  await page.select_option('#curve','2');await page.wait_for_timeout(300)
  await page.select_option('#curve','3');await page.wait_for_timeout(300)
  await page.select_option('#view','right');await page.select_option('#motion','reverse');await page.wait_for_timeout(1500)
  assert not await page.locator('#error').inner_text()
  await page.select_option('#motion','scratch');await page.wait_for_timeout(1500)
  assert not await page.locator('#error').inner_text()
  await page.select_option('#motion','stop');await page.wait_for_function("document.querySelector('#stillB').naturalWidth===1024")
  assert await page.locator('#a').evaluate('(v)=>v.paused')
  first=await page.locator('#stillB').get_attribute('src');await page.wait_for_timeout(600);assert first==await page.locator('#stillB').get_attribute('src')
  await page.locator('#angle').fill('-83');await page.locator('#angle').dispatch_event('input');await page.wait_for_function("document.querySelector('#status').textContent.includes('-83°')")
  await page.select_option('#left','1');await page.wait_for_timeout(750)
  await page.select_option('#quality','0');await page.wait_for_timeout(750)
  await page.select_option('#view','both');await page.screenshot(path=str(OUT/'browser-stationary.png'))
  await page.set_viewport_size({'width':390,'height':844});await page.wait_for_timeout(200)
  assert await page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
  assert not errors,errors
  result=dict(options=[1,2,3],qualities=['PERFORMANCE','FULL'],motions=['forward','reverse','scratch','stop'],decks=['blue','red','both'],stop_keeps_frame=True,negative_angle=True,responsive_widths=[390,1500],script_errors=errors,physical_validation=False)
  print(json.dumps(result));(OUT/"browser-checks.json").write_text(json.dumps(result,indent=2)+"\n")
  await browser.close()
asyncio.run(main())
