import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a))
    s = s.replace(a, b)
# 市区町村の地図の件数表示：「市区」→「市区町村」
rep("status: `${byId.size} 市区` +", "status: `${byId.size} 市区町村` +")
rep("市区の塗り分けマップ、${byId.size}市区\">", "市区町村の塗り分けマップ、${byId.size}市区町村\">")
# チュートリアルの判定：フィルターで残した値がちょうどこれだけか／色の割り当て（順位で）
rep("  if (c.filter) return sh.filters.some(",
    "  if (c.filterOnly) { const t = tbl(sh), fl = sh.filters.find(x => x.f === c.filterOnly.f && x.kind === 'set'); if (!t || !fl || t.ix[c.filterOnly.f] == null) return false; const i = t.ix[c.filterOnly.f], ex = new Set(fl.ex.map(String)), left = [...new Set(t.rows.map(r => String(r[i])))].filter(v => !ex.has(v)); return left.length === c.filterOnly.only.length && c.filterOnly.only.every(v => left.includes(String(v))); }\n  if (c.colorScale) return (colorCfg(sh).scale || 'value') === c.colorScale;\n  if (c.filter) return sh.filters.some(")
open(dst, 'w', encoding='utf-8').write(s)
