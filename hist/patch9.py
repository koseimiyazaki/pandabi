import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a))
    s = s.replace(a, b)
# 色の数値を別の数値に入れ替えても、グラデーションの種類・段階・割り当ては引き継ぐ（範囲と中心は値に固有なので引き継がない）
rep("const colorCfg = sh => (sh.colorCfg && sh.marks.color && sh.colorCfg.f === pk(sh.marks.color) ? sh.colorCfg : {});",
    "const colorCfg = sh => { const c = sh.colorCfg, p = sh.marks.color; if (!c || !p) return {}; if (c.f === pk(p)) return c; if (!isM(p)) return {}; const o = {}; for (const k of ['ramp', 'steps', 'scale']) if (c[k] != null && c[k] !== '') o[k] = c[k]; return o; };")
rep("  if (c.colorEdit != null) return (Object.keys(colorCfg(sh)).length > 0) === c.colorEdit;",
    "  if (c.colorEdit != null) return (Object.keys(colorCfg(sh)).length > 0) === c.colorEdit;\n  if (c.ramp) return (colorCfg(sh).ramp || 'auto') === c.ramp;\n  if (c.colorSteps != null) return (colorCfg(sh).steps || 0) === c.colorSteps;")
# 小窓が画面より高いときは、小窓の中でスクロールできるようにする（高さの低い画面で「適用」が画面の外に出ていた）
rep('animation:am-dialog-in .3s cubic-bezier(.2,0,0,1) both}', 'animation:am-dialog-in .3s cubic-bezier(.2,0,0,1) both}\n.am-dialog{max-height:calc(100dvh - 32px);overflow-y:auto;overscroll-behavior:contain}')
# 都道府県の境界を、白から薄いグレーに。淡い色（淡黄など）で塗った県が、白い背景に溶けて見えなくなるのを防ぐ
rep('<path d="${l.path}" fill="var(--surface-container-highest)" stroke="var(--surface)" stroke-width=".6"><title>${l.ja}（データなし）</title></path>', '<path d="${l.path}" fill="var(--surface-container-highest)" stroke="var(--outline)" stroke-width=".35"><title>${l.ja}（データなし）</title></path>')
rep('<path d="${l.path}" fill="${c.c}" stroke="var(--surface)" stroke-width=".6" class="pb-mark" data-i="${m.i}"', '<path d="${l.path}" fill="${c.c}" stroke="var(--outline)" stroke-width=".35" class="pb-mark" data-i="${m.i}"')
open(dst, 'w', encoding='utf-8').write(s)
