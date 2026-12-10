import sys
# 2026-12-11：マークの大きさを調整する（宮崎さんの要望：散布図で丸の大きさを変えたい）
# - Tableau と同じく、「マーク」の「サイズ」を押すと小窓が開き、スライダーで全体の大きさを変えられる（0.4〜3倍）
#   「サイズ」はこれまでどおり、メジャーを置く場所でもある（置くと値の大きさで変わり、スライダーはその全体を拡大・縮小）
# - 対象は点（円・散布図）・四角・箱ひげ図の点。セル一杯に描く場合（表の形）と文字は変えない
# - スライダーを動かしている間は画面だけ変え、「適用」で1回だけ記録する（元に戻すが1回で戻る）
# - プロンプト欄：大きくしたら「点を大きめにして」、小さくしたら「点を小さめにして」
# - チュートリアルの判定 {markSize:'bigger'|'smaller'|数}
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)

# 1) 描くとき：大きさの倍率
rep("""  let sizeMax = 0; const ksz = mk.size && isM(mk.size) ? pk(mk.size) : null;""",
"""  let sizeMax = 0; const ksz = mk.size && isM(mk.size) ? pk(mk.size) : null, KS = sizePreview != null ? sizePreview : (sh.markSize || 1);""")
rep("""        else { const z = ksz ? 4 + R(m) * 12 : 6; o.push(`<rect""",
"""        else { const z = (ksz ? 4 + R(m) * 12 : 6) * KS; o.push(`<rect""")
rep("""        const rmax = free ? Math.min(uw, uh) / 2 - 3 : 18, r = ksz ? 3 + R(m) * (rmax - 3) : free ? rmax * .6 : type === 'box' ? 4 : 5;""",
"""        const rmax = free ? Math.min(uw, uh) / 2 - 3 : 18, r = (ksz ? 3 + R(m) * (rmax - 3) : free ? rmax * .6 : type === 'box' ? 4 : 5) * (free ? 1 : KS);""")

# 2) 「サイズ」を押すと小窓
rep("""data-drop="${k}"${k === 'color' ? ' data-act="coloredit" role="button" tabindex="0" title="色の編集"' : ''}>""",
"""data-drop="${k}"${k === 'color' ? ' data-act="coloredit" role="button" tabindex="0" title="色の編集"' : k === 'size' ? ' data-act="sizeedit" role="button" tabindex="0" title="サイズの調整"' : ''}>""")
rep("""function openColor() {""",
"""// マークの大きさ：スライダーを動かしている間は sizePreview で画面だけ変え、「適用」で1回だけ記録する
let sizePreview = null;
const sizeTxt = k => '×' + (+k).toFixed(1);
function openSize() {
  const sh = sheet(), k = sh.markSize || 1, p = sh.marks.size;
  openDialog(`<h2 class="am-dialog__title" id="dlgT">サイズ</h2>
   <p class="am-dialog__text pb-ph">点や四角の大きさを、全体で変えます。${p ? `いまは「${esc(plabel(p, sh))}」の大きさで、点ごとに大きさが変わっています。その全体を大きく・小さくします。` : 'メジャーを「サイズ」にドラッグすると、値の大きさで点ごとに大きさが変わります。'}</p>
   <div class="pb-szrow"><span>小さく</span><input type="range" id="szR" min="0.4" max="3" step="0.1" value="${k}" aria-label="マークの大きさ"><span>大きく</span><output id="szV">${sizeTxt(k)}</output></div>
   <div class="am-dialog__actions"><button type="button" class="am-btn am-btn--text" data-act="sizereset" style="margin-right:auto">元の大きさ</button><button type="button" class="am-btn am-btn--text" data-act="sizecancel">キャンセル</button><button class="am-btn">適用</button></div>`,
    () => { const v = +$('#szR').value; sizePreview = null; commit(() => { const s2 = sheet(); if (Math.abs(v - 1) < 1e-9) delete s2.markSize; else s2.markSize = v; }); });
  // グラフを隠さないよう、背景を暗くせず、「サイズ」のボタンの横に出す（Tableau の小さなスライダーと同じ）
  const d = $('#dlg'), f = $('.am-dialog', d), b = $('.pb-slot[data-drop="size"]');
  d.classList.add('is-pop');
  if (b && f) { const r = b.getBoundingClientRect(), fw = f.offsetWidth, fh = f.offsetHeight;
    let x = r.right + 8, y = r.top; if (x + fw > innerWidth - 8) x = Math.max(8, innerWidth - fw - 8);
    if (y + fh > innerHeight - 8) y = Math.max(8, innerHeight - fh - 8);
    if (innerWidth < 600) { x = (innerWidth - fw) / 2; y = innerHeight - fh - 8; }
    f.style.left = x + 'px'; f.style.top = y + 'px'; }
}
function openColor() {""")
rep("""  coloredit() { openColor(); },""",
"""  coloredit() { openColor(); },
  sizeedit() { openSize(); },
  sizereset() { const r = $('#szR'); if (r) { r.value = 1; $('#szV').textContent = sizeTxt(1); sizePreview = 1; renderViz(); } },
  sizecancel() { sizePreview = null; closeDialog(); renderViz(); },""")
