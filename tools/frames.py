# usage: frames.py prefix "<setup js (FAST)>" "<action js (slow)>" n step_ms
import sys,asyncio
from playwright.async_api import async_playwright
pre,setup,action=sys.argv[1],sys.argv[2],sys.argv[3];n=int(sys.argv[4]);step=int(sys.argv[5])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport={'width':1280,'height':720})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.add_init_script('window.__FAST=1')
    await pg.goto('http://127.0.0.1:8123/index.html');await pg.evaluate('localStorage.clear()');await pg.reload();await pg.wait_for_timeout(300)
    await pg.evaluate('async()=>{'+setup+'}');await pg.wait_for_timeout(200)
    await pg.evaluate('()=>{window.__FAST=0;setTimeout(async()=>{'+action+'},0)}')
    for i in range(n):
      await pg.wait_for_timeout(step);await pg.screenshot(path=f'{pre}{i}.png')
    print('errors',errs);await b.close()
asyncio.run(main())
