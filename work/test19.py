# モジュール7（2026-12-11 作り直し：サマリ・散布図行列から説明へ）を、実際の画面操作で3つの画面幅で最後まで通す
# - フィールドは、ヒントにある「フィールドを押して出るメニュー」で置く（1360 では列の1つ目だけ本物のドラッグ）
# - 強調は、色の小窓の検索欄に「兵庫」と打ち、見えている1件にチェックを入れて適用する
# - 画面の数字（サマリのカード、散布図行列の点の数、傾向線の値、凡例、マークの色の数）を拾い、解説と照合する
import asyncio, json
from playwright.async_api import async_playwright
W5, U5, G7 = '最低賃金(円)', '大学等進学率(%)', '人口増減率(%)'

async def run(pg, w):
    bad, log, seen = [], [], {}
    async def pane():
        if not await pg.is_visible(f'.pb-field[data-f="{W5}"]'):
            if await pg.query_selector('[data-p=data]'): await pg.click('[data-p=data]'); await pg.wait_for_timeout(150)
    async def menu(f, item):
        await pane(); await pg.click(f'.pb-field[data-f="{f}"]'); await pg.wait_for_timeout(120)
        await pg.get_by_role('menuitem', name=item, exact=True).click(); await pg.wait_for_timeout(250)
    async def drag(f, zone):
        await pane(); await pg.drag_and_drop(f'.pb-field[data-f="{f}"]', f'[data-drop={zone}]'); await pg.wait_for_timeout(250)
    async def summary():
        await pg.click('[data-act=tabdata]'); await pg.wait_for_timeout(200); await pg.click('[data-act=dsmode][data-m=sum]'); await pg.wait_for_timeout(300)
        seen['cards'] = await pg.evaluate("""(()=>{const o={};for(const c of document.querySelectorAll('.pb-sumcard')){o[c.dataset.col]=[...c.querySelectorAll('dd')].map(d=>d.textContent).join(' / ')+' | '+c.querySelector('.pb-sumnull').textContent}return o})()""")
    async def back(): await pg.click(f'#tabs [data-act=tab][data-i="{await pg.evaluate("st.cur")}"]'); await pg.wait_for_timeout(200)
    async def cols():
        for i, f in enumerate((W5, U5, G7)):
            if w == 1360 and i == 0: await drag(f, 'cols')
            else: await menu(f, '列に追加')
    async def rows():
        for f in (W5, U5, G7): await menu(f, '行に追加')
    async def scat():
        await menu(W5, '列に追加'); await menu(U5, '行に追加'); await menu('都道府県', '詳細')
    async def trend(): await pg.click('[data-p=ana]'); await pg.wait_for_timeout(120); await pg.click('[data-act=ana]'); await pg.wait_for_timeout(120); await pg.click('#menu [data-m]'); await pg.wait_for_timeout(200)
    async def hl():
        await pg.click('.pb-slot[data-drop="color"]'); await pg.wait_for_timeout(200)
        await pg.fill('#fQ', '兵庫'); await pg.wait_for_timeout(100)
        await pg.locator('#dlg .pb-checks li:not([hidden]) input').check(); await pg.wait_for_timeout(100)
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
    async def rename():
        await back(); await pg.get_by_role('menuitem', name='名前の変更').click(); await pg.wait_for_timeout(150)
        box = await pg.query_selector('#dlg input, #tabs input'); await box.fill('最低賃金が高い都道府県ほど、大学進学率も高い'); await pg.keyboard.press('Enter')
    acts = [summary, back, cols, rows, lambda: menu('都道府県', '詳細'), lambda: pg.click('[data-act=addsheet]'), scat, trend,
            lambda: pg.click('[data-p=data]'), lambda: menu('都道府県', '色'), hl, rename]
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
        v = await pg.evaluate("""(()=>{ if(st.view!=='sheet') return {view:st.view, mode:st.dsMode};
          const fills={}; for(const e of document.querySelectorAll('#viz circle.pb-mark')){const f=e.getAttribute('fill'); fills[f.includes('outline')?'grey':f]=(fills[f.includes('outline')?'grey':f]||0)+1}
          const vz=document.querySelector('#viz');
          return {status:(document.querySelector('#status')||{innerText:''}).innerText.split('　')[0], trend:[...document.querySelectorAll('.pb-trendnote text')].map(t=>t.textContent).join(' '),
                  legend:(document.querySelector('.pb-legend,#legend')||{textContent:''}).textContent.slice(0,60), fills, fit: vz.scrollHeight<=vz.clientHeight+12 } })()""")
        log.append((x['no'], x['kind'], x['say'], v))
        if x['kind'] == 'do' and x['no'] in ('7-1', '7-2', '7-4', '7-5'): await pg.screenshot(path=f"/tmp/m7_{w}_{x['no']}_{n}.png")
        await pg.click('[data-act=tutnext]'); await pg.wait_for_timeout(80); n += 1
    sheets = await pg.evaluate("st.sheets.map(s=>s.name+'('+(s.cols.length+s.rows.length+s.filters.length)+')')")
    return n, k, bad, log, sheets, seen

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for w, h in ((1360, 820), (1093, 500), (390, 800)):
            pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3000)
            n, k, bad, log, sheets, seen = await run(pg, w)
            print(w, 'steps', n, 'actions', k, 'problems', bad, 'errs', errs)
            if w == 1360:
                print('  sheets', sheets)
                for c in (W5, '人口密度(人/km²)', G7): print('  card', c, seen['cards'].get(c))
                for l in log:
                    if l[1] == 'do' or l[0] in ('7-2', '7-4', '7-5'): print('  ', l[0], l[1], l[2], '|', json.dumps(l[3], ensure_ascii=False))
            await pg.close()
        await b.close()
asyncio.run(main())
