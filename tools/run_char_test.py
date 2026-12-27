"""python tools/run_char_test.py [port]   (python -m http.server in the repo first)"""
import asyncio,os,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport={'width':1280,'height':720});er=[];pg.on('pageerror',lambda e:er.append(str(e)))
    await pg.add_init_script('window.__FAST=1');await pg.goto(f'http://127.0.0.1:{sys.argv[1] if len(sys.argv)>1 else 8123}/index.html');await pg.wait_for_timeout(1500)
    await pg.add_script_tag(path=os.path.join(os.path.dirname(os.path.abspath(__file__)),'char_test.js'));R=await pg.evaluate('__charTest()')
    for n,ok,d in R:print('ok  ' if ok else 'FAIL',n,'|',d)
    print(sum(r[1] for r in R),'of',len(R),'passed; page errors',er);await b.close()
asyncio.run(main())
