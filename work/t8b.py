import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1360,'height':820}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        await pg.route('**/cdnjs.cloudflare.com/**',lambda r:r.abort())
        await pg.goto(sys.argv[1]); await pg.wait_for_timeout(3000)
        await pg.evaluate("""()=>{const t=st.tables[0];commit(()=>{const s=sheet();s.palette='pastel'})}""")
        await pg.click('.pb-slot[data-drop=color]'); await pg.wait_for_timeout(250)
        print(sys.argv[1], await pg.evaluate("[...document.querySelectorAll('#cP option')].map(o=>o.textContent+(o.selected?'*':''))"), await pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--viz-pastel-3-1')"))
        r=await pg.evaluate("async()=>{try{const x=await buildImage();return x?Object.keys(x).join(','):'null'}catch(e){return 'ERR '+e.message}}"); print('image:',r,'errors',errs); await b.close()
asyncio.run(main())
