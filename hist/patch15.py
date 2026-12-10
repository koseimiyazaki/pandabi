import sys
# 2026-12-11：サマリのタブを、テーブルを選ぶ欄のすぐ下に置く。サマリのときは、出典の長い説明をカードの下に回す（狭い画面で、カードが見えるところに来るように）
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)
i0 = s.index("   ${cur.meta.unit ? `<p>1行の意味：")
i1 = s.index("   ${st.dsMode === 'sum' ? summaryHTML(cur) : `<table")
block = s[i0:i1]
lines = block.split('\n')
assert len(lines) == 5 and lines[3].lstrip().startswith('<div class="am-chips" role="tablist"'), lines
unit, srcp, size, tabs = lines[0], lines[1], lines[2], lines[3]
new = tabs + '\n' + unit + '\n' + "   ${st.dsMode === 'sum' ? '' : `" + srcp.strip() + "`}" + '\n' + size + '\n'
s = s[:i0] + new + s[i1:]
rep("""   ${st.dsMode === 'sum' ? summaryHTML(cur) : `<table""", """   ${st.dsMode === 'sum' ? summaryHTML(cur) + `<p style="margin-top:var(--space-4)">""" + srcp.strip()[3:] + """` : `<table""")
open(dst, 'w', encoding='utf-8').write(s)
rep(".pb-sumcard h3 .pb-ti{flex:none;width:auto}", ".pb-sumcard h3 .pb-ti{flex:none;width:auto}.pb-sumcard h3 .pb-ti svg{width:16px;height:16px}")
rep(".pb-sumgrid{display:grid;", ".pb-sumgrid{display:grid;align-items:start;")
# サマリの最小・中央値・最大は、1,000 以上でも小数1桁まで出す（6,392.5 が 6,393 に丸まらないように）
rep("<dd>${esc(fmtN(o.min))}</dd><dd>${esc(fmtN(o.med))}</dd><dd>${esc(fmtN(o.max))}</dd>", "<dd>${esc(fS(o.min))}</dd><dd>${esc(fS(o.med))}</dd><dd>${esc(fS(o.max))}</dd>")
rep("function summaryHTML(t) {\n  const cards = summaryOf(t);", "function summaryHTML(t) {\n  const cards = summaryOf(t), fS = v => v.toLocaleString('ja-JP', { maximumFractionDigits: Math.abs(v) >= 10 ? 1 : 3 });")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
