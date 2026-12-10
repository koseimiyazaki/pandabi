import sys
# 2026-12-11：傾向線。色にディメンションを置いても、どの色も点が1つずつ（都道府県を色に置いた散布図など）なら、
# 色ごとには引けないので、全体で1本にする。これまでは線が消えていた（Tableau の「色ごとの傾向線」も同じく消える）。
# モジュール7の 7-5 で、強調の前に都道府県を色に置いたとき、傾向線がいったん消えて学生が迷うのを防ぐ。
# あわせて、散布図行列の見た目を2つ直す（下のコメント）。
# 色ごとに2点以上ある場合（地方を色に置いたときなど）は、これまでどおり色ごとに1本。強調中は全体で1本（patch14 のまま）。
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)
rep("""      // Tableau と同じく、色にディメンションがあれば色ごとに1本、なければ全体で1本
      const hlOn = Array.isArray(colorCfg(sh).hl) && colorCfg(sh).hl.length, cd = mk.color && isD(mk.color) && !hlOn ? pk(mk.color) : null, gs = new Map();
      for (const m of cell) { const vx = m.m[kx], vy = m.m[ky]; if (vx == null || vy == null) continue; const key = cd ? JSON.stringify(m.d[cd]) : ''; if (!gs.has(key)) gs.set(key, { m, pts: [] }); gs.get(key).pts.push([vx, vy]); }""",
"""      // Tableau と同じく、色にディメンションがあれば色ごとに1本、なければ全体で1本。
      // ただし、強調しているとき、または、どの色も点が1つずつで色ごとに引けないときは、全体で1本
      const hlOn = Array.isArray(colorCfg(sh).hl) && colorCfg(sh).hl.length;
      let cd = mk.color && isD(mk.color) && !hlOn ? pk(mk.color) : null, gs = new Map();
      const group = () => { gs = new Map(); for (const m of cell) { const vx = m.m[kx], vy = m.m[ky]; if (vx == null || vy == null) continue; const key = cd ? JSON.stringify(m.d[cd]) : ''; if (!gs.has(key)) gs.set(key, { m, pts: [] }); gs.get(key).pts.push([vx, vy]); } };
      group();
      if (cd && gs.size > 1 && [...gs.values()].every(g => g.pts.length < 2)) { cd = null; group(); }""")
# 軸に 0 を含めないとき、値がすべて同じ（散布図行列で、詳細を置く前の点1つの状態など）なら、幅が0になって目盛りが重なるので、0 を含める
rep("""    const k = pk(p); let lo = 0, hi = 0, z = stacked || axisZero(p, type, v);""",
"""    const k = pk(p); let lo = 0, hi = 0, z = stacked || axisZero(p, type, v); const cut = !z;""")
rep("""    sc[k] = nice(lo, hi, 5);
  }""",
"""    if (cut && lo === hi) { lo = Math.min(0, lo); hi = Math.max(0, hi); }
    sc[k] = nice(lo, hi, 5);
  }""")
# 散布図行列：となりのセルと接する端の、横軸の目盛りの数字を出さない（「1,300」と「45」がくっつくため）
rep("""if (ti % ev === 0) o.push(T(x, top + plotH + (colPos === 'bottom' ? colHdrH : 0) + 14 * VS, s.fmt(tk), { anchor: 'middle', px: 11, fill: sub })); """,
"""const hw = String(s.fmt(tk)).length * 3.4; if (ti % ev === 0 && !(mtx && ((mi > 0 && x - hw < x0 + 2) || (mi < colM.length - 1 && x + hw > x0 + uw - 2)))) o.push(T(x, top + plotH + (colPos === 'bottom' ? colHdrH : 0) + 14 * VS, s.fmt(tk), { anchor: 'middle', px: 11, fill: sub })); """)
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
