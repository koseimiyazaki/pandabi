import sys
# 2026-12-11：サマリの言葉と並びを直す（宮崎さんの指摘）
# - 言い方を「ディメンション（分ける列）」「メジャー（数値の列）」に統一する（「分ける列」「数の列」だけの書き方をやめる）
# - 「サマリを大きく」のカード一覧を、上にディメンション、下にメジャーの2段に分け、見出しと列の数を出す
# - 「使い方と用語」のサマリの説明を、いまの画面（見出しの下の小さなサマリ・「サマリを大きく」）に合わせる
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)

rep(""".pb-sumgrid{display:grid;""", """.pb-sumh{display:flex;align-items:baseline;gap:var(--space-2);margin:var(--space-4) 0 var(--space-2);font:500 16px/24px var(--font-sans);color:var(--on-surface)}
.pb-sumh small{font:400 13px/20px var(--font-sans);color:var(--on-surface-variant)}
.pb-sumgrid{display:grid;""")
rep("""// 表の見出しのすぐ下の、列ごとの小さなサマリ（数の列は小さなヒストグラム、分ける列は種類の数、空欄があれば赤で件数）""",
"""// 表の見出しのすぐ下の、列ごとの小さなサマリ（メジャー（数値の列）は小さなヒストグラム、ディメンション（分ける列）は種類の数、空欄があれば赤で件数）""")
rep("""  return `<p>1つの列が1枚のカードです。数の列は分布（ヒストグラム）と最小・中央値・最大、分ける列は値の種類の数と多い順の上位5つを出します。空欄が1件でもあると、赤で知らせます。「表に戻す」で表に戻ります。</p><div class="pb-sumgrid">` + cards.map(o => {""",
"""  const card = o => {""")
rep("""    return `<section class="pb-sumcard" data-col="${esc(c.name)}"><h3>${ti}<b title="${esc(c.name)}">${esc(c.name)}</b></h3>${body}<p class="pb-sumnull${o.nul ? ' is-on' : ''}">${o.nul ? `空欄 ${o.nul.toLocaleString()} 件` : '空欄なし'}</p></section>`;
  }).join('') + '</div>';""",
"""    return `<section class="pb-sumcard" data-col="${esc(c.name)}"><h3>${ti}<b title="${esc(c.name)}">${esc(c.name)}</b></h3>${body}<p class="pb-sumnull${o.nul ? ' is-on' : ''}">${o.nul ? `空欄 ${o.nul.toLocaleString()} 件` : '空欄なし'}</p></section>`;
  };
  // 上にディメンション（分ける列）、下にメジャー（数値の列）
  const dims = cards.filter(o => o.c.role === 'dim'), meas = cards.filter(o => o.c.role !== 'dim');
  const part = (title, list) => list.length ? `<h2 class="pb-sumh" data-role="${title.startsWith('ディ') ? 'dim' : 'mea'}">${title}<small>${list.length} 列</small></h2><div class="pb-sumgrid">${list.map(card).join('')}</div>` : '';
  const nw = x => `<span class="pb-nw">${x}</span>`;
  return `<p>1つの列が1枚のカードです。上は${nw('ディメンション（分ける列）')}で、値の種類の数と、${nw('多い順の上位5つ')}を出します。下は${nw('メジャー（数値の列）')}で、${nw('分布（ヒストグラム）')}と、${nw('最小・中央値・最大')}を出します。空欄が1件でもあると、赤で知らせます。${nw('「表に戻す」')}で表に戻ります。</p>`
    + part('ディメンション（分ける列）', dims) + part('メジャー（数値の列）', meas);""")
rep("""<dt>サマリ</dt><dd>「データ ソース」の「サマリ」で、全部の列の分布を一覧できます。探索の最初に、列を一つずつ見るときに使います。</dd>""",
"""<dt>サマリ</dt><dd>「データ ソース」の表の見出しの下に、列ごとの分布が小さく出ます。「サマリを大きく」を押すと、上にディメンション（分ける列）、下にメジャー（数値の列）を分けて、1列1枚のカードで一覧できます。探索の最初に、列を一つずつ見るときに使います。</dd>""")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
