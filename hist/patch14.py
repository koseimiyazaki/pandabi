import sys
# 2026-12-11：依頼 requests/2026-12-10-kyocho-jiku-summary.md の3機能（モジュール7で使う）
#  3 サマリ：「データ ソース」に「表／サマリ」のタブ。1列1枚のカード（数の列はヒストグラムと最小・中央値・最大、
#    分ける列は種類の数と上位5つ、どの列も空欄の件数）。計算は表ごとに一度だけ（t._sum）
#  2 軸に0を含めない：メジャーのピルのメニュー「軸に 0 を含める」。点（散布図）と折れ線だけ切れる。
#    既定は、散布図（列と行の両方にメジャー）だけ「含めない」。棒・エリア・箱ひげ図は常に含める。
#    散布図行列のセルを小さくできるようにした（1366×768 で 3×3 が収まる）。縦軸の目盛りが詰まるときは間引く
#  1 強調：色の編集に「強調」。項目を色に置いたときは値を選ぶ（検索つき、値ごとに色を選べる）、
#    数値を色に置いたときは「ある値より上／下だけ」。選ばなかったものはグレー。強調中の傾向線は全体で1本
#  判定 tutCond：{dsSum:true}、{hl:['兵庫県']}、{hlNum:{dir:'gt', v:0}}、{axisZero:false}
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)

# ---------- CSS ----------
rep(""".pb-table{border-collapse:collapse;""",
""".pb-sumgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:var(--space-3);max-width:1400px}
.pb-sumcard{border:1px solid var(--outline-variant);border-radius:var(--radius-sm);padding:var(--space-2) var(--space-3) var(--space-3);min-width:0;background:var(--surface)}
.pb-sumcard h3{display:flex;align-items:center;gap:var(--space-2);margin:0 0 var(--space-2);font:500 14px/20px var(--font-sans);min-width:0}
.pb-sumcard h3 b{font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.pb-sumcard h3 .pb-ti{flex:none;width:auto}
.pb-sumcard svg{display:block;width:100%;height:48px}
.pb-sumcard dl{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 var(--space-2);margin:var(--space-1) 0 0;font:400 12px/16px var(--font-sans);font-variant-numeric:tabular-nums}
.pb-sumcard dt{color:var(--on-surface-variant)}.pb-sumcard dd{margin:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pb-sumtop{list-style:none;margin:0;padding:0;font:400 12px/16px var(--font-sans);font-variant-numeric:tabular-nums}
.pb-sumtop li{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,4fr) auto;gap:var(--space-2);align-items:center;margin-bottom:2px}
.pb-sumtop span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pb-sumtop i{display:block;height:8px;border-radius:2px;background:var(--viz-chic-1-2)}
.pb-sumn{margin:var(--space-1) 0 0;font:400 12px/16px var(--font-sans);color:var(--on-surface-variant)}
.pb-sumnull{margin:var(--space-2) 0 0;font:400 12px/16px var(--font-sans);color:var(--on-surface-variant)}
.pb-sumnull.is-on{color:var(--error);font-weight:500}
.pb-hlrow{display:flex;align-items:center;gap:var(--space-2)}.pb-hlrow label{flex:1;min-width:0}
.pb-hlrow select{flex:none;max-width:9em}
.pb-table{border-collapse:collapse;""")

# ---------- 2 軸：0 を含めるか ----------
rep("""function resolveType(sh, v) {""",
"""// 軸に 0 を含めるか。切れるのは点（散布図など）と折れ線だけ。棒・エリア・箱ひげ図は長さや位置で量を表すので常に含める。
// 既定は、散布図（列と行の両方にメジャーがある点のグラフ）だけ「含めない」。散布図行列で毎回直さずに済むように（Tableau の既定は「含める」）
const axisCut = type => type === 'circle' || type === 'line';
function axisZero(p, type, v) { if (!axisCut(type)) return true; if (p.zero != null) return !!p.zero; return !(type === 'circle' && v && v.colM.length && v.rowM.length); }
function resolveType(sh, v) {""")
rep("""    const k = pk(p); let lo = 0, hi = 0;
    if (stacked)""",
"""    const k = pk(p); let lo = 0, hi = 0, z = stacked || axisZero(p, type, v);
    if (stacked)""")
