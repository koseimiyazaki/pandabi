import asyncio
from playwright.async_api import async_playwright
SOLVE = """(()=>{const x=curStep(); const pre=tut.ok; if(x.ask){document.querySelector('[data-act=tutpick]').click(); return {kind:'ask',pre,ok:tut.ok}}
 if(!x.check){return {kind:'note',pre,ok:true}}
 const need=(c)=>{ commit(()=>{ const sh=sheet(), t=tbl(sh);
   if(c.on){ const z=c.on==='axis'?'rows':c.on, f=c.f?tf(c.f):'カテゴリー'; const mk=()=>{const p=newPill(t,f); if(c.agg)p.agg=c.agg; return p};
     if(z==='cols'||z==='rows'){ let p=sh[z].find(p=>p.f===f); if(!p){p=mk(); sh[z].push(p)} if(c.agg)p.agg=c.agg }
     else sh.marks[z]=mk(); }
   else if(c.labels!=null) sh.showLabels=c.labels; else if(c.mark) sh.marks.type=c.mark;
   else if(c.filter){ sh.filters.push({f:c.filter,kind:'set',ex:['ドリンク']}) }
   else if(c.sheetsGrew){ st.sheets.push(newSheet(sh.table)); st.cur=st.sheets.length-1 }
   else if(c.renamed) sh.name+='!' ;
 }); };
 for(const c of x.check) if(c.not) commit(()=>{const sh=sheet(); const z=c.not.on, f=tf(c.not.f); sh[z]=sh[z].filter(p=>p.f!==f)});
 for(const c of x.check) if(c.did==='field'){ document.querySelector('.pb-field[data-f="カロリー_kcal"]').click(); [...document.querySelectorAll('#menu [data-m]')].find(b=>b.textContent.includes('列に追加')).click(); }
   else if(c.did==='pill'){ document.querySelector('[data-drop=cols] .pb-pill').click(); document.querySelector('#viz').click(); }
   else if(c.did) acts[c.did]();
 for(const c of x.check) if(c.view) document.querySelector('#tabs [data-act=tab][data-i="'+st.cur+'"]').click();
 for(const c of x.check) if(c.sort) acts['sort'+c.sort]();
 for(const c of x.check) if(c.trend){ document.querySelector('[data-p=ana]').click(); document.querySelector('[data-act=ana]').click(); document.querySelector('#menu [data-m]').click(); }
 for(const c of x.check) if(c.pane) document.querySelector('[data-p='+c.pane+']').click();
 for(const c of x.check) if(c.filterShown) showFilter(c.filterShown);
 for(const c of x.check) if(c.marks===22){ const lb=[...document.querySelectorAll('.pb-fcard label')].find(l=>l.textContent.includes('ドリンク')); lb.querySelector('input').click(); }
 for(const c of x.check) if(!c.not&&!c.did&&!c.view&&!c.sort&&c.marks==null&&!c.filterShown&&!c.menuClosed&&c.trend==null&&!c.pane&&!tutCond(c,sheet())) need(c);
 renderTut();
 return {kind:'do',pre,ok:tut.ok,say:x.say.slice(0,30)} })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':1360,'height':820})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(700)
        await pg.click('[data-act=tutlist]'); await pg.wait_for_timeout(500); await pg.screenshot(path='work/t0.png')
        shots={('m2',4):'t7'} or {('prep',4):'t1',('prep',15):'t2',('prep',16):'t3',('m1',22):'t4',('m2',1):'t5'}
        for lid in ['prep','m1','m2']:
            await pg.evaluate(f"tutStart('{lid}')"); await pg.wait_for_timeout(200); n=0; bad=[]
            while True:
                end=await pg.evaluate('!tut||!!tut.end')
                if end: break
                if (lid,n) in shots: await pg.screenshot(path=f'work/{shots[(lid,n)]}.png')
                r=await pg.evaluate(SOLVE); await pg.wait_for_timeout(60)
                if r['pre'] or not r['ok']: bad.append((n,r))
                if (lid,n) in shots: await pg.screenshot(path=f'work/{shots[(lid,n)]}b.png')
                await pg.click('[data-act=tutnext]'); await pg.wait_for_timeout(60); n+=1
            print(lid,'steps',n,'problems',bad)
            await pg.screenshot(path=f'work/end-{lid}.png'); await pg.click('[data-act=tutnext]')
        await pg.set_viewport_size({'width':390,'height':800}); await pg.evaluate("tutStart('m1')"); await pg.wait_for_timeout(300); await pg.screenshot(path='work/t6.png')
        print(errs); await b.close()
asyncio.run(main())
