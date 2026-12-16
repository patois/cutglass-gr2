# SPDX-License-Identifier: MIT
import asyncio,json,hashlib,io,urllib.request
from pathlib import Path
from playwright.async_api import async_playwright
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'build/vinyl-lighting-v4'
async def main():
 async with async_playwright() as p:
  browser=await p.chromium.launch(headless=True);page=await browser.new_page(viewport={'width':1500,'height':1150});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  await page.goto('http://127.0.0.1:8777');await page.wait_for_function('window.losslessReady',timeout=120000)
  evidence=await page.evaluate('''async()=>{generation++;const angle=lastAngle;const rgba=contexts[1].getImageData(0,0,1024,600).data;const digest=await crypto.subtle.digest('SHA-256',rgba);return {angle,hash:Array.from(new Uint8Array(digest)).map(x=>x.toString(16).padStart(2,'0')).join('')}}''')
  raw=urllib.request.urlopen('http://127.0.0.1:8777/frame.png?theme=RISOGRAPH&option=3&full=1&size=12&black=0&angle='+str(evidence['angle'])).read();assert hashlib.sha256(Image.open(io.BytesIO(raw)).convert('RGBA').tobytes()).hexdigest()==evidence['hash']
  for motion in ('reverse','scratch','stop'):
   await page.select_option('#motion',motion);await page.wait_for_function('window.losslessReady',timeout=120000);await page.wait_for_timeout(200)
  await page.screenshot(path=str(OUT/'groove-study-browser.png'))
  for theme in ('SILVER','CLUB','RISOGRAPH','ORBITAL','8BIT'):
   await page.select_option('#theme',theme);await page.wait_for_function('window.losslessReady',timeout=120000);assert not await page.locator('#error').inner_text()
  await page.select_option('#theme','RISOGRAPH')
  await page.select_option('#quality','compare');await page.wait_for_function('window.losslessReady',timeout=120000)
  await page.select_option('#motion','forward');await page.wait_for_function('window.losslessReady',timeout=120000)
  await page.select_option('#motion','stop');await page.wait_for_function('window.losslessReady',timeout=120000)
  for size in ('7','10','12'):
   await page.select_option('#size',size);await page.wait_for_function('window.losslessReady',timeout=120000)
  await page.check('#black');await page.wait_for_function('window.losslessReady',timeout=120000)
  assert not errors,errors
  print(json.dumps(dict(lossless_png_exact=True,motions=['forward','reverse','scratch','stop'],quality_comparison=True,record_sizes=[7,10,12],black_vinyl=True,script_errors=errors,physical_validation=False)));await browser.close()
asyncio.run(main())
