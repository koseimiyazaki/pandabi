import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1360,'height':820}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        await pg.route('**/cdnjs.cloudflare.com/**',lambda r:r.abort())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3000)
        await pg.evaluate("tutStart('m6')"); await pg.wait_for_timeout(300)
        T="(c)=>tutCond(c,sheet())"; KF={"filterOnly":{"f":"地方","only":["近畿"]}}
        print('no filter',await pg.evaluate(T,KF))
        await pg.evaluate("commit(()=>{sheet().filters.push({f:'地方',kind:'set',ex:[]})})"); print('all checked',await pg.evaluate(T,KF))
        await pg.evaluate("commit(()=>{sheet().filters[0].ex=['中部','九州','北海道','四国','東北','沖縄','関東']})"); print('近畿+中国',await pg.evaluate(T,KF))
        await pg.evaluate("commit(()=>{sheet().filters[0].ex.push('中国')})"); print('近畿 only',await pg.evaluate(T,KF))
        await pg.evaluate("commit(()=>{sheet().filters[0].ex=['中部','九州','北海道','四国','東北','沖縄','関東','近畿']})"); print('中国 only',await pg.evaluate(T,KF))
        await pg.evaluate("commit(()=>{sheet().filters[0].ex=['中部','九州','北海道','四国','東北','沖縄','関東','中国']})")
        # 6-6を飛ばす道：地図を作ってから、一覧で6-7へ
        await pg.evaluate("commit(()=>{const s=sheet(),t=tbl(s);s.marks.detail=newPill(t,'市区町村');s.marks.color=newPill(t,'人口増減率(%)');s.marks.type='map'})")
        await pg.evaluate("tut.stage=5;tut.step=0;tutEnter();render()"); await pg.wait_for_timeout(300)
        await pg.click('[data-act=tutoutline]'); await pg.wait_for_timeout(200); print('outline',await pg.evaluate("[...document.querySelectorAll('[data-act=tutjump]')].map(e=>e.innerText.replace(/\\s+/g,' '))"))
        await pg.screenshot(path='work/m6_outline.png')
        await pg.click('[data-act=tutjump][data-i="6"]'); await pg.wait_for_timeout(400)
        print('at',await pg.evaluate("[tut.stage,tut.step,tut.ok]")); await pg.click('[data-act=tutnext]'); await pg.wait_for_timeout(200); print('next',await pg.evaluate("[tut.stage,tut.step,tut.ok]"))
        print(errs); await b.close()
asyncio.run(main())
