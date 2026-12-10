# モジュール5を、実際の画面操作で最後まで通す
import asyncio,json
from playwright.async_api import async_playwright
drop="""([f,z])=>commit(()=>{const s=sheet(),t=tbl(s),p=newPill(t,f);if(z==='cols'||z==='rows')s[z].push(p);else s.marks[z]=p})"""
W='最低賃金(円)';A='物価で調整した最低賃金(円)';U='大学等進学率(%)';G='地元大学進学率(%)';K='実質公債費比率(%)'
async def run(pg,w):
    await pg.evaluate("tutStart('m5')"); await pg.wait_for_timeout(300)
    async def showmap(): await pg.click('#btnShowMe'); await pg.wait_for_timeout(150); await pg.click('[data-act=sm][data-id=map]')
    async def trend(): await pg.click('[data-p=ana]'); await pg.wait_for_timeout(120); await pg.click('[data-act=ana]'); await pg.wait_for_timeout(120); await pg.click('#menu [data-m]')
    async def rename(name):
        await pg.click(f'#tabs [data-act=tab][data-i="{await pg.evaluate("st.cur")}"]'); await pg.wait_for_timeout(150)
        await pg.click('#menu button:has-text("名前の変更")'); await pg.wait_for_timeout(150)
        box=await pg.query_selector('#dlg input, #tabs input'); await box.fill(name); await pg.keyboard.press('Enter')
    async def tab(pred):
        i=await pg.evaluate("(p)=>st.sheets.findIndex(s=>p==='map'?s.marks.type==='map':!!s.trend)",pred); await pg.click(f'#tabs [data-act=tab][data-i="{i}"]')
    D=lambda f,z: (lambda: pg.evaluate(drop,[f,z]))
    async def color(sel,val):
        await pg.click('.pb-slot[data-drop=color]'); await pg.wait_for_timeout(200); await pg.select_option(sel,val); await pg.click('#dlg button.am-btn:not(.am-btn--text)')
    acts=[lambda: pg.click('[data-act=tabdata]'), lambda: pg.click('#tabs [data-act=tab]:has-text("モジュール5")'),
          D('都道府県','rows'), D(W,'cols'), showmap, lambda: color('#cR','multi'), lambda: color('#cS','5'),
          D(A,'color'), D(U,'color'), D(G,'color'), D(K,'color'),
          lambda: rename('最低賃金は首都圏・中京・関西で高い')]
    k=0;n=0;bad=[];log=[]
    while True:
        if await pg.evaluate('!tut||!!tut.end'): break
        x=await pg.evaluate("(()=>{const x=curStep(),g=curLesson().stages[tut.stage];return {no:g.no,kind:x.ask?'ask':x.check?'do':'note',answer:x.answer,pre:tut.ok,say:(x.say||x.ask||'').slice(0,24)}})()")
        if x['kind']=='ask':
            ch=await pg.query_selector_all('[data-act=tutpick]'); await ch[x['answer'] if x['answer'] is not None else 0].click()
        elif x['kind']=='do':
            if x['pre']: bad.append((n,'すでに達成',x['say']))
            await acts[k](); k+=1; await pg.wait_for_timeout(500)
            if not await pg.evaluate('tut.ok'): bad.append((n,x['no'],x['say']))
        st=await pg.evaluate("(document.querySelector('#status')||{innerText:''}).innerText.split('　')[0]")
        tn=await pg.evaluate("(document.querySelector('.pb-trendnote')||{textContent:''}).textContent")
        lg=await pg.evaluate("(document.querySelector('.pb-classes,.pb-rampl')||{innerText:''}).innerText.replace(/\\s+/g,'|')")
        log.append((x['no'],x['kind'],x['say'],st,lg,tn))
        if w==1360 and (x['no'],x['kind']) in (('5-2','note'),('5-3','note'),('5-4','ask'),('5-5','ask'),('5-6','note'),('5-7','ask')) and n>6: await pg.screenshot(path=f"work/m5_{x['no']}_{n}.png")
        await pg.click('[data-act=tutnext]'); await pg.wait_for_timeout(80); n+=1
    return n,k,bad,log
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for w,h in ((1360,820),(1093,500),(390,800)):
            pg = await b.new_page(viewport={'width':w,'height':h}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3000)
            n,k,bad,log=await run(pg,w); print(w,'steps',n,'actions',k,'problems',bad,errs)
            if w==1360:
                for l in log: print('  ',l)
            await pg.close()
        await b.close()
asyncio.run(main())
