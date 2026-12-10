# モジュール4を、実際の画面操作で3つの画面幅で最後まで通す（2026-12-10 作り直し。4-8・4-9 の直しのあとの本文向け）
# - フィールドは、ヒントにある「フィールドを押して出るメニュー」で置く（1360 の幅では一部を本物のドラッグで置く）
# - 「できました」が早すぎないか（置く途中で成り立っていないか）を、4-8 と 4-9 で確かめる
# - 画面に出る数字（ヒストグラムの棒、箱ひげ図のツールヒント、件数）を拾い、解説の数字と照合する
import asyncio, json, re, sys
from playwright.async_api import async_playwright

B, R, S, L, P = '打率', 'リーグ', '盗塁', '選手名', '打率'

async def run(pg, w):
    bad, log, early = [], [], []
    async def ensure_data_pane():
        if not await pg.is_visible(f'.pb-field[data-f="{S}"]'):
            if await pg.query_selector('[data-p=data]'): await pg.click('[data-p=data]'); await pg.wait_for_timeout(150)
    async def put(f, zone, drag=False):
        await ensure_data_pane()
        if drag:
            await pg.drag_and_drop(f'.pb-field[data-f="{f}"]', f'[data-drop={zone}]'); await pg.wait_for_timeout(200); return
        await pg.click(f'.pb-field[data-f="{f}"]'); await pg.wait_for_timeout(120)
        name = {'cols': '列に追加', 'rows': '行に追加', 'detail': '詳細'}[zone]
        await pg.click(f'#menu [data-m]:text-is("{name}"), #menu button:has-text("{name}")'); await pg.wait_for_timeout(150)
    async def showme(i):
        await pg.click('#btnShowMe'); await pg.wait_for_timeout(150); await pg.click(f'[data-act=sm][data-id={i}]'); await pg.wait_for_timeout(150)
    async def mark(v):
        await pg.select_option('#selMark', v); await pg.wait_for_timeout(150)
    async def binsize(x):
        await pg.click('[data-drop=cols] .pb-pill'); await pg.wait_for_timeout(150)
        await pg.click('#menu button:has-text("ビンのサイズ")'); await pg.wait_for_timeout(150)
        await pg.fill('#bW', str(x)); await pg.click('#dlg button.am-btn:not(.am-btn--text)'); await pg.wait_for_timeout(150)
    async def addsheet(): await pg.click('[data-act=addsheet]'); await pg.wait_for_timeout(150)
    async def tabto(pred):
        i = await pg.evaluate("(p)=>st.sheets.findIndex(s=>p==='box'?(s.marks.type==='box'&&s.cols.some(c=>c.f==='盗塁')):(s.cols.some(c=>c.f==='盗塁'&&c.bin)))", pred)
        await pg.click(f'#tabs [data-act=tab][data-i="{i}"]'); await pg.wait_for_timeout(150)
    async def rename(name):
        await pg.click(f'#tabs [data-act=tab][data-i="{await pg.evaluate("st.cur")}"]'); await pg.wait_for_timeout(150)
        await pg.click('#menu button:has-text("名前の変更")'); await pg.wait_for_timeout(150)
        box = await pg.query_selector('#dlg input, #tabs input'); await box.fill(name); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(150)
    okNow = lambda: pg.evaluate('tut.ok')
    async def multi48():
        # 4-8：4つを順に置き、途中で「できました」にならないことを確かめる。置く順は教案どおり「どれからでも」なので、指定と違う順で置く
        await mark('box');               early.append(('4-8 マークだけ', await okNow()))
        await put(L, 'detail');          early.append(('4-8 +詳細', await okNow()))
        await put(R, 'rows');            early.append(('4-8 +行', await okNow()))
        await put(B, 'cols', drag=(w == 1360)); # 最後の1つで成り立つ
    async def wrong_then_box():
        # 4-9：先にヒストグラムのシートを開いても、箱ひげ図の手順は成り立たないこと
        await tabto('hist'); early.append(('4-9 違うシート', await okNow())); await tabto('box')
    drag = (w == 1360)
    acts = [lambda: pg.click('[data-act=tabdata]'),
            lambda: pg.click('#tabs [data-act=tab]:has-text("モジュール4")'),
            lambda: put(B, 'cols', drag), lambda: showme('hist'), lambda: binsize(0.02),
            addsheet, lambda: put(S, 'cols'), lambda: showme('hist'),
            addsheet, lambda: put(S, 'cols', drag), lambda: put(L, 'detail', drag), lambda: mark('circle'),
            lambda: mark('box'), lambda: put(R, 'rows'),
            addsheet, multi48,
            wrong_then_box, lambda: rename('盗塁は、パのほうが走る人と走らない人に分かれる'),
            lambda: tabto('hist'), lambda: rename('盗塁は、ほとんどの選手が10個未満。30個以上は3人だけ')]
    await pg.evaluate("tutStart('m4')"); await pg.wait_for_timeout(300)
    k = n = 0
    while True:
        if await pg.evaluate('!tut||!!tut.end'): break
        x = await pg.evaluate("(()=>{const x=curStep(),g=curLesson().stages[tut.stage];return {no:g.no,kind:x.ask?'ask':x.check?'do':'note',answer:x.answer,pre:tut.ok,say:(x.say||x.ask||'').slice(0,24),after:x.after||'',text:x.say||''}})()")
        if x['kind'] == 'ask':
            ch = await pg.query_selector_all('[data-act=tutpick]'); await ch[x['answer'] if x['answer'] is not None else 0].click(); await pg.wait_for_timeout(120)
        elif x['kind'] == 'do':
            if x['pre']: bad.append((n, x['no'], 'すでに達成', x['say']))
            await acts[k](); k += 1; await pg.wait_for_timeout(400)
            if not await pg.evaluate('tut.ok'): bad.append((n, x['no'], '未達成', x['say']))
        viz = await pg.evaluate("""(()=>{const v=document.querySelector('#viz'); if(!v||st.view!=='sheet') return {};
          const tips=[...v.querySelectorAll('[data-tip]')].map(e=>e.getAttribute('data-tip').replace(/<[^>]+>/g,' ').replace(/\\s+/g,' ').trim());
          const sh=sheet(), bp=sh.cols.find(c=>c.bin); let hist=null, out=null;
          if(bp){ const c=compute(sh); hist=c.marks.map(m=>[m.d[pk(bp)], m.rows.length]).sort((a,b)=>a[0]-b[0]) }
          if(sh.marks.type==='box'){ const t=tbl(sh), f=sh.cols[0].f, g={};
            for(const r of t.rows){ const k=sh.rows.length?val(t,r,sh.rows[0].f):'全体'; (g[k]=g[k]||[]).push([val(t,r,f),val(t,r,'選手名')]) }
            out={}; for(const k in g){ const vs=g[k].map(x=>x[0]).sort((a,b)=>a-b), q=x=>{const h=(vs.length-1)*x,i=Math.floor(h);return vs[i]+(h-i)*((vs[i+1]??vs[i])-vs[i])};
              const q1=q(.25),q3=q(.75),i=q3-q1; out[k]=g[k].filter(x=>x[0]<q1-1.5*i||x[0]>q3+1.5*i).map(x=>x[1]+' '+x[0]) } }
          return {hist, out, status:(document.querySelector('#status')||{innerText:''}).innerText.split('　')[0], tips}})()""")
        log.append((x['no'], x['kind'], x['say'], x['after'] or x['text'], viz))
        if w == 1360 and x['kind'] != 'do' and x['no'] in ('4-2', '4-3', '4-4', '4-5', '4-6', '4-7', '4-8'): await pg.screenshot(path=f"work/m4_{w}_{x['no']}_{n}.png")
        if x['kind'] == 'do' and w != 1360 and x['no'] in ('4-3', '4-7', '4-8'): await pg.screenshot(path=f"work/m4_{w}_{x['no']}_{n}.png")
        await pg.click('[data-act=tutnext]'); await pg.wait_for_timeout(80); n += 1
    names = await pg.evaluate("st.sheets.map(s=>s.name)")
    return n, k, bad, early, log, names

async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for w, h in ((1360, 820), (1093, 500), (390, 800)):
            pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3000)
            n, k, bad, early, log, names = await run(pg, w)
            premature = [e for e in early if e[1]]
            print(w, 'steps', n, 'actions', k, 'problems', bad, 'premature', premature, errs)
            out[w] = log
            if w == 1360:
                print('  sheets', names)
                for l in log: print('  ', l[0], l[1], l[2], '|', l[4].get('status'), '|', l[4].get('hist') or '', l[4].get('out') or '')
            await pg.close()
        await b.close()
    json.dump({str(k): v for k, v in out.items()}, open('work/test14.log.json', 'w'), ensure_ascii=False, indent=1)
asyncio.run(main())
