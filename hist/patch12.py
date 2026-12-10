import sys
# フィルターの「範囲のスライダー」（2026-12-10、002）
# - 数値・日付の範囲フィルターに、つまみ2つのスライダー。小窓（数を入れる欄と連動）と、フィルターカード（その場で動かせる）
# - 数値は、データの小数の桁で刻む。日付は、データにある日付を順にたどる（2024-01 のような年月もそのまま扱う）
# - 値の持ち方は今までどおり（lo・hi に値。カードから作ったばかりで未指定の側は null＝最小・最大）
# - 日付の範囲の欄を type=date から text に（年月だけの値が入らなかったため）
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)

# 1) スライダーの部品
rep("""function filterCards(sh) {""",
"""// 範囲のスライダー：数値はデータの小数の桁で刻み、日付はデータにある日付を順にたどる
function rangeSpec(t, f) {
  const c = col(t, f), i = t.ix[f], vs = t.rows.map(r => r[i]).filter(v => v != null);
  if (c.type === 'date') { const u = [...new Set(vs)].sort(); return { date: true, u, min: 0, max: Math.max(0, u.length - 1), step: 1 }; }
  const n = vs.filter(v => typeof v === 'number' && isFinite(v)), dec = Math.min(4, n.reduce((a, v) => { const m = /\\.(\\d+)$/.exec(String(v)); return Math.max(a, m ? m[1].length : 0); }, 0));
  return { dec, min: n.length ? Math.min(...n) : 0, max: n.length ? Math.max(...n) : 0, step: Math.pow(10, -dec) };
}
const rPos = (sp, v, end) => { if (v == null) return end ? sp.max : sp.min; if (!sp.date) return Math.min(sp.max, Math.max(sp.min, v)); const k = sp.u.findIndex(x => end ? x > v : x >= v); return end ? (k < 0 ? sp.max : Math.max(0, k - 1)) : (k < 0 ? sp.max : k); };
const rVal = (sp, x) => sp.date ? sp.u[x] : +(+x).toFixed(sp.dec);
const rTxt = (sp, x) => sp.date ? sp.u[x] : rVal(sp, x).toLocaleString('ja-JP', { minimumFractionDigits: sp.dec, maximumFractionDigits: sp.dec });
function rangeHTML(sp, lo, hi, attr, name) {
  const a = rPos(sp, lo, 0), b = rPos(sp, hi, 1), w = sp.max - sp.min || 1;
  return `<div class="pb-range" ${attr} style="--a:${((a - sp.min) / w * 100).toFixed(2)}%;--b:${((b - sp.min) / w * 100).toFixed(2)}%"><div class="pb-range__track"></div>
    <input type="range" data-rr="lo" min="${sp.min}" max="${sp.max}" step="${sp.step}" value="${a}" aria-label="${esc(name)}の最小">
    <input type="range" data-rr="hi" min="${sp.min}" max="${sp.max}" step="${sp.step}" value="${b}" aria-label="${esc(name)}の最大"></div>
    <p class="pb-rampl pb-range__v"><span data-rv="lo">${esc(rTxt(sp, a))}</span><span>〜</span><span data-rv="hi">${esc(rTxt(sp, b))}</span></p>`;
}
// つまみを動かしたとき：交差させず、色の帯と数字を更新して、値を返す
function rangeMove(box, sp, moved) {
  const lo = box.querySelector('[data-rr=lo]'), hi = box.querySelector('[data-rr=hi]');
  if (+lo.value > +hi.value) { if (moved === 'lo') lo.value = hi.value; else hi.value = lo.value; }
  const w = sp.max - sp.min || 1;
  box.style.setProperty('--a', ((lo.value - sp.min) / w * 100).toFixed(2) + '%'); box.style.setProperty('--b', ((hi.value - sp.min) / w * 100).toFixed(2) + '%');
  const v = box.nextElementSibling; if (v) { v.querySelector('[data-rv=lo]').textContent = rTxt(sp, +lo.value); v.querySelector('[data-rv=hi]').textContent = rTxt(sp, +hi.value); }
  return { lo: rVal(sp, +lo.value), hi: rVal(sp, +hi.value) };
}
function filterCards(sh) {""")
rep(""".pb-fcard h3{margin-top:0}""",
""".pb-fcard h3{margin-top:0}
.pb-range{position:relative;height:28px;margin:0 var(--space-2);--a:0%;--b:100%}
.pb-range__track{position:absolute;left:0;right:0;top:12px;height:4px;border-radius:2px;background:linear-gradient(90deg,var(--outline-variant) var(--a),var(--primary) var(--a),var(--primary) var(--b),var(--outline-variant) var(--b))}
.pb-range input{position:absolute;left:-9px;width:calc(100% + 18px);top:0;height:28px;margin:0;background:none;pointer-events:none;-webkit-appearance:none;appearance:none}
.pb-range input::-webkit-slider-runnable-track{background:none;height:28px}
.pb-range input::-moz-range-track{background:none}
.pb-range input::-webkit-slider-thumb{-webkit-appearance:none;pointer-events:auto;width:18px;height:18px;margin-top:5px;border-radius:50%;background:var(--surface);box-shadow:inset 0 0 0 2px var(--primary),0 1px 2px rgba(0,0,0,.25);cursor:pointer}
.pb-range input::-moz-range-thumb{pointer-events:auto;width:18px;height:18px;border:0;border-radius:50%;background:var(--surface);box-shadow:inset 0 0 0 2px var(--primary),0 1px 2px rgba(0,0,0,.25);cursor:pointer}
.pb-range input:focus{outline:none}
.pb-range input:focus-visible::-webkit-slider-thumb{outline:2px solid var(--primary);outline-offset:2px}
.pb-range input:focus-visible::-moz-range-thumb{outline:2px solid var(--primary);outline-offset:2px}
.pb-range__v{margin:var(--space-1) 0 var(--space-2)}
@media (max-width:839.98px){.pb-range{height:40px}.pb-range__track{top:18px}.pb-range input,.pb-range input::-webkit-slider-runnable-track{height:40px}.pb-range input::-webkit-slider-thumb{width:24px;height:24px;margin-top:8px}.pb-range input{left:-12px;width:calc(100% + 24px)}}""")

