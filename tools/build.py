#!/usr/bin/env python3
"""公開する3つのページを dist/ に組み立てる。

    python3 -I tools/build.py            # dist/main・dist/ex・dist/sr を作る
    python3 -I tools/build.py --sha      # 各ファイルの sha256 も表示する（公開中との照合用）

- 本体（main）は pandabi/ をそのまま写す。
- 派生版は pandabi/ を写したうえで、variants/<名前>.json の置き換えを index.html に当て、
  variants/<名前>/data/ にあるファイルで data/ を上書きする。
- 置き換えの old は、本体の index.html にちょうど1回だけ出てこなければならない。
  本体を直して当たらなくなったら、ここで止まる（黙って古い派生版を作らないため）。
"""
import hashlib, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, DIST, VAR = ROOT / 'pandabi', ROOT / 'dist', ROOT / 'variants'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build(name, spec):
    out = DIST / name
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SRC, out)
    if name == 'main':
        return out
    html = (out / 'index.html').read_text(encoding='utf-8')
    for i, r in enumerate(spec.get('replace', [])):
        if 're' in r:
            n = len(re.findall(r['re'], html))
            if n != 1:
                sys.exit(f'[{name}] 置き換え {i}（{r.get("why", "")}）の正規表現が {n} 回当たった：{r["re"][:60]}')
            html = re.sub(r['re'], lambda m: r['new'], html)
        else:
            n = html.count(r['old'])
            if n != 1:
                sys.exit(f'[{name}] 置き換え {i}（{r.get("why", "")}）が {n} 回当たった：{r["old"][:60]!r}')
            html = html.replace(r['old'], r['new'])
    (out / 'index.html').write_text(html, encoding='utf-8')
    over = VAR / name
    if over.exists():
        for f in over.rglob('*'):
            if f.is_file():
                dst = out / f.relative_to(over)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, dst)
    return out


def main():
    specs = json.loads((VAR / 'artifacts.json').read_text(encoding='utf-8'))
    for name in specs:
        spec = json.loads((VAR / f'{name}.json').read_text(encoding='utf-8')) if name != 'main' else {}
        out = build(name, spec)
        print(f'{name}: {out.relative_to(ROOT)}')
        if '--sha' in sys.argv:
            for f in sorted(out.rglob('*')):
                if f.is_file():
                    print(f'  {sha(f)[:16]}  {f.relative_to(out)}')


if __name__ == '__main__':
    main()
