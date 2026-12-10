# モジュール8（兵庫県は、全国の中でどんな県か、2026-12-11）を、実際の画面操作で3つの画面幅で最後まで通す
# - 8-3 で、散布図行列の9マスすべてに兵庫の強調が効くか（色のついた点が各マスに1つ）を見る
# - 8-4 の横棒の並び（上位3）と兵庫の色、8-6 の傾向線なしを確かめる
import asyncio, json
from playwright.async_api import async_playwright
F, G, Y = '財政力指数', '人口増減率(%)', '将来負担比率(%)'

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
    async def hl():
        await pg.click('.pb-slot[data-drop=color]'); await pg.wait_for_timeout(250)
        q = await pg.query_selector('#dlg input[type=search]')
        if q: await q.fill('兵庫'); await pg.wait_for_timeout(100)
        await pg.locator('#dlg label', has_text='兵庫県').locator('input[type=checkbox]').check(); await apply()
    async def three(z):
        for f in (F, G, Y): await (drag(f, z) if w == 1360 and z == 'cols' else menu(f, '列に追加' if z == 'cols' else '行に追加'))
    async def rename(name):
        await pg.click(f'#tabs [data-act=tab][data-i="{await pg.evaluate("st.cur")}"]'); await pg.wait_for_timeout(150)
        await pg.get_by_role('menuitem', name='名前の変更').click(); await pg.wait_for_timeout(150)
        box = await pg.query_selector('#dlg input, #tabs input'); await box.fill(name); await pg.keyboard.press('Enter')
    msg = '兵庫県庁は、稼ぐ力は全国10位なのに、将来の借金の重さは全国1位'
    async def barhl(): await menu('都道府県', '色'); await hl()
    async def scatter(): await menu(F, '列に追加'); await menu(Y, '行に追加'); await menu('都道府県', '詳細')
    async def bars(): await menu('都道府県', '行に追加'); await (drag(Y, 'cols') if w == 1360 else menu(Y, '列に追加'))
    acts = [lambda: three('cols'), lambda: three('rows'), lambda: menu('都道府県', '詳細'),
            lambda: menu('都道府県', '色'), hl,
            lambda: pg.click('[data-act=addsheet]'), bars, lambda: pg.click('[data-act=sortdesc]'), barhl,
            lambda: rename(msg), lambda: pg.click('[data-act=addsheet]'), scatter, barhl, lambda: rename(msg)]
    await pg.evaluate("tutStart('m8')"); await pg.wait_for_timeout(300)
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
        v = await pg.evaluate("""(()=>{ if(st.view!=='sheet') return {};
          const sh=sheet(), svg=document.querySelector('#viz svg'); if(!svg) return {};
          const pts=[...svg.querySelectorAll('circle,rect')].filter(e=>e.getAttribute('fill')&&!/surface|transparent|none/.test(e.getAttribute('fill')));
          const fills={}; for(const e of pts){const f=e.getAttribute('fill'); fills[f]=(fills[f]||0)+1}
          const lines=svg.querySelectorAll('.pb-trend').length;
          const rows=[...svg.querySelectorAll('text')].map(t=>t.textContent).filter(s=>/[都道府県]$/.test(s)).slice(0,3);
          return {status:(document.querySelector('#status')||{innerText:''}).innerText.split('　')[0], fills, lines, rows, hl:(colorCfg(sh).hl||null)} })()""")
        log.append((x['no'], x['kind'], x['say'], v))
        if x['no'] in ('8-2', '8-3', '8-4', '8-6') and x['kind'] == 'ask': await pg.screenshot(path=f"work/m8_{w}_{x['no']}_{n}.png")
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
                    if l[1] == 'ask': print('  ', l[0], l[2], '|', json.dumps(l[3], ensure_ascii=False)[:300])
            await pg.close()
        await b.close()
asyncio.run(main())
