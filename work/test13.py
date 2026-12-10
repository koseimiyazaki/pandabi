import asyncio, re
from playwright.async_api import async_playwright
src=open('work/test5.py',encoding='utf-8').read()
SOLVE=re.search(r'SOLVE = """(.*?)"""',src,re.S).group(1)
# real UI for the operations module 3 adds: switching the table, moving between sheet tabs, clearing
PRE = """(()=>{const x=curStep(); if(!x||!x.check) return 'n/a'; const log=[];
 for(const c of x.check){
  if(c.table && sheet().table!==c.table){ const i=st.sheets.findIndex(s=>s.table===c.table);
    if(i>=0){ document.querySelector('#tabs [data-act=tab][data-i="'+i+'"]').click(); log.push('tab'+i) }
    else { const s=document.querySelector('#selTable'); s.value=c.table; s.dispatchEvent(new Event('change',{bubbles:true})); log.push('select') } }
  if(c.not && c.not.on==='axis' && !c.not.f){ document.querySelector('[data-act=clear]').click(); log.push('clear') }
  if(c.sheetsGrew){ document.querySelector('[data-act=addsheet]').click(); log.push('add') }
  if(c.mark && sheet().marks.type!==c.mark){ const s=document.querySelector('#selMark'); s.value=c.mark; s.dispatchEvent(new Event('change',{bubbles:true})); log.push('mark') }
 } return log.join(',')})()"""
SOLVE2 = SOLVE.replace("for(const c of x.check) if(c.not) commit(","for(const c of x.check) if(c.not&&c.not.f) commit(").replace("&&!c.menuClosed&&c.trend==null&&!c.pane&&!tutCond(c,sheet())) need(c);","&&!c.menuClosed&&c.trend==null&&!c.pane&&!c.table&&!c.sheetsGrew&&!tutCond(c,sheet())) need(c);")
async def run(w,h,shots):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':w,'height':h}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(700)
        await pg.click('[data-act=tutlist]'); await pg.wait_for_timeout(400); await pg.screenshot(path=f'work/m3-list-{w}.png'); 
        await pg.evaluate("tutStart('m3')"); await pg.wait_for_timeout(200); n=0; bad=[]; info=[]
        while True:
            if await pg.evaluate('!tut||!!tut.end'): break
            st = await pg.evaluate("({no:curLesson().stages[tut.stage].no, pre:tut.ok, kind:curStep().ask?'ask':curStep().check?'do':'note'})")
            if st['kind']=='do' and st['pre']: bad.append((n,'already done on entry'))
            pre = await pg.evaluate(PRE); await pg.wait_for_timeout(80)
            if st['kind']=='ask':
                ans = await pg.evaluate("curStep().answer"); btns = await pg.query_selector_all('[data-act=tutpick]')
                await btns[ans if ans is not None else 0].click()
            r = await pg.evaluate(SOLVE2) if st['kind']!='ask' else {'ok':True}
            await pg.wait_for_timeout(80)
            ok = await pg.evaluate("tut.ok||!curStep().check")
            if not ok: bad.append((n,st['no'],pre,r))
            if (st['no'],st['kind']) in shots or n in shots.get('n',[]): await pg.screenshot(path=f"work/m3-{w}-{st['no']}-{n}.png")
            info.append((st['no'], await pg.evaluate("st.view==='sheet'?[sheet().table.slice(-1),sheet().marks.type,$('#status').textContent.split('　')[0]]:['data']")))
            await pg.click('[data-act=tutnext]'); await pg.wait_for_timeout(80); n+=1
        print(w,'steps',n,'problems',bad,errs)
        if w>1000:
            for i in info: print(' ',i)
        await pg.screenshot(path=f'work/m3-end-{w}.png'); await b.close()
asyncio.run(run(1360,820,{('3-9','do'):1,('3-9','note'):1}))
asyncio.run(run(390,800,{('3-9','do'):1}))
asyncio.run(run(1093,500,{('3-9','do'):1}))