rep("""    else for (const m of marks) { const x = m.m[k]; if (x != null) { hi = Math.max(hi, x); lo = Math.min(lo, x); } }
    sc[k] = nice(lo, hi, 5);""",
"""    else for (const m of marks) { const x = m.m[k]; if (x != null) { if (!z) { lo = hi = x; z = true; } hi = Math.max(hi, x); lo = Math.min(lo, x); } }
    sc[k] = nice(lo, hi, 5);""")
# 散布図行列：セルを小さくできるように（点のグラフで、メジャーを複数並べたとき）
rep("""  if (hasX) uw = Math.max(150, Math.floor((W - left - 8) / (nc * cm)));""",
"""  const mtx = type === 'circle' && hasX && hasY && (cm > 1 || rm > 1);
  if (hasX) uw = Math.max(mtx ? 110 : 150, Math.floor((W - left - 8) / (nc * cm)));""")
rep("""  if (hasY) uh = Math.max(130, Math.floor((H - top - bottom - 4) / (nr * rm)));""",
"""  if (hasY) uh = Math.max(mtx ? 76 : 130, Math.floor((H - top - bottom - 4) / (nr * rm)));""")
rep("""    for (const tk of s.ticks) { const y = sy(p, ri, mj, tk); o.push(L(left, y, left + plotW, y, tk === 0 ? 'var(--outline)' : 'var(--outline-variant)')); o.push(T(left - 6, y, s.fmt(tk), { anchor: 'end', mid: 1, px: 11, fill: sub })); }""",
"""    const evy = s.ticks.length > 1 && (uh - 16) / (s.ticks.length - 1) < 15 * VS ? 2 : 1;
    s.ticks.forEach((tk, ti) => { const y = sy(p, ri, mj, tk); o.push(L(left, y, left + plotW, y, tk === 0 ? 'var(--outline)' : 'var(--outline-variant)')); if (ti % evy === 0) o.push(T(left - 6, y, s.fmt(tk), { anchor: 'end', mid: 1, px: 11, fill: sub })); });""")
# ピルのメニュー
rep("""      items.push(...(c.type === 'num' ? Object.keys(AGG) : ['cnt', 'cntd']).map(a => ({ label: AGG[a], checked: p.agg === a, fn: set(q => q.agg = a) })));
    }
  }""",
"""      items.push(...(c.type === 'num' ? Object.keys(AGG) : ['cnt', 'cntd']).map(a => ({ label: AGG[a], checked: p.agg === a, fn: set(q => q.agg = a) })));
    }
  }
  if (isM(p) && onShelf && lastView) {
    const ty = resolveType(sh, lastView), z = axisZero(p, ty, lastView);
    items.push({ divider: 1 }, axisCut(ty) ? { label: '軸に 0 を含める', checked: z, fn: set(q => { q.zero = !z; }) } : { label: '軸に 0 を含める（棒などは常に）', checked: true, fn: () => {} });
  }""")
# 指示文
rep("""    o.form = (ty === 'circle' && v.colM.length && v.rowM.length ? '散布図' : bb ? 'ヒストグラム' : FORM[ty]) + 'にして' + (mk.color ? '、' + (isD(mk.color) ? dn(mk.color) : mn(mk.color)) + 'で色分けして' + (() => {""",
"""    const hc = mk.color ? colorCfg(sh).hl : null, hlTxt = !hc ? '' : Array.isArray(hc) ? (hc.length ? list(hc) + 'だけを強調して' : '') : mn(mk.color) + 'が' + fmtN(hc.v) + 'より' + (hc.dir === 'lt' ? '下' : '上') + 'だけを強調して';
    const cut = axisCut(ty) && [...v.colM, ...v.rowM].some(p => !axisZero(p, ty, v));
    o.form = (ty === 'circle' && v.colM.length && v.rowM.length ? '散布図' : bb ? 'ヒストグラム' : FORM[ty]) + 'にして' + (cut ? '、軸は値の幅に合わせて' : '') + (hlTxt ? '、' + hlTxt : mk.color ? '、' + (isD(mk.color) ? dn(mk.color) : mn(mk.color)) + 'で色分けして' + (() => {""")

