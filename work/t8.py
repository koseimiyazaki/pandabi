import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1360,'height':820}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        await pg.route('**/cdnjs.cloudflare.com/**',lambda r:r.abort())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3000)
        await pg.click('.pb-slot[data-drop=color]'); await pg.wait_for_timeout(250)
        print('options:',await pg.evaluate("[...document.querySelectorAll('#cP option')].map(o=>o.textContent)")); await pg.screenshot(path='work/p_dlg.png')
        await pg.select_option('#cP','pastel'); await pg.click('#dlg button.am-btn:not(.am-btn--text)'); await pg.wait_for_timeout(200); print('palette ->',await pg.evaluate("sheet().palette"))
        # デフォルメ地図×地方
        await pg.evaluate("""()=>{const t=st.tables.find(t=>t.name==='自治_都道府県');commit(()=>{const s=newSheet(t.name);st.sheets=[s];st.cur=0;s.palette='pastel';s.marks.detail=newPill(t,'都道府県');s.marks.color=newPill(t,'地方');s.marks.type='map';s.mapStyle='deform'})}""")
        await pg.wait_for_timeout(600); await pg.screenshot(path='work/p_map.png')
        # 積み上げ棒・折れ線・散布図（マクドナルド）
        await pg.evaluate("""()=>{const t=st.tables.find(t=>t.name==='マクドナルド_栄養成分');commit(()=>{const s=newSheet(t.name);st.sheets=[s];st.cur=0;s.palette='pastel';s.rows=[newPill(t,'カテゴリー')];s.cols=[newPill(t,'カロリー_kcal')];s.marks.color=newPill(t,'カテゴリー');s.showLabels=true})}""")
        await pg.wait_for_timeout(600); await pg.screenshot(path='work/p_bar.png')
        await pg.evaluate("""()=>{const t=tbl(sheet());commit(()=>{const s=sheet();s.rows=[newPill(t,'たんぱく質_g')];s.agg=false;s.showLabels=false;s.marks.detail=newPill(t,'品目')})}"""); await pg.wait_for_timeout(600); await pg.screenshot(path='work/p_scatter.png')
        await pg.evaluate("""()=>{const t=st.tables.find(t=>t.name==='観光_月別_宿泊推移_縦');commit(()=>{const s=newSheet(t.name);st.sheets=[s];st.cur=0;s.palette='pastel';s.cols=[newPill(t,'年月')];s.rows=[newPill(t,'延べ宿泊者数_人泊')];s.marks.color=newPill(t,'区分');s.marks.type='line'})}"""); await pg.wait_for_timeout(600); await pg.screenshot(path='work/p_line.png')
        r=await pg.evaluate("async()=>{try{const x=await buildImage();return Object.keys(x).join()}catch(e){return 'ERR '+e.message}}"); print('image:',r)
        # 数値を色に：パステルの1色の濃淡
        await pg.evaluate("""()=>{const t=st.tables.find(t=>t.name==='自治_都道府県');commit(()=>{const s=newSheet(t.name);st.sheets=[s];st.cur=0;s.palette='pastel';s.marks.detail=newPill(t,'都道府県');s.marks.color=newPill(t,'最低賃金(円)');s.marks.type='map'})}"""); await pg.wait_for_timeout(600); await pg.screenshot(path='work/p_seq.png')
        await pg.evaluate("document.documentElement.dataset.theme='dark';render()"); await pg.wait_for_timeout(400)
        await pg.evaluate("""()=>{const t=tbl(sheet());commit(()=>{sheet().marks.color=newPill(t,'地方');sheet().mapStyle='deform'})}"""); await pg.wait_for_timeout(500); await pg.screenshot(path='work/p_dark.png')
        # 古い保存に pastel がなくても、知らない名前でも落ちない
        await pg.evaluate("commit(()=>{sheet().palette='zzz'})"); await pg.wait_for_timeout(300)
        print('errors',errs); await b.close()
asyncio.run(main())
