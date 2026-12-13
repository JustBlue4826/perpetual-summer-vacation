# usage: shot.py out.png "<js to run after load>" [wait_ms] [fast]
import sys,asyncio
from playwright.async_api import async_playwright
out,js=sys.argv[1],sys.argv[2];wait=int(sys.argv[3]) if len(sys.argv)>3 else 400;fast=len(sys.argv)>4 and sys.argv[4]=='fast'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport={'width':1280,'height':720})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    if fast: await pg.add_init_script('window.__FAST=1')
    await pg.goto('http://127.0.0.1:8123/index.html');await pg.evaluate('localStorage.clear()');await pg.reload();await pg.wait_for_timeout(300)
    for part in js.split('||WAIT||'):
      await pg.evaluate('async()=>{'+part+'}');await pg.wait_for_timeout(wait)
    await pg.screenshot(path=out);print('errors',errs);await b.close()
asyncio.run(main())
