# 範囲のスライダーの確認（実際の画面操作：マウスでつまみを動かす、キーボード、小窓の欄との連動、日付）
import asyncio, json
from playwright.async_api import async_playwright

async def field_menu(pg, f, item):
    if not await pg.is_visible(f'.pb-field[data-f="{f}"]'):
        if await pg.query_selector('[data-p=data]'): await pg.click('[data-p=data]'); await pg.wait_for_timeout(150)
    await pg.click(f'.pb-field[data-f="{f}"]'); await pg.wait_for_timeout(120)
    await pg.click(f'#menu button:has-text("{item}")'); await pg.wait_for_timeout(250)

async def drag_thumb(pg, box_sel, which, frac):
    # つまみ（input の値の位置）から、トラックの frac の位置までマウスで動かす
    await pg.evaluate("s=>document.querySelector(s).scrollIntoView({block:'center'})", box_sel); await pg.wait_for_timeout(150)
    g = await pg.evaluate("""([s,w])=>{const b=document.querySelector(s),i=b.querySelector('[data-rr='+w+']'),r=b.getBoundingClientRect(),q=i.getBoundingClientRect();
      const p=(i.value-i.min)/(i.max-i.min||1), th=innerWidth<840?24:18;
      return {x:q.left+th/2+p*(q.width-th), y:r.top+r.height/2, l:q.left+th/2, w:q.width-th}}""", [box_sel, which])
    await pg.mouse.move(g['x'], g['y']); await pg.mouse.down()
    await pg.mouse.move(g['l'] + frac * g['w'], g['y'], steps=8); await pg.mouse.up(); await pg.wait_for_timeout(300)

async def run(w, h):
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.select_option('#selTable', 'NPB_打撃成績_2026'); await pg.wait_for_timeout(300)
        await field_menu(pg, '選手名', '行に追加'); await field_menu(pg, '打率', '列に追加')
        await field_menu(pg, '打率', 'フィルターを表示')
        res['card0'] = await pg.inner_text('.pb-fcard')
        n = lambda: pg.evaluate("compute(sheet()).marks.length"); flt = lambda: pg.evaluate("JSON.stringify(sheet().filters.map(({f,kind,lo,hi})=>({f,kind,lo,hi})))")
        res['n0'] = await n()
        # 右のつまみを、マウスで真ん中あたりまで
        await drag_thumb(pg, '[data-frc="0"]', 'hi', 0.5)
        res['after_drag_hi'] = [await flt(), await n(), await pg.inner_text('.pb-range__v')]
        # 左のつまみを、右のつまみより右へ動かしても、交差しない
        await drag_thumb(pg, '[data-frc="0"]', 'lo', 0.9)
        res['cross'] = [await flt(), await n()]
        await pg.click('[data-act=undo]'); await pg.wait_for_timeout(300); res['undo'] = [await flt(), await n()]
        # キーボード：左のつまみを → で3つ
        await pg.focus('[data-frc="0"] [data-rr=lo]')
        for _ in range(3): await pg.keyboard.press('ArrowRight')
        await pg.wait_for_timeout(300); res['keys'] = [await flt(), await n()]
        res['say'] = await pg.evaluate("sayParts(sheet()).o.filter")
        if w == 1360: await pg.screenshot(path='work/t12_card.png')
        if w == 390: await pg.screenshot(path='work/t12_card_390.png', full_page=True)
        # 小窓：数を入れるとつまみが動き、つまみを動かすと数が変わる
        await pg.click('[data-act=fcedit]'); await pg.wait_for_timeout(250)
        await pg.fill('#fLo', '0.25'); await pg.wait_for_timeout(100)
        res['dlg_type'] = await pg.evaluate("[$('#fRng [data-rr=lo]').value, $('#fRng').style.getPropertyValue('--a'), $('#fRng + .pb-range__v').innerText]")
        await drag_thumb(pg, '#fRng', 'hi', 0.75); res['dlg_drag'] = await pg.evaluate("[$('#fHi').value, $('#fRng [data-rr=hi]').value]")
        if w == 1360: await pg.screenshot(path='work/t12_dialog.png')
        if w == 390: await pg.screenshot(path='work/t12_dialog_390.png')
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['dlg_apply'] = [await flt(), await n()]
        res['cond'] = await pg.evaluate("tutCond({filter:'打率'},sheet())")
        # 日付：日付の列（YYYY-MM-DD）を持つ表を、アプリの makeTable で作る（CSV の読み込みは cdnjs のライブラリが要り、テスト環境では使えない）
        await pg.evaluate("st.tables.push(makeTable('dates','dates.csv',['日付','値'],Array.from({length:30},(_,d)=>['2026-01-'+String(d+1).padStart(2,'0'),(d+1)*3]),true)); render()"); await pg.wait_for_timeout(300)
        await pg.evaluate("commit(()=>{st.sheets.push(newSheet('dates')); st.cur=st.sheets.length-1})"); await pg.wait_for_timeout(250)
        res['date_type'] = await pg.evaluate("col(tbl(sheet()),'日付').type")
        await field_menu(pg, '日付', '列に追加'); await field_menu(pg, '値', '行に追加')
        await field_menu(pg, '日付', 'フィルターを表示')
        res['date_card0'] = await pg.inner_text('.pb-fcard')
        await drag_thumb(pg, '[data-frc="0"]', 'lo', 10 / 29)
        res['date_drag'] = [await flt(), await pg.evaluate("compute(sheet()).marks.length"), await pg.inner_text('.pb-range__v')]
        await pg.click('[data-act=fcedit]'); await pg.wait_for_timeout(250)
        res['date_dlg'] = await pg.evaluate("[$('#fLo').type,$('#fLo').value,$('#fHi').value]")
        await pg.fill('#fHi', '2026-01-20'); await pg.wait_for_timeout(100)
        await pg.click('#dlg button.am-btn:not([type=button])'); await pg.wait_for_timeout(300)
        res['date_apply'] = [await flt(), await pg.evaluate("tbl(sheet()).rows.filter(r=>sheet().filters.every(f=>pass(f,r,tbl(sheet())))).length")]
        if w == 1360: await pg.screenshot(path='work/t12_date.png')
        res['errs'] = errs
        await b.close()
    return res

for w, h in ((1360, 820), (390, 800)):
    print(w, json.dumps(asyncio.run(run(w, h)), ensure_ascii=False))