# ---------- 1 強調 ----------
# 項目を色に置いたとき
rep("""      colorOf = m => cmap.get(m.d[k]);
    } else {""",
"""      colorOf = m => cmap.get(m.d[k]);
      const hl = colorCfg(sh).hl;
      if (Array.isArray(hl) && hl.length) {
        // 強調：選んだ値だけに色、ほかはグレー。色は選んだ順に色の組から割り当て、値ごとに選び直せる
        const hc = colorCfg(sh).hlc || [], hm = new Map();
        hl.forEach((x, i) => hm.set(x, Object.assign({ hl: true }, vizColor(pal, hc[i] != null ? +hc[i] : i, 0))));
        colorOf = m => hm.get(m.d[k]) || GREY;
        legend = `<h3>${esc(plabel(mk.color, sh))}</h3><ul class="am-legend" data-act="coloredit" title="色の編集">${hl.map(x => `<li><i class="pb-sw" style="background:${hm.get(x).c}"></i>${esc(fmtD(mk.color, x))}</li>`).join('')}<li><i class="pb-sw" style="background:${GREY.c}"></i>そのほか</li></ul>`;
      }
    } else {""")
# 数値を色に置いたとき
rep("""      const cf = colorCfg(sh), custom = xs.length && (""",
"""      const cf = colorCfg(sh), hn = cf.hl && !Array.isArray(cf.hl) && isFinite(cf.hl.v) ? cf.hl : null, custom = !hn && xs.length && (""")
rep("""      } else if (lo < 0 && hi > 0) {
        // 0 をまたぐメジャーは""",
"""      } else if (hn) {
        // 強調：ある値より上（下）だけに色、ほかはグレー
        const on = Object.assign({ hl: true }, vizColor(pal, 0, 0)), up = hn.dir !== 'lt', pass = x => up ? x > hn.v : x < hn.v;
        colorOf = m => m.m[k] == null ? { c: 'var(--surface-container-highest)', dark: false } : pass(m.m[k]) ? on : GREY;
        legend += `<h3>${esc(plabel(mk.color, sh))}</h3><ul class="am-legend" data-act="coloredit" title="色の編集"><li><i class="pb-sw" style="background:${on.c}"></i>${esc(fmtN(hn.v))} より${up ? '上' : '下'}（${xs.filter(pass).length}）</li><li><i class="pb-sw" style="background:${GREY.c}"></i>そのほか（${xs.length - xs.filter(pass).length}）</li></ul>`;
      } else if (lo < 0 && hi > 0) {
        // 0 をまたぐメジャーは""")
rep("""const colorCfg = sh => {""",
"""// 強調で、選ばなかったものの色
const GREY = { c: 'color-mix(in oklab,var(--outline) 42%,var(--surface))', dark: false };
const colorCfg = sh => {""")
# 強調中の傾向線は全体で1本（色の値ごとに1点しかないと、線が引けなくなるため）
rep("""      const cd = mk.color && isD(mk.color) ? pk(mk.color) : null, gs = new Map();""",
"""      const hlOn = Array.isArray(colorCfg(sh).hl) && colorCfg(sh).hl.length, cd = mk.color && isD(mk.color) && !hlOn ? pk(mk.color) : null, gs = new Map();""")
# 強調した点を上に重ねる
rep("""    const k = cell.length; let line = 0; const maxLines = Math.max(1, Math.floor((uh - 4) / 14));
    for (const m of cell) {""",
"""    const k = cell.length; let line = 0; const maxLines = Math.max(1, Math.floor((uh - 4) / 14));
    const ordered = type === 'circle' && mk.color ? [...cell].sort((a, b) => (colorOf(a).hl ? 1 : 0) - (colorOf(b).hl ? 1 : 0)) : cell;
    for (const m of ordered) {""")
