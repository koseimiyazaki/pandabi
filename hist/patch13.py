import sys
# チュートリアルの判定 {filterRange:{f, lo?, hi?}}（2026-12-10、モジュール7の 7-4 用）
# 範囲のフィルターで、最小・最大がちょうどこの値か。lo・hi は省略可（省略した側は見ない）
# あわせて、チュートリアルの吹き出しを語句の単位で折り返す（「彦根｜市」のような改行を防ぐ。Chrome 119 以降で効く）
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)
rep("""  if (c.filterTop) {""",
"""  if (c.filterRange) { const q = c.filterRange; return sh.filters.some(x => x.kind === 'range' && x.f === q.f && (q.lo === undefined || x.lo === q.lo) && (q.hi === undefined || x.hi === q.hi)); }
  if (c.filterTop) {""")
rep(".pb-tut__card{flex:0 1 auto;", ".pb-tut__card{word-break:auto-phrase;flex:0 1 auto;")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
