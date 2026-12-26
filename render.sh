#!/usr/bin/env bash
# ------------------------------------------------------------
# 将 index.html 导出为 GitHub 可上传的静态 PNG。
# 用法：bash render.sh
# 依赖：本机已安装 Google Chrome（或设置 CHROME_BIN）、python3。
# 输出：
#   dist/github-cover-editorial.png          1280 × 400  （@1x，个人主页头图）
#   dist/github-cover-editorial@2x.png       2560 × 800  （@2x，高分屏）
#   dist/github-social-preview-editorial.png   1280 × 640  （仓库分享封面）
#   dist/github-social-preview-editorial@2x.png 2560 × 1280
# ------------------------------------------------------------
set -euo pipefail
cd "$(dirname "$0")"

if [[ -z "${CHROME_BIN:-}" ]]; then
  for candidate in \
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    "/Applications/Chromium.app/Contents/MacOS/Chromium" \
    "$(command -v google-chrome || true)" \
    "$(command -v chromium || true)"; do
    if [[ -n "$candidate" && -x "$candidate" ]]; then CHROME_BIN="$candidate"; break; fi
  done
fi
if [[ -z "${CHROME_BIN:-}" || ! -x "$CHROME_BIN" ]]; then
  echo "找不到 Chrome/Chromium，请设置 CHROME_BIN 后重试。" >&2
  exit 1
fi

mkdir -p dist
URL="$(python3 -c 'from pathlib import Path; print(Path("index.html").resolve().as_uri() + "?export=1")')"

shot() {
  local scale="$1" height="$2" out="$3" variant="${4:-header}"
  local url="$URL"
  if [[ "$variant" == "social" ]]; then url="${URL}&size=social"; fi
  "$CHROME_BIN" --headless=new --disable-gpu --hide-scrollbars \
    --force-color-profile=srgb --force-device-scale-factor="$scale" \
    --window-size="1280,$height" --virtual-time-budget=2000 \
    --screenshot="$PWD/$out" "$url" >/dev/null 2>&1
}

shot 1 400 "dist/github-cover-editorial.png" header
shot 2 400 "dist/github-cover-editorial@2x.png" header
shot 1 640 "dist/github-social-preview-editorial.png" social
shot 2 640 "dist/github-social-preview-editorial@2x.png" social

echo "已导出："
ls -lh dist/github-cover-editorial.png dist/github-cover-editorial@2x.png \
       dist/github-social-preview-editorial.png dist/github-social-preview-editorial@2x.png