# 色の編集の小窓
rep("""（2色に分かれる色では使えません）。</p>`
   : `<p class="am-dialog__text">${p ? '項目の色は、この組の色を順に割り当てます。' : 'いまは「色」に何も置いていないので、マークはこの組の1色目で塗られます。'}数値（メジャー）を「色」に置くと、グラデーションや段階も選べます。</p>`}
   <div class="am-dialog__actions">${meas ? '<button type="button" class="am-btn am-btn--text" data-act="colorreset">自動に戻す</button>' : ''}""",
"""（2色に分かれる色では使えません）。</p>
   ${sel('cH', '強調（言いたいところだけ色、ほかはグレー）', `<option value="">使わない</option><option value="gt"${hn0 && hn0.dir !== 'lt' ? ' selected' : ''}>ある値より上だけに色を付ける</option><option value="lt"${hn0 && hn0.dir === 'lt' ? ' selected' : ''}>ある値より下だけに色を付ける</option>`)}
   ${num('cHv', '境目の値（強調）', hn0 ? hn0.v : null)}
   <p class="am-dialog__text">強調を使うと、上のグラデーションなどの設定より先に効きます。境目の値ちょうどのものは、グレーになります。</p>`
   : p ? `<p class="am-dialog__text">項目の色は、この組の色を順に割り当てます。</p>
   <p class="am-list-header" style="padding-left:0">強調（言いたいところだけ色、ほかはグレー）</p>
   <p class="am-dialog__text">値を選ぶと、選んだ値だけに色が付き、ほかはグレーになります。何も選ばなければ、すべての値に色が付きます。選んだ値の色は、右の欄で変えられます。</p>
   ${hv.length > 12 ? `<label class="am-field" style="margin-bottom:var(--space-3)"><input class="am-input" id="fQ" type="search" placeholder=" " autocomplete="off"><span class="am-field__label">一覧を検索</span></label>` : ''}
   <div class="am-chips" style="margin-bottom:var(--space-2)"><button type="button" class="am-chip" data-act="chknone">選んだ値を外す</button><span class="pb-fqn" id="fQn"></span></div>
   <ul class="pb-checks" style="max-height:220px">${hv.map((x, i) => { const j = hl0.findIndex(y => y === x), on = j >= 0; return `<li class="pb-hlrow"><label><input type="checkbox" data-v="${i}"${on ? ' checked' : ''}>${esc(fmtD(p, x))}</label><select class="pb-select" data-hc="${i}" aria-label="${esc(fmtD(p, x))}の色"${on ? '' : ' hidden'}>${PAL[sh.palette || 'chic'].families.map((nm, fi) => `<option value="${fi}"${(on ? (hc0[j] != null ? +hc0[j] : j % 6) : 0) === fi ? ' selected' : ''}>${nm}</option>`).join('')}</select></li>`; }).join('')}</ul>`
   : `<p class="am-dialog__text">いまは「色」に何も置いていないので、マークはこの組の1色目で塗られます。数値（メジャー）を「色」に置くと、グラデーションや段階も選べます。</p>`}
   <div class="am-dialog__actions">${meas ? '<button type="button" class="am-btn am-btn--text" data-act="colorreset">自動に戻す</button>' : ''}""")
rep("""  const sh = sheet(), p = sh.marks.color, meas = !!p && isM(p), cf = colorCfg(sh);
  let lo = 0, hi = 0;""",
"""  const sh = sheet(), p = sh.marks.color, meas = !!p && isM(p), cf = colorCfg(sh);
  const hn0 = meas && cf.hl && !Array.isArray(cf.hl) ? cf.hl : null, hl0 = !meas && Array.isArray(cf.hl) ? cf.hl : [], hc0 = cf.hlc || [];
  const hv = p && !meas ? (() => { const t = tbl(sh); return [...new Set(t.rows.map(r => dimVal(p, r, t)))].sort(cmp); })() : [];
  let lo = 0, hi = 0;""")
