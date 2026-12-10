# 上位・下位N フィルターの確認（実際の画面操作）
import asyncio, json, sys
from playwright.async_api import async_playwright

async def field_menu(pg, f, item):
    if not await pg.is_visible(f'.pb-field[data-f="{f}"]'):
        if await pg.query_selector('[data-p=data]'): await pg.click('[data-p=data]'); await pg.wait_for_timeout(150)
    await pg.click(f'.pb-field[data-f="{f}"]'); await pg.wait_for_timeout(120)
    await pg.click(f'#menu button:has-text("{item}")'); await pg.wait_for_timeout(200)

async def run(w, h):
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.select_option('#selTable', '自治_人口'); await pg.wait_for_timeout(300)
        await field_menu(pg, '都道府県', '行に追加'); await field_menu(pg, '人口(人)', '列に追加')
        keys = lambda: pg.evaluate("compute(sheet()).marks.map(m=>m.d[Object.keys(m.d)[0]])")
        # 小窓を開いて、上位・下位タブへ
        await field_menu(pg, '都道府県', 'フィルターに追加')
        await pg.click('#dlg [data-act=ftab][data-t=top]'); await pg.wait_for_timeout(150)
        res['preview_default'] = await pg.inner_text('#fTp')
        await pg.fill('#fTn', '5'); await pg.wait_for_timeout(100)
        res['preview5'] = await pg.inner_text('#fTp')
        if w == 1360: await pg.screenshot(path='work/t11_dialog.png')
        if w == 390: await pg.screenshot(path='work/t11_dialog_390.png')
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['top5'] = await keys()
        res['say'] = await pg.evaluate("sayParts(sheet()).o.filter")
        res['cond'] = await pg.evaluate("[tutCond({filterTop:{f:'都道府県',n:5}},sheet()), tutCond({filterTop:{f:'都道府県',n:3}},sheet()), tutCond({filter:'都道府県'},sheet())]")
        # 地方=近畿 だけに絞る（値を選ぶ）。Tableau と同じく、上位5は全体で決まっているので、残るのは大阪府だけ
        await field_menu(pg, '地方', 'フィルターに追加'); await pg.wait_for_timeout(150)
        await pg.click('#dlg [data-act=chknone]')
        lab = pg.locator('#dlg .pb-checks label', has_text='近畿'); await lab.locator('input').check()
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['top5_kinki'] = await keys()
        # 地方のフィルターを外す（フィルターのピル → 編集 → 削除）
        await pg.evaluate("commit(()=>sheet().filters.splice(1,1))"); await pg.wait_for_timeout(200)
        # カードを表示して、その場で N を 3 に
        await pg.evaluate("commit(()=>{sheet().filters[0].show=true})"); await pg.wait_for_timeout(200)
        await pg.fill('[data-fct="0"]', '3'); await pg.press('[data-fct="0"]', 'Enter'); await pg.wait_for_timeout(300)
        res['card3'] = await keys(); res['card_text'] = await pg.inner_text('.pb-fcard')
        if w == 1360: await pg.screenshot(path='work/t11_card.png')
        if w == 390: await pg.screenshot(path='work/t11_card_390.png', full_page=True)
        await pg.fill('[data-fct="0"]', '0'); await pg.press('[data-fct="0"]', 'Enter'); await pg.wait_for_timeout(300)
        res['card0_kept'] = await pg.evaluate("sheet().filters[0].n")
        # 元に戻す
        await pg.click('[data-act=undo]'); await pg.wait_for_timeout(300); res['undo'] = await keys(); res['undo_f'] = await pg.evaluate('JSON.stringify(sheet().filters)'); print(res, await pg.evaluate("[document.querySelectorAll('.pb-fcard').length, st.view, !!document.querySelector('#viz'), (()=>{const e=document.querySelector('[data-act=fcedit]'),r=e.getBoundingClientRect(),x=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return [r.x,r.y,r.width,r.height,x&&x.outerHTML.slice(0,120)]})()]"))
        res['mut'] = await pg.evaluate("new Promise(ok=>{let n=0;const o=new MutationObserver(()=>n++);o.observe(document.body,{subtree:true,childList:true,attributes:true});setTimeout(()=>{o.disconnect();ok(n)},1500)})"); print('MUT',res['mut'])
        # 下位2、平均で
        await pg.click('[data-act=fcedit]'); await pg.wait_for_timeout(200)
        await pg.select_option('#fTd', 'bottom'); await pg.fill('#fTn', '2'); await pg.select_option('#fTa', 'avg'); await pg.wait_for_timeout(100)
        res['preview_bottom'] = await pg.inner_text('#fTp')
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['bottom2avg'] = await keys(); print('B2', res['bottom2avg'], res['preview_bottom'], await pg.evaluate('JSON.stringify(sheet().filters)'), await pg.evaluate("document.querySelectorAll('.pb-fcard').length"))
        # タブを「値を選ぶ」に戻して適用すると、ふつうのフィルターに戻る
        await pg.click('[data-act=fcedit]'); await pg.wait_for_timeout(200)
        await pg.click('#dlg [data-act=ftab][data-t=set]'); await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['back_to_set'] = await pg.evaluate("sheet().filters[0].kind"); res['n_after_set'] = len(await keys())
        # 同順位：NPB の球団を、件数（選手の数）で上位1
        await pg.evaluate("commit(()=>{st.sheets.push(newSheet('NPB_打撃成績_2026')); st.cur=st.sheets.length-1})"); await pg.wait_for_timeout(200)
        await field_menu(pg, '球団', '行に追加')
        await field_menu(pg, '球団', 'フィルターに追加'); await pg.click('#dlg [data-act=ftab][data-t=top]')
        await pg.select_option('#fTb', '__count'); await pg.fill('#fTn', '3'); await pg.wait_for_timeout(100)
        res['tie_preview'] = await pg.inner_text('#fTp'); res['agg_hidden'] = await pg.evaluate("$('#fTaW').hidden")
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['tie'] = await keys()
        res['errs'] = errs
        await b.close()
    return res

for w, h in ((1360, 820), (390, 800)):
    print(w, json.dumps(asyncio.run(run(w, h)), ensure_ascii=False, indent=0))
