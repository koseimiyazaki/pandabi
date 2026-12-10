# モジュール7を、実際の画面操作で3つの画面幅で最後まで通す（2026-12-10）
# - フィールドは、ヒントにある「フィールドを押して出るメニュー」で置く（1360 では列だけ本物のドラッグ）
# - 7-4：まず 0 と打って適用し「できました」にならないこと、次に 0.1 に直して成り立つことを見る
# - 画面の数字（横棒の上位の順、府県ごとの本数）を拾い、解説と照合する
import asyncio, json, re
from playwright.async_api import async_playwright
G = '人口増減率(%)'

async def run(pg, w):
    bad, early, log = [], [], []
    async def pane():
        if not await pg.is_visible('.pb-field[data-f="地方"]'):
            if await pg.query_selector('[data-p=data]'): await pg.click('[data-p=data]'); await pg.wait_for_timeout(150)
    async def menu(f, item):
        await pane(); await pg.click(f'.pb-field[data-f="{f}"]'); await pg.wait_for_timeout(120)
        await pg.get_by_role('menuitem', name=item, exact=True).click(); await pg.wait_for_timeout(250)
    async def drag(f, zone):
        await pane(); await pg.drag_and_drop(f'.pb-field[data-f="{f}"]', f'[data-drop={zone}]'); await pg.wait_for_timeout(250)
    apply = lambda: pg.click('#dlg button.am-btn:not([type=button])')
    async def kinki():
        await menu('地方', 'フィルターに追加'); await pg.click('#dlg [data-act=chknone]')
        await pg.locator('#dlg .pb-checks label', has_text='近畿').locator('input').check(); await apply()
    async def rate():
        await menu(G, 'フィルターに追加'); await pg.fill('#fLo', '0'); await apply(); await pg.wait_for_timeout(300)
        early.append(('7-4 最小0', await pg.evaluate('tut.ok')))
        i = await pg.evaluate(f"sheet().filters.findIndex(x=>x.f==='{G}')")
        await pg.click(f'#filterCard .pb-pill >> nth={i}'); await pg.wait_for_timeout(150)
        await pg.get_by_role('menuitem', name='フィルターの編集…').click(); await pg.wait_for_timeout(200)
        await pg.fill('#fLo', '0.1'); await apply()
    async def rename():
        await pg.click(f'#tabs [data-act=tab][data-i="{await pg.evaluate("st.cur")}"]'); await pg.wait_for_timeout(150)
        await pg.get_by_role('menuitem', name='名前の変更').click(); await pg.wait_for_timeout(150)
        box = await pg.query_selector('#dlg input, #tabs input'); await box.fill('近畿で人口が増えたのは、大阪・京都に通える市町'); await pg.keyboard.press('Enter')
    acts = [lambda: pg.click('[data-act=addsheet]'), kinki, rate,
            lambda: menu('市区町村', '行に追加'),
            (lambda: drag(G, 'cols')) if w == 1360 else (lambda: menu(G, '列に追加')),
            lambda: pg.click('[data-act=sortdesc]'),
            lambda: menu(G, 'ラベル'), lambda: menu('都道府県', '色'), rename]
    await pg.evaluate("tutStart('m7')"); await pg.wait_for_timeout(300)
    k = n = 0
    while True:
        if await pg.evaluate('!tut||!!tut.end'): break
        x = await pg.evaluate("(()=>{const x=curStep(),g=curLesson().stages[tut.stage];return {no:g.no,kind:x.ask?'ask':x.check?'do':'note',answer:x.answer,pre:tut.ok,say:(x.say||x.ask||'').slice(0,26)}})()")
        if x['kind'] == 'ask':
            ch = await pg.query_selector_all('[data-act=tutpick]'); await ch[x['answer'] if x['answer'] is not None else 0].click(); await pg.wait_for_timeout(120)
        elif x['kind'] == 'do':
            if x['pre']: bad.append((n, x['no'], 'すでに達成', x['say']))
            await acts[k](); k += 1; await pg.wait_for_timeout(450)
            if not await pg.evaluate('tut.ok'): bad.append((n, x['no'], '未達成', x['say']))
        v = await pg.evaluate("""(()=>{ if(st.view!=='sheet') return {};
          const sh=sheet(), c=compute(sh), cnt={};
          for(const m of c.marks){ const p=m.rows[0][tbl(sh).ix['都道府県']]; cnt[p]=(cnt[p]||0)+1 }
          const labs=[...document.querySelectorAll('#viz svg text')].map(t=>t.textContent).filter(s=>/[市町村]$/.test(s)).slice(0,4);
          return {status:(document.querySelector('#status')||{innerText:''}).innerText.split('　')[0], rows:labs, pref:cnt,
                  flt:sh.filters.map(f=>f.kind==='range'?f.f+':'+f.lo+'〜'+f.hi:f.f), say:sayParts(sh).o.filter||''} })()""")
        log.append((x['no'], x['kind'], x['say'], v))
        if x['kind'] != 'note' and x['no'] in ('7-4', '7-5', '7-6', '7-7'): await pg.screenshot(path=f"work/m7_{w}_{x['no']}_{n}.png")
        await pg.click('[data-act=tutnext]'); await pg.wait_for_timeout(80); n += 1
    sheets = await pg.evaluate("st.sheets.map(s=>s.name+'('+(s.cols.length+s.rows.length+s.filters.length)+')')")
    return n, k, bad, early, log, sheets

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for w, h in ((1360, 820), (1093, 500), (390, 800)):
            pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3000)
            n, k, bad, early, log, sheets = await run(pg, w)
            premature = [e for e in early if e[1]]
            print(w, 'steps', n, 'actions', k, 'problems', bad, 'premature', premature, errs)
            if w == 1360:
                print('  sheets', sheets)
                for l in log:
                    if l[1] != 'note' or l[0] in ('7-5', '7-6'): print('  ', l[0], l[1], l[2], '|', json.dumps(l[3], ensure_ascii=False))
            await pg.close()
        await b.close()
asyncio.run(main())
