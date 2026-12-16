#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import asyncio,hashlib,io,json,urllib.request
from pathlib import Path
from playwright.async_api import async_playwright
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'build/vinyl-lighting-v4'
async def main():
 async with async_playwright() as p:
  browser=await p.chromium.launch(headless=True);page=await browser.new_page(viewport={'width':1500,'height':1150});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  await page.goto('http://127.0.0.1:8776/?lossless=1');await page.wait_for_function('window.losslessReady===true',timeout=120000)
  await page.wait_for_timeout(250)
  evidence=await page.evaluate('''async()=>{generation++;const angle=lastAngle;const rgba=contexts[1].getImageData(0,0,1024,600).data;const digest=await crypto.subtle.digest('SHA-256',rgba);return {angle,hash:Array.from(new Uint8Array(digest)).map(x=>x.toString(16).padStart(2,'0')).join('')}}''')
  raw=urllib.request.urlopen('http://127.0.0.1:8776/frame.png?theme=RISOGRAPH&option=3&full=1&angle='+str(evidence['angle'])).read()
  expected=hashlib.sha256(Image.open(io.BytesIO(raw)).convert('RGBA').tobytes()).hexdigest();assert expected==evidence['hash'],(expected,evidence)
  await page.select_option('#motion','stop');await page.wait_for_function("document.querySelector('#stillB').naturalWidth===1024")
  for theme in ('SILVER','CLUB','CLASSIC','PAPER','NOIR','RISOGRAPH','8BIT'):
   old=await page.locator('#stillB').get_attribute('src');await page.select_option('#theme',theme);await page.wait_for_function('(old)=>document.querySelector("#stillB").src!==old',arg=old)
   assert not await page.locator('#error').inner_text()
  await page.select_option('#theme','SILVER');await page.wait_for_timeout(500);await page.screenshot(path=str(OUT/'lossless-silver.png'))
  await page.select_option('#theme','RISOGRAPH');await page.select_option('#motion','forward');await page.wait_for_function('window.losslessReady===true',timeout=120000)
  for motion in ('reverse','scratch'):
   await page.select_option('#motion',motion);await page.wait_for_function('window.losslessReady===true');await page.wait_for_timeout(200)
  await page.select_option('#motion','stop');await page.wait_for_timeout(500)
  assert not errors,errors
  result=dict(lossless_native_canvas_sha256=evidence['hash'],exact_png_agreement=True,original_angle=evidence['angle'],labels_checked=['SILVER','CLUB','CLASSIC','PAPER','NOIR'],motion_sampling=108,video_compression=False,script_errors=errors,physical_validation=False)
  (OUT/'lossless-browser-checks.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));await browser.close()
asyncio.run(main())