# 小窓を Esc や外で閉じたときも、見た目を戻す
rep("""function closeDialog() { $('#dlg').hidden = true;""",
"""function closeDialog() { if (sizePreview != null) { sizePreview = null; setTimeout(() => { if (st.view === 'sheet') renderViz(); }); } $('#dlg').classList.remove('is-pop'); $('#dlg').hidden = true;""")
rep("""document.addEventListener('input', e => {""",
"""document.addEventListener('input', e => {
  if (e.target.id === 'szR') { sizePreview = +e.target.value; $('#szV').textContent = sizeTxt(sizePreview); renderViz(); return; }""")
rep(""".pb-hlrow{display:flex;""",
""".am-scrim.is-pop{background:transparent;align-items:flex-start;justify-content:flex-start}
.am-scrim.is-pop .am-dialog{position:absolute;width:min(360px,calc(100vw - 24px));box-shadow:0 4px 16px rgba(0,0,0,.22)}
.pb-szrow{display:flex;align-items:center;gap:var(--space-2);margin:var(--space-2) 0 var(--space-4);font:400 13px/20px var(--font-sans);color:var(--on-surface-variant)}
.pb-szrow input{flex:1;min-width:0;accent-color:var(--primary)}
.pb-szrow output{min-width:3.2em;text-align:right;font-variant-numeric:tabular-nums;color:var(--on-surface)}
.pb-hlrow{display:flex;""")

# 3) プロンプト欄
rep("""    o.form = (ty === 'circle' && v.colM.length && v.rowM.length ? '散布図' : bb ? 'ヒストグラム' : FORM[ty]) + 'にして' + (cut ? '、軸は値の幅に合わせて' : '')""",
"""    const ksz2 = (ty === 'circle' || ty === 'square' || ty === 'box') && sh.markSize ? (sh.markSize > 1 ? '、点を大きめにして' : sh.markSize < 1 ? '、点を小さめにして' : '') : '';
    o.form = (ty === 'circle' && v.colM.length && v.rowM.length ? '散布図' : bb ? 'ヒストグラム' : FORM[ty]) + 'にして' + (cut ? '、軸は値の幅に合わせて' : '') + ksz2""")

# 4) チュートリアルの判定
rep("""  if (c.filterRange) {""",
"""  if (c.markSize != null) { const k = sh.markSize || 1; return c.markSize === 'bigger' ? k > 1 : c.markSize === 'smaller' ? k < 1 : Math.abs(k - c.markSize) < 1e-9; }
  if (c.filterRange) {""")
# 5) 使い方と用語
rep("""<dt>サマリ</dt>""", """<dt>サイズ</dt><dd>「マーク」の「サイズ」を押すと、点や四角の大きさをスライダーで変えられます。メジャーを「サイズ」にドラッグすると、値の大きさで点ごとに大きさが変わります。</dd>
<dt>サマリ</dt>""")
rep("""  const d = $('#dlg'); dlgOpener = document.activeElement; dlgOk = ok;""",
"""  const d = $('#dlg'); dlgOpener = document.activeElement; dlgOk = ok; d.classList.remove('is-pop');""")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
