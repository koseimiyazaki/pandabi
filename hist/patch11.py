import sys
# フィルターの「上位・下位N」（2026-12-10、002）
# - ディメンションのフィルター小窓に「値を選ぶ」「上位・下位」の2つのタブ。上位・下位は {kind:'top', dir:'top'|'bottom', n, by:項目名|COUNT, agg}
# - 順位は、ほかのフィルターをかける前の全行で決める（Tableau の処理順と同じ）。同じ値で並んだら、すべて残す
# - プロンプト欄、フィルターカード（N をその場で変えられる）、チュートリアルの判定 {filterTop:{f, n?, dir?, by?}}
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)

# 1) 判定
rep("""  if (f.kind === 'set') return !f.ex.some(x => x === (v == null ? null : v));
  if (f.lo == null && f.hi == null) return true;""",
"""  if (f.kind === 'set') return !f.ex.some(x => x === (v == null ? null : v));
  if (f.kind === 'top') return topKeep(f, t).has(v == null ? null : v);
  if (f.lo == null && f.hi == null) return true;""")
rep("""/* ---------- view computation (a small VizQL) ---------- */""",
"""// 上位・下位N：値ごとに基準の数を集計して順位をつけ、N 番目と同じ値までを残す（同順位はすべて残す）。ほかのフィルターより先に、全行で決める
const topCache = new WeakMap();
function topRank(f, t) {
  const i = t.ix[f.f], by = new Map();
  if (i == null || (f.by !== COUNT && t.ix[f.by] == null)) return [];
  for (const r of t.rows) { const v = r[i] == null ? null : r[i]; let a = by.get(v); if (!a) by.set(v, a = []); a.push(r); }
  const sc = [...by].filter(x => x[0] != null).map(([v, rs]) => [v, aggregate(f.by === COUNT ? 'sum' : f.agg, rs, t, f.by)]).filter(x => x[1] != null);
  return sc.sort((a, b) => (f.dir === 'bottom' ? a[1] - b[1] : b[1] - a[1]) || cmp(a[0], b[0]));
}
function topKeep(f, t) {
  const key = [f.f, f.dir, f.n, f.by, f.agg].join('|'), c = topCache.get(f);
  if (c && c.t === t && c.key === key) return c.keep;
  const sc = topRank(f, t), n = Math.max(0, Math.floor(+f.n) || 0), cut = n > 0 && sc.length ? sc[Math.min(n, sc.length) - 1][1] : null;
  const keep = new Set(cut == null ? [] : sc.filter(x => f.dir === 'bottom' ? x[1] <= cut : x[1] >= cut).map(x => x[0]));
  topCache.set(f, { t, key, keep }); return keep;
}
const topBy = f => f.by === COUNT ? '件数' : f.by + 'の' + AGG[f.agg];
const topText = f => topBy(f) + 'で' + (f.dir === 'bottom' ? '下位' : '上位') + f.n + '件';

/* ---------- view computation (a small VizQL) ---------- */""")

# 2) プロンプト欄
rep("""    else if (f.lo != null || f.hi != null) fs.push(f.f + 'が'""",
"""    else if (f.kind === 'top') fs.push(f.f + 'を、' + topText(f) + 'に絞り');
    else if (f.lo != null || f.hi != null) fs.push(f.f + 'が'""")

# 3) フィルターカード
rep("""    if (fl.kind !== 'set') return `<section class="pb-fcard"><h3>${esc(fl.f)}</h3><p class="pb-rampl">""",
"""    if (fl.kind === 'top') { const k = topKeep(fl, t).size;
      return `<section class="pb-fcard"><h3>${esc(fl.f)}</h3><p class="pb-ftopby pb-ph">${esc(topBy(fl))}で</p><label class="pb-ftop"><span>${fl.dir === 'bottom' ? '下位' : '上位'}</span><input class="am-input" type="number" min="1" step="1" data-fct="${i}" value="${esc(fl.n)}" aria-label="${esc(fl.f)}の件数"><span>件</span></label>${k > fl.n ? `<p class="pb-ftopby pb-ph">同じ値で並んだので、${k} 件を表示</p>` : ''}<button class="am-btn am-btn--text" data-act="fcedit" data-i="${i}">条件を変える</button></section>`; }
    if (fl.kind !== 'set') return `<section class="pb-fcard"><h3>${esc(fl.f)}</h3><p class="pb-rampl">""")