rep("""      if (!meas) return commit(() => { sheet().palette = pal; });""",
"""      if (!meas) {
        const pick = []; document.querySelectorAll('#dlg .pb-checks [data-v]').forEach(b => { if (b.checked) pick.push(+b.dataset.v); });
        return commit(() => { const s2 = sheet(); s2.palette = pal; if (!p) return; if (pick.length) s2.colorCfg = { f: pk(s2.marks.color), hl: pick.map(i => hv[i]), hlc: pick.map(i => +$(`#dlg [data-hc="${i}"]`).value) }; else if (Array.isArray(colorCfg(s2).hl)) delete s2.colorCfg; });
      }
      const hd = $('#cH').value, hvv = $('#cHv').value.trim();
      if (hd && (hvv === '' || !isFinite(+hvv))) return snack('強調の境目の値に、数を入れます。');""")
rep("""      commit(() => { const s2 = sheet(); s2.palette = pal; if (plain) delete s2.colorCfg; else s2.colorCfg = { f: pk(s2.marks.color), ramp, steps, lo: a, hi: b, mid, scale }; }); });""",
"""      commit(() => { const s2 = sheet(); s2.palette = pal; if (plain && !hd) delete s2.colorCfg; else s2.colorCfg = Object.assign({ f: pk(s2.marks.color), ramp, steps, lo: a, hi: b, mid, scale }, hd ? { hl: { dir: hd, v: +hvv } } : {}); }); });""")
# 強調の一覧：チェックを入れたら色の欄を出す。検索は名前だけを見る
rep("""  if (e.target.closest && e.target.closest('#dlg .pb-checks')) fqCount();""",
"""  if (e.target.closest && e.target.closest('#dlg .pb-checks')) {
    const li = e.target.closest('.pb-hlrow'), sl = li && li.querySelector('select');
    if (sl && e.target.type === 'checkbox') { sl.hidden = !e.target.checked; if (e.target.checked) { const used = [...document.querySelectorAll('#dlg .pb-hlrow input:checked')].length; sl.value = String((used - 1) % 6); } }
    fqCount();
  }""")
rep("""  document.querySelectorAll('#dlg .pb-checks li').forEach(li => { li.hidden = !!q && !li.textContent.toLowerCase().includes(q); });""",
"""  document.querySelectorAll('#dlg .pb-checks li').forEach(li => { li.hidden = !!q && !(li.querySelector('label') || li).textContent.toLowerCase().includes(q); });""")
rep("""  chknone() { document.querySelectorAll('#dlg .pb-checks li:not([hidden]) [data-v]').forEach(b => b.checked = false); fqCount(); },""",
"""  chknone() { document.querySelectorAll('#dlg .pb-checks li:not([hidden]) [data-v]').forEach(b => { b.checked = false; const sl = b.closest('.pb-hlrow') && b.closest('.pb-hlrow').querySelector('select'); if (sl) sl.hidden = true; }); fqCount(); },""")
# 色のピルのメニュー：項目でも「色の編集…」
rep("""    if (src.from === 'mark' && src.slot === 'color' && isM(p)) items.push({ label: '色の編集…', fn: openColor });
    if (p.bin)""",
"""    if (src.from === 'mark' && src.slot === 'color') items.push({ label: isM(p) ? '色の編集…' : '色の編集（強調）…', fn: openColor });
    if (p.bin)""")

# ---------- 3 サマリ ----------
rep("""  dstable(el) { st.dataTable = el.dataset.n; render(); },""",
"""  dstable(el) { st.dataTable = el.dataset.n; render(); },
  dsmode(el) { st.dsMode = el.dataset.m === 'sum' ? 'sum' : 'table'; render(); },""")
rep("""   <table class="pb-table"><thead>""",
"""   <div class="am-chips" role="tablist" style="margin-bottom:var(--space-3)"><button type="button" class="am-chip" role="tab" data-act="dsmode" data-m="table" aria-selected="${st.dsMode !== 'sum'}">${icon('db')}表</button><button type="button" class="am-chip" role="tab" data-act="dsmode" data-m="sum" aria-selected="${st.dsMode === 'sum'}">${icon('chart')}サマリ</button></div>
   ${st.dsMode === 'sum' ? summaryHTML(cur) : `<table class="pb-table"><thead>""")
