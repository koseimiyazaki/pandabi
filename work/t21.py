# マークの大きさ（「サイズ」の小窓とスライダー）の確認（実際の画面操作）
import asyncio, json
from playwright.async_api import async_playwright

async def run(w, h):
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("""()=>commit(()=>{const T='自治_都道府県',t=st.tables.find(x=>x.name===T),s=newSheet(T);s.cols=[newPill(t,'最低賃金(円)')];s.rows=[newPill(t,'大学等進学率(%)')];s.marks.detail=newPill(t,'都道府県');st.sheets=[s];st.cur=0})"""); await pg.wait_for_timeout(400)
        r = lambda: pg.evaluate("(()=>{const c=document.querySelector('#viz svg circle');return c?+c.getAttribute('r'):null})()")
        res['r0'] = await r(); n0 = await pg.evaluate("st.undo.length")
        await pg.click('.pb-slot[data-drop=size]'); await pg.wait_for_timeout(200)
        res['dlg'] = await pg.inner_text('#dlg .pb-szrow')
        # スライダーを動かす（キーボードの → で 5 つ = 1.5倍）
        await pg.focus('#szR')
        for _ in range(5): await pg.keyboard.press('ArrowRight')
        await pg.wait_for_timeout(200); res['preview_r'] = await r(); res['preview_out'] = await pg.inner_text('#szV')
        res['undo_during_preview'] = await pg.evaluate("st.undo.length") - n0
        if w == 1360: await pg.screenshot(path='work/t21_dialog.png')
        if w == 390: await pg.screenshot(path='work/t21_dialog_390.png')
        await pg.click('#dlg [data-act=sizecancel]'); await pg.wait_for_timeout(200); res['after_cancel_r'] = await r()
        # もう一度開いて、2倍にして適用
        await pg.click('.pb-slot[data-drop=size]'); await pg.wait_for_timeout(200)
        await pg.focus('#szR')
        for _ in range(10): await pg.keyboard.press('ArrowRight')
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['applied'] = [await r(), await pg.evaluate("sheet().markSize"), await pg.evaluate("st.undo.length") - n0]
        res['say'] = await pg.evaluate("sayParts(sheet(),lastView).o.form")
        res['cond'] = await pg.evaluate("[tutCond({markSize:'bigger'},sheet()),tutCond({markSize:2},sheet()),tutCond({markSize:'smaller'},sheet())]")
        if w == 1360: await pg.screenshot(path='work/t21_big.png')
        await pg.click('[data-act=undo]'); await pg.wait_for_timeout(300); res['undo'] = [await r(), await pg.evaluate("sheet().markSize||null")]
        # Esc で閉じても見た目が戻る
        await pg.click('.pb-slot[data-drop=size]'); await pg.wait_for_timeout(200); await pg.focus('#szR')
        for _ in range(4): await pg.keyboard.press('ArrowLeft')
        res['small_preview'] = await r(); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300); res['after_esc'] = await r()
        # メジャーをサイズに置いたときも、全体が倍率で変わる
        await pg.evaluate("commit(()=>{const s=sheet();s.marks.size=newPill(tbl(s),'人口(人)')})"); await pg.wait_for_timeout(300)
        rr = lambda: pg.evaluate("[...document.querySelectorAll('#viz svg circle')].map(c=>+c.getAttribute('r')).reduce((a,b)=>Math.max(a,b),0)")
        res['sized_max_r'] = await rr()
        await pg.click('.pb-slot[data-drop=size]'); await pg.wait_for_timeout(200)
        res['sized_text'] = (await pg.inner_text('#dlg .am-dialog__text'))[:60]
        await pg.focus('#szR')
        for _ in range(5): await pg.keyboard.press('ArrowLeft')
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['sized_half_max_r'] = [await rr(), await pg.evaluate("sheet().markSize")]
        res['errs'] = errs; await b.close()
    return res

for w, h in ((1360, 820), (390, 800)):
    print(w, json.dumps(asyncio.run(run(w, h)), ensure_ascii=False))