rep(""".pb-fcard h3{margin-top:0}""",
""".pb-fcard h3{margin-top:0}
.pb-ftopby{margin:0 0 var(--space-1);font:400 13px/18px var(--font-sans);color:var(--on-surface-variant)}
.pb-ftop{display:flex;align-items:center;gap:var(--space-2);margin-bottom:var(--space-1);font:400 13px/18px var(--font-sans);color:var(--on-surface-variant)}
.pb-ftop input{width:4.5em;height:32px;padding:0 var(--space-2);text-align:right}
.pb-ph{word-break:auto-phrase}
.pb-nw{white-space:nowrap}
#fTn{width:100%;box-sizing:border-box;margin:0 0 var(--space-3)}""")

# 4) 小窓：値を選ぶ／上位・下位
rep("""    const vals = [...new Set(t.rows.map(r => { const v = r[t.ix[f]]; return v == null ? null : v; }))].sort(cmp);
    const ex = cur && cur.kind === 'set' ? cur.ex : [];
    openDialog(`<h2 class="am-dialog__title" id="dlgT">フィルター [${esc(f)}]</h2>
     ${vals.length > 12""",
"""    const vals = [...new Set(t.rows.map(r => { const v = r[t.ix[f]]; return v == null ? null : v; }))].sort(cmp);
    const ex = cur && cur.kind === 'set' ? cur.ex : [], top = cur && cur.kind === 'top' ? cur : null;
    const meas = t.cols.filter(x => x.role === 'mea' && x.type === 'num').map(x => x.name), tp = top || { dir: 'top', n: 10, by: meas[0] || COUNT, agg: 'sum' };
    const sel = (id, label, opts) => `<label><span class="am-list-header" style="padding-left:0;display:block">${label}</span><select class="pb-select" id="${id}" style="width:100%;margin:0 0 var(--space-3)">${opts}</select></label>`;
    const opt = (v, label, on) => `<option value="${esc(v)}"${on ? ' selected' : ''}>${esc(label)}</option>`;
    openDialog(`<h2 class="am-dialog__title" id="dlgT">フィルター [${esc(f)}]</h2>
     <div class="am-chips" role="tablist" style="margin-bottom:var(--space-3)"><button type="button" class="am-chip" role="tab" data-act="ftab" data-t="set" aria-selected="${!top}">値を選ぶ</button><button type="button" class="am-chip" role="tab" data-act="ftab" data-t="top" aria-selected="${!!top}">上位・下位</button></div>
     <div id="fPtop"${top ? '' : ' hidden'}>
      <div class="pb-two">${sel('fTd', '残すのは', opt('top', '上位', tp.dir !== 'bottom') + opt('bottom', '下位', tp.dir === 'bottom'))}<label><span class="am-list-header" style="padding-left:0;display:block">件数</span><input class="pb-select" id="fTn" type="number" min="1" step="1" value="${esc(tp.n)}"></label></div>
      ${sel('fTb', '何の大きさで', meas.map(m => opt(m, m, m === tp.by)).join('') + opt(COUNT, '件数（行の数）', tp.by === COUNT))}
      <div id="fTaW"${tp.by === COUNT ? ' hidden' : ''}>${sel('fTa', '集計', ['sum', 'avg', 'med', 'min', 'max'].map(a => opt(a, AGG[a], a === tp.agg)).join(''))}</div>
      <p class="am-dialog__text pb-ph" id="fTp"></p>
      <p class="am-dialog__text pb-ph">順位は、ほかのフィルターをかける前の、すべての行で決めます（Tableau と同じ）。同じ値で並んだときは、どれも残します。</p>
     </div>
     <div id="fPset"${top ? ' hidden' : ''}>
     ${vals.length > 12""")