rep("""   ${cur.rows.length > 300 ? `<p style="margin-top:var(--space-3)">先頭の 300 行を表示しています。</p>` : ''}</div>`;
}""",
"""   ${cur.rows.length > 300 ? `<p style="margin-top:var(--space-3)">先頭の 300 行を表示しています。</p>` : ''}`}</div>`;
}
// サマリ：1列1枚のカードで、全部の列の分布を一覧する（Exploratory のサマリ画面の考え方）。計算は表ごとに一度だけ
function summaryOf(t) {
  if (t._sum && t._sum.n === t.rows.length) return t._sum.cards;
  const cards = t.cols.map(c => {
    const i = t.ix[c.name], o = { c, nul: 0 };
    if (c.type === 'num' && c.role === 'mea') {
      const a = []; for (const r of t.rows) { const x = r[i]; if (x == null || x === '') o.nul++; else if (typeof x === 'number' && isFinite(x)) a.push(x); }
      a.sort((p, q) => p - q); o.n = a.length;
      if (a.length) {
        const qt = f => { const h = (a.length - 1) * f, j = Math.floor(h); return a[j] + (h - j) * ((a[j + 1] != null ? a[j + 1] : a[j]) - a[j]); };
        o.min = a[0]; o.med = qt(.5); o.max = a[a.length - 1];
        // ビンの幅は、ヒストグラムを描いたときの自動の幅と同じ（同じ形に見える）
        const w = binAuto(t, c.name), b0 = binOf(o.min, w), nb = Math.min(200, Math.round((binOf(o.max, w) - b0) / w) + 1), h = new Array(nb).fill(0);
        for (const x of a) h[Math.min(nb - 1, Math.max(0, Math.round((binOf(x, w) - b0) / w)))]++;
        o.hist = h;
      }
    } else {
      const m = new Map(); for (const r of t.rows) { const x = r[i]; if (x == null || x === '') { o.nul++; continue; } m.set(x, (m.get(x) || 0) + 1); }
      o.kinds = m.size; o.top = [...m].sort((p, q) => q[1] - p[1] || cmp(p[0], q[0])).slice(0, 5);
    }
    return o;
  });
  t._sum = { n: t.rows.length, cards }; return cards;
}
function summaryHTML(t) {
  const cards = summaryOf(t);
  return `<p>1つの列が1枚のカードです。数の列は分布（ヒストグラム）と最小・中央値・最大、分ける列は値の種類の数と多い順の上位5つを出します。空欄が1件でもあると、赤で知らせます。</p><div class="pb-sumgrid">` + cards.map(o => {
    const c = o.c, ti = `<span class="pb-ti ${c.role === 'dim' ? 'am-cat-1' : 'am-cat-4'}">${c.geo ? icon('globe') : { num: '#', str: 'Abc', date: icon('cal') }[c.type]}</span>`;
    let body = '';
    if (o.hist) {
      const mx = Math.max(...o.hist), n = o.hist.length, bw = 100 / n;
      body = `<svg viewBox="0 0 100 40" preserveAspectRatio="none" role="img" aria-label="${esc(c.name)}の分布"><line x1="0" y1="39.5" x2="100" y2="39.5" stroke="var(--outline-variant)" stroke-width="1" vector-effect="non-scaling-stroke"/>${o.hist.map((x, i) => x ? `<rect x="${(i * bw + bw * .06).toFixed(2)}" y="${(40 - 38 * x / mx).toFixed(2)}" width="${(bw * .88).toFixed(2)}" height="${(38 * x / mx).toFixed(2)}" fill="var(--viz-chic-1-2)"/>` : '').join('')}</svg>
        <dl><dt>最小</dt><dt>中央値</dt><dt>最大</dt><dd>${esc(fmtN(o.min))}</dd><dd>${esc(fmtN(o.med))}</dd><dd>${esc(fmtN(o.max))}</dd></dl>`;
    } else if (o.top) {
      const mx = o.top.length ? o.top[0][1] : 1;
      body = `<ul class="pb-sumtop">${o.top.map(([x, nn]) => `<li><span title="${esc(x)}">${esc(x)}</span><i style="width:${Math.max(4, 100 * nn / mx).toFixed(0)}%"></i><span>${nn.toLocaleString()}</span></li>`).join('')}</ul><p class="pb-sumn">${o.kinds.toLocaleString()} 種類</p>`;
    } else body = '<p class="pb-sumn">数がありません</p>';
    return `<section class="pb-sumcard" data-col="${esc(c.name)}"><h3>${ti}<b title="${esc(c.name)}">${esc(c.name)}</b></h3>${body}<p class="pb-sumnull${o.nul ? ' is-on' : ''}">${o.nul ? `空欄 ${o.nul.toLocaleString()} 件` : '空欄なし'}</p></section>`;
  }).join('') + '</div>';
}""")

