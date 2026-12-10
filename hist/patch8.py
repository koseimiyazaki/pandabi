import sys, json
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
P = json.load(open('/home/claude/pal/pastel.json', encoding='utf-8'))
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a))
    s = s.replace(a, b)
css = lambda m: ''.join(f'--viz-pastel-{f+1}-{t+1}:{c};' for f, row in enumerate(P[m]) for t, c in enumerate(row))
# CSS variables: append after the fancy block of each theme
for m, anchor in (('light', '--viz-fancy-6-4:#58cba4;'), ('dark', '--viz-fancy-6-4:#035e47;')):
    rep(anchor, anchor + css(m))
rep('"dark": [["#dc3f84", "#bf3672", "#9f3260", "#812d4f"], ["#ba8c01", "#9d7501", "#816001", "#664b00"], ["#06a0dd", "#0286bb", "#006e9a", "#03577a"], ["#ed6300", "#c95200", "#a64200", "#833404"], ["#a86ffa", "#8e5cd5", "#744cad", "#5b3d87"], ["#04ad84", "#04926f", "#04785a", "#035e47"]]}};',
    '"dark": [["#dc3f84", "#bf3672", "#9f3260", "#812d4f"], ["#ba8c01", "#9d7501", "#816001", "#664b00"], ["#06a0dd", "#0286bb", "#006e9a", "#03577a"], ["#ed6300", "#c95200", "#a64200", "#833404"], ["#a86ffa", "#8e5cd5", "#744cad", "#5b3d87"], ["#04ad84", "#04926f", "#04785a", "#035e47"]]}, "pastel": ' + json.dumps(P, ensure_ascii=False) + '};')
rep("const PALNAME = { chic: 'シック', fancy: 'ファンシー' };", "// pastel：デフォルメ日本地図（chizutodesign）の地方色の色みをもとに、隣どうしが見分けられるよう明るさと鮮やかさを調整した組\nconst PALNAME = { chic: 'シック', fancy: 'ファンシー', pastel: 'パステル' };")
rep("const sw = k => [0, 1, 2, 3, 4].map(", "const sw = k => [0, 1, 2, 3, 4, 5].map(")
rep('色の組を「シック」「ファンシー」から選びます。', '色の組を「シック」「ファンシー」「パステル」から選びます。')
rep("const seqColor = (pal, t) => ({ c: `color-mix(in oklab,var(--viz-${pal}-1-1) ${Math.round(100 * t)}%,var(--viz-${pal}-1-4))`, dark: inkOnCat(PAL[pal][theme()][0][t > .5 ? 0 : 3]) });",
    "// 数値の濃淡の両端。淡い色の組（seq を持つ組）は、1色目のままだと差が見えないので、同じ色みの濃い色まで伸ばす\nconst seqEnds = pal => PAL[pal].seq ? PAL[pal].seq[theme()] : [PAL[pal][theme()][0][3], PAL[pal][theme()][0][0]];\nconst seqColor = (pal, t) => { const [lo, hi] = seqEnds(pal), s = PAL[pal].seq; return { c: s ? `color-mix(in oklab,${hi} ${Math.round(100 * t)}%,${lo})` : `color-mix(in oklab,var(--viz-${pal}-1-1) ${Math.round(100 * t)}%,var(--viz-${pal}-1-4))`, dark: inkOnCat(t > .5 ? hi : lo) }; };")
rep("{ c: `color-mix(in oklab,var(--viz-${pal}-1-1) ${w}%,var(--surface-container-highest))`, dark: a > .5 }; };", "{ c: `color-mix(in oklab,${PAL[pal].seq ? seqEnds(pal)[1] : `var(--viz-${pal}-1-1)`} ${w}%,var(--surface-container-highest))`, dark: a > .5 }; };")
open(dst, 'w', encoding='utf-8').write(s)