rep("""     <ul class="pb-checks">${vals.map((v, i) => `<li><label><input type="checkbox" data-v="${i}"${ex.some(x => x === v) ? '' : ' checked'}>${esc(v == null ? 'Null' : v)}</label></li>`).join('')}</ul>${actions}`,
      () => { const exn = [];""",
"""     <ul class="pb-checks">${vals.map((v, i) => `<li><label><input type="checkbox" data-v="${i}"${ex.some(x => x === v) ? '' : ' checked'}>${esc(v == null ? 'Null' : v)}</label></li>`).join('')}</ul></div>${actions}`,
      () => { if (!$('#fPtop').hidden) { const tf = fTopRead(f); if (!(tf.n >= 1)) return snack('件数は、1 以上の整数にします。'); return put(tf); }
        const exn = [];""")
rep("""    fqCount();
  }
}""", """    fqCount(); fTopPreview();
  }
}
function fTopRead(f) { const n = +$('#fTn').value, by = $('#fTb').value; return { f, kind: 'top', dir: $('#fTd').value, n: Number.isInteger(n) ? n : NaN, by, agg: by === COUNT ? 'sum' : $('#fTa').value }; }
function fTopPreview() {
  const el = $('#fTp'); if (!el) return;
  const m = /\\[(.*)\\]$/.exec($('#dlgT').textContent), f = m ? m[1] : '', tf = fTopRead(f), t = tbl(sheet());
  $('#fTaW').hidden = tf.by === COUNT;
  if (!(tf.n >= 1)) { el.textContent = '件数は、1 以上の整数にします。'; return; }
  const keep = [...topKeep(tf, t)], sc = topRank(tf, t).filter(x => keep.includes(x[0]));
  el.innerHTML = esc(`残るのは ${keep.length} 件` + (keep.length > tf.n ? '（同じ値で並んだ分を含む）' : '') + '：') + sc.slice(0, 8).map(x => `<span class="pb-nw">${esc(x[0] + '（' + fmtN(x[1]) + '）')}</span>`).join('、') + (sc.length > 8 ? '　ほか' : '');
}""")
rep("""  chkall() {""", """  ftab(el) { document.querySelectorAll('#dlg [data-act=ftab]').forEach(b => b.setAttribute('aria-selected', b === el)); $('#fPtop').hidden = el.dataset.t !== 'top'; $('#fPset').hidden = el.dataset.t === 'top'; fTopPreview(); },
  chkall() {""")
rep("""document.addEventListener('input', e => {
  if (e.target.id !== 'fQ') return;""", """document.addEventListener('input', e => {
  if (e.target.closest && e.target.closest('#fPtop')) return fTopPreview();
  if (e.target.id !== 'fQ') return;""")
rep("""  } else if (e.target.id === 'selMark')""", """  } else if (e.target.dataset && e.target.dataset.fct != null) {
    const i = +e.target.dataset.fct, n = +e.target.value;
    if (!Number.isInteger(n) || n < 1) { snack('件数は、1 以上の整数にします。'); renderViz(); return; }
    commit(() => { sheet().filters[i].n = n; });
  } else if (e.target.id === 'selMark')""")

# 5) チュートリアルの判定
rep("""  if (c.filter) return sh.filters.some(x => x.f === c.filter && (x.kind === 'set' ? x.ex.length > 0 : x.lo != null || x.hi != null));""",
"""  if (c.filter) return sh.filters.some(x => x.f === c.filter && (x.kind === 'set' ? x.ex.length > 0 : x.kind === 'top' ? x.n >= 1 : x.lo != null || x.hi != null));
  if (c.filterTop) { const q = c.filterTop; return sh.filters.some(x => x.kind === 'top' && x.f === q.f && (q.n == null || x.n === q.n) && (q.dir == null || x.dir === q.dir) && (q.by == null || x.by === q.by) && (q.agg == null || x.agg === q.agg)); }""")
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