# ---------- 判定 ----------
rep("""  if (c.view) return st.view === c.view;""",
"""  if (c.view) return st.view === c.view;
  if (c.dsSum != null) return (st.view === 'data' && st.dsMode === 'sum') === c.dsSum;
  if (c.hl) { const h = colorCfg(sh).hl; return Array.isArray(h) && h.length === c.hl.length && c.hl.every(x => h.some(y => y === x)); }
  if (c.hlNum) { const h = colorCfg(sh).hl; return !!h && !Array.isArray(h) && (h.dir || 'gt') === (c.hlNum.dir || 'gt') && (c.hlNum.v === undefined || h.v === c.hlNum.v); }
  if (c.axisZero != null) { const v = lastView; if (!v) return false; const ty = resolveType(sh, v); return [...v.colM, ...v.rowM].length > 0 && [...v.colM, ...v.rowM].every(p => axisZero(p, ty, v) === c.axisZero); }""")

# ---------- 使い方と用語 ----------
rep("""   <dt>マイナスの色</dt>""",
"""   <dt>強調</dt><dd>言いたいところだけに色を付け、ほかはグレーにします。「色」を押して開く小窓で、項目なら値を選び（例：兵庫県だけ）、数値なら「ある値より上（下）だけ」を選びます。強調しているときの傾向線は、色ごとではなく全体で1本です。</dd>
   <dt>軸に 0 を含める</dt><dd>メジャーのピルのメニューで切り替えます。散布図は、値の幅に合わせて描くのが既定です（0 を含めない）。点がつぶれずに関係が読めます。棒グラフ・ヒストグラムは長さで量を表すので、いつも 0 から描きます。</dd>
   <dt>サマリ</dt><dd>「データ ソース」の「サマリ」で、全部の列の分布を一覧できます。探索の最初に、列を一つずつ見るときに使います。</dd>
   <dt>マイナスの色</dt>""")
rep("""   <dt>ないもの</dt>""",
"""   <dt>散布図の軸</dt><dd>Tableau の既定は「軸に 0 を含める」です。Panda BI は、散布図だけ「含めない」を既定にしています（散布図行列で、毎回直さずに済むように）。Tableau では、軸を右クリックして「軸の編集」で「ゼロを含める」を外します。</dd>
   <dt>強調</dt><dd>Tableau では、色の凡例の値を選んで「強調表示」するか、計算フィールドで「兵庫県か、それ以外か」を作って色に置きます。Panda BI は計算フィールドなしで、色の小窓から選べます。</dd>
   <dt>ないもの</dt>""")
rep("""フィルター（値を選ぶ、上位・下位、範囲のスライダー）や色を調整できる。""",
"""フィルター（値を選ぶ、上位・下位、範囲のスライダー）や色を調整できる。データの各列の分布を一覧するサマリ、言いたいところだけ色を付ける強調、散布図の軸を値の幅に合わせる設定もある。""")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
