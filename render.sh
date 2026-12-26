#!/usr/bin/env bash
# ------------------------------------------------------------
# 将 index.html（农场封面）与 projects.html（像素任务板）导出为 GitHub 可上传的静态 PNG。
# 用法：bash render.sh
# 依赖：本机已安装 Google Chrome（或设置 CHROME_BIN）、python3。
# 输出：
#   dist/github-cover-pixel.png             1280 × 400  （@1x，个人主页头图）
#   dist/github-cover-pixel@2x.png          2560 × 800  （@2x，高分屏）
#   dist/github-social-preview-pixel.png    1280 × 640  （仓库分享封面）
#   dist/github-social-preview-pixel@2x.png 2560 × 1280
#   dist/projects-title.png / @2x.png       1280 × 104   栏目标题
#   dist/project-salespilot.png / @2x.png   1280 × 156   SalesPilot 任务卡
#   dist/project-self-evolving-agent.png / @2x.png       1280 × 156
#   dist/project-reimburseguard-agent.png / @2x.png      1280 × 156
#   dist/projects-more.png / @2x.png        1280 × 96   「更多项目」按钮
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
PROJECTS_URL="$(python3 -c 'from pathlib import Path; print(Path("projects.html").resolve().as_uri() + "?export=1&part=")')"

shot() {
  local scale="$1" height="$2" out="$3" variant="${4:-header}"
  local url="$URL"
  if [[ "$variant" == "social" ]]; then url="${URL}&size=social"; fi
  "$CHROME_BIN" --headless=new --disable-gpu --hide-scrollbars \
    --force-color-profile=srgb --force-device-scale-factor="$scale" \
    --window-size="1280,$height" --virtual-time-budget=4000 \
    --screenshot="$PWD/$out" "$url" >/dev/null 2>&1
}

shot 1 400 "dist/github-cover-pixel.png" header
shot 2 400 "dist/github-cover-pixel@2x.png" header
shot 1 640 "dist/github-social-preview-pixel.png" social
shot 2 640 "dist/github-social-preview-pixel@2x.png" social

shot_project() {
  local scale="$1" part="$2" height="$3" out="$4"
  "$CHROME_BIN" --headless=new --disable-gpu --hide-scrollbars \
    --force-color-profile=srgb --force-device-scale-factor="$scale" \
    --window-size="1280,$height" --virtual-time-budget=4000 \
    --default-background-color=00000000 \
    --screenshot="$PWD/$out" "${PROJECTS_URL}${part}" >/dev/null 2>&1
}

shot_project 1 title 104 "dist/projects-title.png"
shot_project 2 title 104 "dist/projects-title@2x.png"
shot_project 1 salespilot 156 "dist/project-salespilot.png"
shot_project 2 salespilot 156 "dist/project-salespilot@2x.png"
shot_project 1 self-evolving-agent 156 "dist/project-self-evolving-agent.png"
shot_project 2 self-evolving-agent 156 "dist/project-self-evolving-agent@2x.png"
shot_project 1 reimburseguard-agent 156 "dist/project-reimburseguard-agent.png"
shot_project 2 reimburseguard-agent 156 "dist/project-reimburseguard-agent@2x.png"
shot_project 1 more 96 "dist/projects-more.png"
shot_project 2 more 96 "dist/projects-more@2x.png"

echo "已导出："
ls -lh dist/github-cover-pixel.png dist/github-cover-pixel@2x.png \
       dist/github-social-preview-pixel.png dist/github-social-preview-pixel@2x.png \
       dist/projects-title.png dist/projects-title@2x.png \
       dist/project-salespilot.png dist/project-salespilot@2x.png \
       dist/project-self-evolving-agent.png dist/project-self-evolving-agent@2x.png \
       dist/project-reimburseguard-agent.png dist/project-reimburseguard-agent@2x.png \
       dist/projects-more.png dist/projects-more@2x.png
