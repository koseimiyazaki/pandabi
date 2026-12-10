#!/usr/bin/env python3
"""公開中の Artifact と、dist/ に組み立てたものを照合する。

    python3 -I tools/compare_live.py ex live-ex.json

live-ex.json は、claude-artifacts の list_files の結果（JSON）をそのまま保存したもの。
- 「同じ」：公開中と手元が一致
- 「違う」：どちらかが変わっている。作業の前なら、誰かが Artifact を直接直した可能性がある。
  その変更をリポジトリに取り込んでから作業する（手元で上書きして公開しない）
- 「手元だけ」「公開だけ」：ファイルの追加・削除
公開するときは、「違う」「手元だけ」のファイルだけを publish_files（mode patch）で送る。
"""
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
name, live_path = sys.argv[1], sys.argv[2]
live = json.loads(Path(live_path).read_text(encoding='utf-8'))
remote = {f['path']: f.get('sha256') for f in live['files']}
out = ROOT / 'dist' / name
local = {str(f.relative_to(out)): hashlib.sha256(f.read_bytes()).hexdigest() for f in out.rglob('*') if f.is_file()}
print(f'{name}: 公開中の版 {live.get("version")}')
diff = 0
for p in sorted(set(remote) | set(local)):
    if p not in local:
        print(f'  公開だけ  {p}'); diff += 1
    elif p not in remote:
        print(f'  手元だけ  {p}'); diff += 1
    elif remote[p] != local[p]:
        print(f'  違う      {p}'); diff += 1
print('  すべて同じ' if not diff else f'  違い {diff} 件')
sys.exit(1 if diff else 0)
