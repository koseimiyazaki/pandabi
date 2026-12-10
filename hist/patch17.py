import sys
# 2026-12-11：データ ソースの画面を作り直す（宮崎さんの指摘：出典が長大でデータが見えない、表とサマリを分けない）
# - 出典と表の説明は「出典と説明」の1行に折りたたむ（押すと全文）。画面の説明文は1行に縮め、Excel・CSV の説明は「データを追加」のツールヒントへ
# - 「表／サマリ」のタブをやめ、表の見出しのすぐ下に、列ごとの小さなサマリを1段（数の列は小さなヒストグラム、分ける列は種類の数、空欄があれば赤で件数）
# - 「サマリを大きく」で、これまでのカード一覧に切り替える（「表に戻す」で戻る）。ボタンは data-act="dsmode" data-m="sum" のまま（判定 {dsSum:true} も同じ）
# - 見出し2段（列名とサマリ）は、まとめて上に固定する
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)

rep(""".pb-table th{position:sticky;top:0;background:var(--surface-container);font-weight:500;vertical-align:bottom}""",
""".pb-table thead{position:sticky;top:0;z-index:1}
.pb-table th{background:var(--surface-container);font-weight:500;vertical-align:bottom}
.pb-table tr.pb-sumrow th{font-weight:400;vertical-align:top;padding-top:0;padding-bottom:var(--space-1)}
.pb-minih{display:block;width:100%;min-width:72px;height:24px}
.pb-mini{display:block;font:400 12px/16px var(--font-sans);color:var(--on-surface-variant)}
.pb-mini.is-on{color:var(--error);font-weight:500}
.pb-dsbar{display:flex;flex-wrap:wrap;align-items:center;gap:var(--space-1) var(--space-3);margin:0 0 var(--space-2);font:400 14px/20px var(--font-sans);color:var(--on-surface-variant)}
.pb-dsbar .am-btn{height:32px}
.pb-dssrc{margin:0 0 var(--space-3);max-width:var(--measure);font:400 13px/19px var(--font-sans);color:var(--on-surface-variant)}
.pb-dssrc summary{display:flex;gap:var(--space-2);cursor:pointer;min-width:0}
.pb-dssrc summary b{flex:none;font-weight:500}
.pb-dsview p{word-break:auto-phrase}
.pb-dssrc summary span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pb-dssrc[open] summary span{white-space:normal}
.pb-dssrc div{margin-top:var(--space-1)}
.pb-dssrc a{color:var(--primary);text-decoration:underline}""")

