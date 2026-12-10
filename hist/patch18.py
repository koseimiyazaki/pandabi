import sys
# 2026-12-11：「ビンのサイズ…」の小窓で、値の範囲（と「ビンが多すぎる」の判定）を、フィルターを通った行で決める。
# これまでは全部の行で決めていたため、外れ値をフィルターで外してから細かく区切ろうとすると
# （人口増減率：全行は −34.2〜3,114.6、最大50に絞ったあとで幅5）、「ビンが多すぎます」で断られていた。
# 自動の幅（binAuto）は、これまでどおり全部の行で決める（Tableau もビンの幅はフィルターで変わらない）。
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)
rep("""  const a = t.rows.map(r => val(t, r, p.f)).filter(v => typeof v === 'number' && isFinite(v)), lo = a.length ? Math.min(...a) : 0, hi = a.length ? Math.max(...a) : 0;
  openDialog(`<h2 class="am-dialog__title" id="dlgT">ビンのサイズ [${esc(p.f)}]</h2>""",
"""  const a = t.rows.filter(r => sh.filters.every(f => pass(f, r, t))).map(r => val(t, r, p.f)).filter(v => typeof v === 'number' && isFinite(v)), lo = a.length ? Math.min(...a) : 0, hi = a.length ? Math.max(...a) : 0;
  openDialog(`<h2 class="am-dialog__title" id="dlgT">ビンのサイズ [${esc(p.f)}]</h2>""")
rep("""   <p class="am-dialog__text">値の範囲は ${esc(fmtN(lo))} 〜 ${esc(fmtN(hi))}。空にすると自動（いまは ${esc(fmtN(auto))}）になります。</p>""",
"""   <p class="am-dialog__text">値の範囲は ${esc(fmtN(lo))} 〜 ${esc(fmtN(hi))}${sh.filters.length ? '（フィルターを通った行）' : ''}。空にすると自動（いまは ${esc(fmtN(auto))}。自動の幅は、絞る前の全部の行で決まります）になります。</p>""")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
