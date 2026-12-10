#!/usr/bin/env bash
# すべての確認をまとめて走らせる。リポジトリの一番上で実行する。
#   bash tools/test_all.sh          # 全部（10分ほど）
#   bash tools/test_all.sh quick    # 組み立てと lessons の照合だけ
set -u
cd "$(dirname "$0")/.."
ok=1
echo "== 組み立て"; python3 -I tools/build.py || exit 1
echo "== lessons.json がプログラムの出力と同じか"
cp pandabi/data/lessons.json /tmp/lessons.before.json
python3 -I work/lessons.py | tail -2 || ok=0
if cmp -s pandabi/data/lessons.json /tmp/lessons.before.json; then echo "  同じ"; else echo "  違う：lessons.json を手で直したか、lessons.py を直して出力し忘れている"; ok=0; fi
python3 -I tools/build.py >/dev/null
[ "${1:-}" = quick ] && { [ $ok = 1 ] && echo "OK" || echo "NG"; exit $((1-ok)); }

# 確かめるページを配る（本体 8765、データ活用演習 8766、サンリオ 8767）
pids=()
for x in "8765 dist/main" "8766 dist/ex" "8767 dist/sr"; do set -- $x; python3 -m http.server $1 --directory $2 >/dev/null 2>&1 & pids+=($!); done
trap 'kill ${pids[@]} 2>/dev/null' EXIT
sleep 1
run() { echo "== $1"; out=$(timeout 600 python3 -I "${@:2}" 2>&1 | grep -v -e agent-proxy -e accounts.google -e README -e "ask the person" -e "Allowed domains" -e "If you need" -e "Use the Read tool"); echo "$out" | grep -oE "^[0-9]+ steps.*|^[a-z0-9]+ steps.*|\"errs\": \[[^]]*\]|errors \[[^]]*\]|image: .*|Error.*" | tail -6; echo "$out" | grep -qE "Error|Traceback|problems \[[^]]|premature \[[^]]|\"errs\": \[[^]]" && ok=0; }
run test5  work/test5.py
run test13 work/test13.py
run test14 work/test14.py
run test16 work/test16.py
run test17 work/test17.py
run test20 work/test20.py
run test22 work/test22.py
run t17b   work/t17b.py
run t8     work/t8.py
run t8b    work/t8b.py http://localhost:8765/index.html
run t11    work/t11.py
run t12    work/t12.py
run t13d   work/t13d.py
run t21    work/t21.py
[ $ok = 1 ] && echo "== すべて OK" || echo "== NG があります（上を見る）"
exit $((1-ok))
