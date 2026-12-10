# 派生版2つで、上位・下位N と範囲のスライダーが動くかの確認（実際の画面操作）
import asyncio, json, sys
from playwright.async_api import async_playwright
sys.path.insert(0, 'work')
CASES = {'ex': ('就職意識調査', '項目', '割合(%)'), 'sr': ('エンタメ企業_比較2026', '企業', '売上高_億円')}

async def field_menu(pg, f, item):
    if not await pg.is_visible(f'.pb-field[data-f="{f}"]'):
        if await pg.query_selector('[data-p=data]'): await pg.click('[data-p=data]'); await pg.wait_for_timeout(150)
    await pg.click(f'.pb-field[data-f="{f}"]'); await pg.wait_for_timeout(120)
    await pg.click(f'#menu button:has-text("{item}")'); await pg.wait_for_timeout(250)

async def run(d, url):
    tb, dim, mea = CASES[d]; res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1360, 'height': 820}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
        await pg.goto(url); await pg.wait_for_timeout(2500)
        res['title'] = await pg.title()
        await pg.select_option('#selTable', tb); await pg.wait_for_timeout(300)
        await field_menu(pg, dim, '行に追加'); await field_menu(pg, mea, '列に追加')
        await field_menu(pg, dim, 'フィルターに追加'); await pg.click('#dlg [data-act=ftab][data-t=top]')
        await pg.fill('#fTn', '3'); await pg.wait_for_timeout(100); res['preview'] = await pg.inner_text('#fTp')
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['top3'] = await pg.evaluate("compute(sheet()).marks.length")
        await field_menu(pg, mea, 'フィルターを表示'); await pg.wait_for_timeout(200)
        sel = '.pb-range[data-frc]'
        await pg.evaluate("s=>document.querySelector(s).scrollIntoView({block:'center'})", sel)
        g = await pg.evaluate("s=>{const b=document.querySelector(s),i=b.querySelector('[data-rr=hi]'),q=i.getBoundingClientRect();return {x:q.right-9,y:q.top+q.height/2,l:q.left+9,w:q.width-18}}", sel)
        await pg.mouse.move(g['x'], g['y']); await pg.mouse.down(); await pg.mouse.move(g['l'] + g['w'] * 0.3, g['y'], steps=6); await pg.mouse.up(); await pg.wait_for_timeout(300)
        res['range'] = await pg.evaluate("JSON.stringify(sheet().filters.map(({f,kind,n,lo,hi})=>({f,kind,n,lo,hi})))")
        res['marks'] = await pg.evaluate("compute(sheet()).marks.length")
        res['say'] = await pg.evaluate("sayParts(sheet()).o.filter")
        await pg.screenshot(path=f'work/t13d_{d}.png')
        res['errs'] = errs; await b.close()
    return res

for d, port in (('ex', 8766), ('sr', 8767)):
    print(d, json.dumps(asyncio.run(run(d, f'http://localhost:{port}/index.html')), ensure_ascii=False))