# 2) フィルターカード：範囲はスライダー
rep("""    if (fl.kind !== 'set') return `<section class="pb-fcard"><h3>${esc(fl.f)}</h3><p class="pb-rampl"><span>${fl.lo == null ? '最小' : esc(fl.lo)}</span><span>〜</span><span>${fl.hi == null ? '最大' : esc(fl.hi)}</span></p><button class="am-btn am-btn--text" data-act="fcedit" data-i="${i}">範囲を変える</button></section>`;""",
"""    if (fl.kind !== 'set') return `<section class="pb-fcard"><h3>${esc(fl.f)}</h3>${rangeHTML(rangeSpec(t, fl.f), fl.lo, fl.hi, `data-frc="${i}"`, fl.f)}<button class="am-btn am-btn--text" data-act="fcedit" data-i="${i}">数で指定する</button></section>`;""")

# 3) 小窓：スライダーと、数を入れる欄を連動
rep("""    const ty = c.type === 'date' ? 'date' : 'number';
    openDialog(`<h2 class="am-dialog__title" id="dlgT">フィルター [${esc(f)}]</h2><p class="am-dialog__text">値の範囲を指定します。集計前の行に適用します。</p>
     <div class="pb-two"><label class="am-field"><input class="am-input" id="fLo" type="${ty}" step="any" placeholder=" " value="${esc(cur && cur.lo != null ? cur.lo : lo)}"><span class="am-field__label">最小</span></label>
     <label class="am-field"><input class="am-input" id="fHi" type="${ty}" step="any" placeholder=" " value="${esc(cur && cur.hi != null ? cur.hi : hi)}"><span class="am-field__label">最大</span></label></div>${actions}`,""",
"""    const ty = c.type === 'date' ? 'text' : 'number', sp = rangeSpec(t, f);
    openDialog(`<h2 class="am-dialog__title" id="dlgT">フィルター [${esc(f)}]</h2><p class="am-dialog__text pb-ph">値の範囲を指定します。つまみを動かすか、数を入れます。集計前の行に適用します。</p>
     ${rangeHTML(sp, cur ? cur.lo : null, cur ? cur.hi : null, 'id="fRng"', f)}
     <div class="pb-two"><label class="am-field"><input class="am-input" id="fLo" type="${ty}" step="any" placeholder=" " value="${esc(cur && cur.lo != null ? cur.lo : lo)}"><span class="am-field__label">最小</span></label>
     <label class="am-field"><input class="am-input" id="fHi" type="${ty}" step="any" placeholder=" " value="${esc(cur && cur.hi != null ? cur.hi : hi)}"><span class="am-field__label">最大</span></label></div>${actions}`,""")
