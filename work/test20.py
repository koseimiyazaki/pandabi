# モジュール7 v3（大きめのデータを探索する、2026-12-11 未明）を、実際の画面操作で3つの画面幅で最後まで通す
# - フィールドはメニューで置く（1360 では列だけ本物のドラッグ）
# - 画面の数字（サマリの上位、空欄の件数、上位10の並び、ヒストグラムの本数と区切りごとの数）を拾って、解説と照合する
import asyncio, json
from playwright.async_api import async_playwright
G = '人口増減率(%)'

async def run(pg, w):
    bad, log = [], []
    async def pane():
        if not await pg.is_visible('.pb-field[data-f="地方"]'):
            if await pg.query_selector('[data-p=data]'): await pg.click('[data-p=data]'); await pg.wait_for_timeout(150)
    async def menu(f, item):
        await pane(); await pg.click(f'.pb-field[data-f="{f}"]'); await pg.wait_for_timeout(120)
        await pg.get_by_role('menuitem', name=item, exact=True).click(); await pg.wait_for_timeout(250)
    async def drag(f, zone):
        await pane(); await pg.drag_and_drop(f'.pb-field[data-f="{f}"]', f'[data-drop={zone}]'); await pg.wait_for_timeout(250)
    apply = lambda: pg.click('#dlg button.am-btn:not([type=button])')
    async def top10():
        await menu('市区町村', 'フィルターに追加'); await pg.click('#dlg [data-act=ftab][data-t=top]')
        await pg.fill('#fTn', '10'); await pg.select_option('#fTb', G); await pg.wait_for_timeout(100); await apply()
    async def hist():
        await (drag(G, 'cols') if w == 1360 else menu(G, '列に追加'))
        await pg.click('#btnShowMe'); await pg.wait_for_timeout(150); await pg.click('[data-act=sm][data-id=hist]')
    async def hi50():
        await menu(G, 'フィルターに追加'); await pg.fill('#fHi', '50'); await apply()
    async def bin5():
        await pg.click('[data-drop=cols] .pb-pill'); await pg.wait_for_timeout(150)
        await pg.get_by_role('menuitem', name='ビンのサイズ…').click(); await pg.wait_for_timeout(150)
        await pg.fill('#bW', '5'); await apply()
    async def rename():
        await pg.click(f'#tabs [data-act=tab][data-i="{await pg.evaluate("st.cur")}"]'); await pg.wait_for_timeout(150)
        await pg.get_by_role('menuitem', name='名前の変更').click(); await pg.wait_for_timeout(150)
        box = await pg.query_selector('#dlg input, #tabs input'); await box.fill('人口増減率（福島の6町村を外した）'); await pg.keyboard.press('Enter')
    acts = [lambda: pg.click('[data-act=tabdata]'), lambda: pg.click('[data-act=dsmode][data-m=sum]'), lambda: pg.click('[data-act=dsmode][data-m=table]'),
            lambda: pg.click('#tabs [data-act=tab]:has-text("モジュール7")'), top10, lambda: menu('市区町村', '行に追加'),
            (lambda: drag(G, 'cols')) if w == 1360 else (lambda: menu(G, '列に追加')), lambda: pg.click('[data-act=sortdesc]'),
            lambda: pg.click('[data-act=addsheet]'), hist, hi50, bin5, rename]
    await pg.evaluate("tutStart('m7')"); await pg.wait_for_timeout(300)
    k = n = 0
    while True:
        if await pg.evaluate('!tut||!!tut.end'): break
        x = await pg.evaluate("(()=>{const x=curStep(),g=curLesson().stages[tut.stage];return {no:g.no,kind:x.ask?'ask':x.check?'do':'note',answer:x.answer,pre:tut.ok,say:(x.say||x.ask||'').slice(0,26)}})()")
        if x['kind'] == 'ask':
            ch = await pg.query_selector_all('[data-act=tutpick]'); await ch[x['answer'] if x['answer'] is not None else 0].click(); await pg.wait_for_timeout(120)
        elif x['kind'] == 'do':
            if x['pre']: bad.append((n, x['no'], 'すでに達成', x['say']))
            await acts[k](); k += 1; await pg.wait_for_timeout(500)
            if not await pg.evaluate('tut.ok'): bad.append((n, x['no'], '未達成', x['say']))
        v = await pg.evaluate("""(()=>{
          if(st.view==='data'){ const top=[...document.querySelectorAll('.pb-sumcard')].filter(c=>['都道府県','団体区分'].includes(c.dataset.col)).map(c=>c.dataset.col+':'+[...c.querySelectorAll('.pb-sumtop li')].slice(0,3).map(l=>l.innerText.replace(/\\s+/g,' ')).join('/')+' '+(c.querySelector('.pb-sumn')||{textContent:''}).textContent);
            const pop=[...document.querySelectorAll('.pb-sumcard')].filter(c=>c.dataset.col==='人口(人)').map(c=>c.querySelector('dl').innerText.replace(/\\s+/g,' '));
            const nul=[...document.querySelectorAll('.pb-sumrow th')].map((th,i)=>th.querySelector('.is-on')?tbl0().cols[i].name+':'+th.querySelector('.is-on').textContent:'').filter(Boolean);
            return {view:'data', sum:st.dsMode, top, pop, nul} }
          const sh=sheet(), c=compute(sh), bp=sh.cols.find(p=>p.bin);
          const out={status:(document.querySelector('#status')||{innerText:''}).innerText.split('　')[0], flt:sh.filters.map(f=>f.kind==='top'?f.f+':top'+f.n+' by '+f.by:f.kind==='range'?f.f+':'+f.lo+'〜'+f.hi:f.f)};
          if(bp) out.hist=c.marks.map(m=>[m.d[pk(bp)],m.rows.length]).sort((a,b)=>a[0]-b[0]);
          else if(c.marks.length<=12){ const k=sh.cols[0]&&pk(sh.cols[0]); out.rows=[...document.querySelectorAll('#viz svg text')].map(t=>t.textContent).filter(s=>/[市町村区]$/.test(s)).slice(0,10) }
          return out })()""".replace('tbl0()', "st.tables.find(t=>t.name===(st.dataTable||sheet().table))"))
        log.append((x['no'], x['kind'], x['say'], v))
        if x['no'] in ('7-1', '7-4', '7-5', '7-6') and x['kind'] != 'note': await pg.screenshot(path=f"work/m7v3_{w}_{x['no']}_{n}.png")
        await pg.click('[data-act=tutnext]'); await pg.wait_for_timeout(80); n += 1
    return n, k, bad, log

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for w, h in ((1360, 820), (1093, 500), (390, 800)):
            pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3000)
            n, k, bad, log = await run(pg, w)
            print(w, 'steps', n, 'actions', k, 'problems', bad, 'errs', errs)
            if w == 1360:
                for l in log:
                    if l[1] != 'note': print('  ', l[0], l[1], l[2], '|', json.dumps(l[3], ensure_ascii=False)[:330])
            await pg.close()
        await b.close()
asyncio.run(main())
