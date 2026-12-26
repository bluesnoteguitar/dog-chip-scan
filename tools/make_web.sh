#!/bin/sh
# 產生網頁版：複製一份專案、把貼圖縮到 1024 並改用有損壓縮，再匯出
# 用法：tools/make_web.sh <godot 執行檔> <輸出資料夾>
set -e
SRC=$(cd "$(dirname "$0")/.." && pwd); TMP=$(mktemp -d); OUT=$2; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
cp -r "$SRC"/. "$TMP"/; rm -rf "$TMP/.godot" "$TMP/.git" "$TMP/docs"
"$1" --headless --path "$TMP" --import >/dev/null 2>&1 || true
for f in "$TMP"/assets/room*.import; do case "$f" in *.glb.import) ;; *) sed -i 's/^compress\/mode=.*/compress\/mode=1/;s/^compress\/lossy_quality=.*/compress\/lossy_quality=0.82/;s/^process\/size_limit=.*/process\/size_limit=1024/;s/^detect_3d\/compress_to=.*/detect_3d\/compress_to=0/' "$f";; esac; done
# 網頁版場地用簡化打光，不需要法線與粗糙度貼圖（檢查檯墊子除外）
for f in "$TMP"/assets/room*_n.jpg.import "$TMP"/assets/room*_r.png.import; do case "$f" in *mat_*) ;; *) sed -i 's/^process\/size_limit=.*/process\/size_limit=16/' "$f";; esac; done
rm -rf "$TMP/.godot/imported"/room*.ctex "$TMP/.godot/imported"/room*.md5
"$1" --headless --path "$TMP" --import >/dev/null 2>&1 || true
"$1" --headless --path "$TMP" --export-release Web "$OUT/index.html"
"$1" --headless --path "$TMP" --export-pack Rest "$OUT/rest.pck"
VER=$(cat "$OUT"/index.pck "$OUT"/rest.pck "$OUT"/index.wasm | sha1sum | cut -c1-10)
sed -i "s/@VER@/$VER/;s/@REST@/$(wc -c < "$OUT/rest.pck")/" "$OUT/index.html"
rm -rf "$TMP"