rep("""   <p>テーブルを選ぶと中身を確認できます。Excel（.xlsx）や CSV を追加すると、シートごとにテーブルになります。1行目は列名にします。「出典」という名前のシートは、テーブルにせず出典として表示します。</p>
   <div class="am-chips" style="margin-bottom:var(--space-4)">${st.tables.map(t => `<button class="am-chip" data-act="dstable" data-n="${esc(t.name)}" aria-pressed="${t === cur}">${icon('check')}${esc(t.name)}</button>`).join('')}<button class="am-btn am-btn--tonal" data-act="adddata" style="height:32px">${icon('plus')}データを追加</button></div>
   <div class="am-chips" role="tablist" style="margin-bottom:var(--space-3)"><button type="button" class="am-chip" role="tab" data-act="dsmode" data-m="table" aria-selected="${st.dsMode !== 'sum'}">${icon('db')}表</button><button type="button" class="am-chip" role="tab" data-act="dsmode" data-m="sum" aria-selected="${st.dsMode === 'sum'}">${icon('chart')}サマリ</button></div>
   ${cur.meta.unit ? `<p>1行の意味：${esc(cur.meta.unit)}</p>` : ''}
   ${st.dsMode === 'sum' ? '' : `<p>出典：${cur.meta.url && /^https?:\\/\\//.test(cur.meta.url) ? `<a href="${esc(cur.meta.url)}" target="_blank" rel="noopener" style="color:var(--primary);text-decoration:underline">${esc(cur.meta.src || cur.source)}</a>` : esc(cur.meta.src || cur.source)}${cur.meta.src && cur.added ? `（${esc(cur.source)}）` : ''}${cur.meta.note ? `<br>${esc(cur.meta.note)}` : ''}</p>`}
   <p>${cur.rows.length} 行 × ${cur.cols.length} 列${cur.added ? `　<button class="am-btn am-btn--error-text" data-act="deltable" data-n="${esc(cur.name)}" style="height:32px">${icon('trash')}このテーブルを削除</button>` : ''}</p>
   ${st.dsMode === 'sum' ? summaryHTML(cur) + `<p style="margin-top:var(--space-4)">出典：${cur.meta.url && /^https?:\\/\\//.test(cur.meta.url) ? `<a href="${esc(cur.meta.url)}" target="_blank" rel="noopener" style="color:var(--primary);text-decoration:underline">${esc(cur.meta.src || cur.source)}</a>` : esc(cur.meta.src || cur.source)}${cur.meta.src && cur.added ? `（${esc(cur.source)}）` : ''}${cur.meta.note ? `<br>${esc(cur.meta.note)}` : ''}</p>` : `<table class="pb-table"><thead><tr>${cur.cols.map(c => `<th><span class="pb-ti ${c.role === 'dim' ? 'am-cat-1' : 'am-cat-4'}" style="width:auto;justify-items:start">${c.geo ? icon('globe') : { num: '#', str: 'Abc', date: icon('cal') }[c.type]}</span><br>${esc(c.name)}</th>`).join('')}</tr></thead>""",
"""   <p>テーブルを選ぶと、中身を確認できます。見出しの下には、列ごとの分布が小さく出ます。</p>
   <div class="am-chips" style="margin-bottom:var(--space-3)">${st.tables.map(t => `<button class="am-chip" data-act="dstable" data-n="${esc(t.name)}" aria-pressed="${t === cur}">${icon('check')}${esc(t.name)}</button>`).join('')}<button class="am-btn am-btn--tonal" data-act="adddata" style="height:32px" title="Excel（.xlsx）や CSV を追加すると、シートごとにテーブルになります。1行目は列名にします。「出典」という名前のシートは、テーブルにせず出典として表示します。">${icon('plus')}データを追加</button></div>
   <div class="pb-dsbar">${st.dsMode === 'sum' ? `<button type="button" class="am-btn am-btn--outlined" data-act="dsmode" data-m="table">${icon('db')}表に戻す</button>` : `<button type="button" class="am-btn am-btn--outlined" data-act="dsmode" data-m="sum">${icon('chart')}サマリを大きく</button>`}
    ${cur.meta.unit ? `<span>1行の意味：${esc(cur.meta.unit)}</span>` : ''}<span>${cur.rows.length.toLocaleString()} 行 × ${cur.cols.length} 列</span>${cur.added ? `<button class="am-btn am-btn--error-text" data-act="deltable" data-n="${esc(cur.name)}">${icon('trash')}このテーブルを削除</button>` : ''}</div>
   <details class="pb-dssrc"><summary><b>出典と説明</b><span>${esc(cur.meta.src || cur.source)}</span></summary><div>${cur.meta.url && /^https?:\\/\\//.test(cur.meta.url) ? `<a href="${esc(cur.meta.url)}" target="_blank" rel="noopener">${esc(cur.meta.src || cur.source)}</a>` : esc(cur.meta.src || cur.source)}${cur.meta.src && cur.added ? `（${esc(cur.source)}）` : ''}${cur.meta.note ? `<br>${esc(cur.meta.note)}` : ''}</div></details>
   ${st.dsMode === 'sum' ? summaryHTML(cur) : `<table class="pb-table"><thead><tr>${cur.cols.map(c => `<th><span class="pb-ti ${c.role === 'dim' ? 'am-cat-1' : 'am-cat-4'}" style="width:auto;justify-items:start">${c.geo ? icon('globe') : { num: '#', str: 'Abc', date: icon('cal') }[c.type]}</span><br>${esc(c.name)}</th>`).join('')}</tr>${miniSumRow(cur)}</thead>""")

rep("""function summaryHTML(t) {""",
"""// 表の見出しのすぐ下の、列ごとの小さなサマリ（数の列は小さなヒストグラム、分ける列は種類の数、空欄があれば赤で件数）
function miniSumRow(t) {
  const fS = v => v.toLocaleString('ja-JP', { maximumFractionDigits: Math.abs(v) >= 10 ? 1 : 3 });
  return '<tr class="pb-sumrow">' + summaryOf(t).map(o => {
    let b = '';
    if (o.hist) {
      const mx = Math.max(...o.hist), n = o.hist.length, bw = 100 / n;
      b = `<svg class="pb-minih" viewBox="0 0 100 24" preserveAspectRatio="none" role="img" aria-label="${esc(o.c.name)}の分布"><title>${esc(`最小 ${fS(o.min)}　中央値 ${fS(o.med)}　最大 ${fS(o.max)}`)}</title><line x1="0" y1="23.5" x2="100" y2="23.5" stroke="var(--outline-variant)" stroke-width="1" vector-effect="non-scaling-stroke"/>${o.hist.map((x, i) => x ? `<rect x="${(i * bw + bw * .06).toFixed(2)}" y="${(24 - 22 * x / mx).toFixed(2)}" width="${(bw * .88).toFixed(2)}" height="${(22 * x / mx).toFixed(2)}" fill="var(--viz-chic-1-2)"/>` : '').join('')}</svg>`;
    } else if (o.top) b = `<span class="pb-mini">${o.kinds.toLocaleString()} 種類</span>`;
    return `<th>${b}${o.nul ? `<span class="pb-mini is-on">空欄 ${o.nul.toLocaleString()} 件</span>` : ''}</th>`;
  }).join('') + '</tr>';
}
function summaryHTML(t) {""")
rep("""  return `<p>1つの列が1枚のカードです。数の列は分布（ヒストグラム）と最小・中央値・最大、分ける列は値の種類の数と多い順の上位5つを出します。空欄が1件でもあると、赤で知らせます。</p><div class="pb-sumgrid">`""",
"""  return `<p>1つの列が1枚のカードです。数の列は分布（ヒストグラム）と最小・中央値・最大、分ける列は値の種類の数と多い順の上位5つを出します。空欄が1件でもあると、赤で知らせます。「表に戻す」で表に戻ります。</p><div class="pb-sumgrid">`""")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