# 小窓で適用するとき：データの端と同じ値なら、その側は制限なしとして保存（スライダーと同じ扱い）
rep("""      () => { const g = id => { const x = $(id).value; return x === '' ? null : ty === 'number' ? +x : x; }; put({ f, kind: 'range', lo: g('#fLo'), hi: g('#fHi') }); });""",
"""      () => { const g = id => { const x = $(id).value.trim(); return x === '' ? null : ty === 'number' ? +x : x; }; let a = g('#fLo'), b = g('#fHi');
        if (ty === 'number' && ((a != null && !isFinite(a)) || (b != null && !isFinite(b)))) return snack('最小と最大には、数を入れます。');
        if (a != null && b != null && a > b) [a, b] = [b, a];
        put({ f, kind: 'range', lo: a, hi: b }); });
    st.dlgRange = sp;""")

# 4) 操作：動かしている間は表示だけ、離したら反映
rep("""document.addEventListener('input', e => {
  if (e.target.closest && e.target.closest('#fPtop')) return fTopPreview();""",
"""document.addEventListener('input', e => {
  const rb = e.target.closest && e.target.closest('.pb-range');
  if (rb) {
    if (rb.id === 'fRng') { const r = rangeMove(rb, st.dlgRange, e.target.dataset.rr), lo = $('#fLo'), hi = $('#fHi'); lo.value = r.lo; hi.value = r.hi; }
    else { const t = tbl(sheet()), fl = sheet().filters[+rb.dataset.frc]; if (fl) rangeMove(rb, rangeSpec(t, fl.f), e.target.dataset.rr); }
    return;
  }
  if ((e.target.id === 'fLo' || e.target.id === 'fHi') && $('#fRng')) {
    const sp = st.dlgRange, x = e.target.value.trim(), v = x === '' ? null : sp.date ? x : +x, end = e.target.id === 'fHi';
    if (v == null || sp.date || isFinite(v)) { const inp = $(`#fRng [data-rr=${end ? 'hi' : 'lo'}]`); inp.value = rPos(sp, v, end); rangeMove($('#fRng'), sp, end ? 'hi' : 'lo'); }
    return;
  }
  if (e.target.closest && e.target.closest('#fPtop')) return fTopPreview();""")
rep("""  } else if (e.target.dataset && e.target.dataset.fct != null) {""",
"""  } else if (e.target.dataset && e.target.dataset.rr && e.target.closest('[data-frc]')) {
    const rb = e.target.closest('[data-frc]'), i = +rb.dataset.frc, fl = sheet().filters[i]; if (!fl) return;
    const r = rangeMove(rb, rangeSpec(tbl(sheet()), fl.f), e.target.dataset.rr);
    commit(() => { const x = sheet().filters[i]; x.lo = r.lo; x.hi = r.hi; });
    const again = document.querySelector(`[data-frc="${i}"] [data-rr=${e.target.dataset.rr}]`); if (again) again.focus(); // 描き直しても、キーボードで続けて動かせるように
  } else if (e.target.dataset && e.target.dataset.fct != null) {""")
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
