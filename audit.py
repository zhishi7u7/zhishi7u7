#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
青山农场 · 像素风 GitHub 封面验收
----------------------------------
先导出成图，再运行验收：

    bash render.sh
    python3 audit.py

依赖：playwright（驱动本机 Google Chrome）、Pillow。

覆盖：
  1. 源码 / 资源 / 文案 / README / 自动化工作流
  2. 头图与社交预览的运行时布局、字体、Canvas 像素、交互状态
  3. 四张导出 PNG 的尺寸、体积、颜色数量与关键配色覆盖
  4. README 实际展示宽度（846px）与移动端缩放

结果写入 screens/audit-result.json 与 PIXEL-验收报告.md。
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SCREENS = ROOT / "screens"
SCREENS.mkdir(exist_ok=True)

CHROME = next((p for p in [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
] if Path(p).exists()), None)

REQUIRED_FIELDS = [
    "kicker", "nameLatin", "nameHan", "role", "intro",
]
VISIBLE_FIELDS = ["kicker", "nameLatin", "role", "intro"]

checks: list[dict] = []


def check(group: str, name: str, ok: bool, observed) -> bool:
    checks.append({"group": group, "name": name, "pass": bool(ok), "observed": observed})
    print(f"[{'PASS' if ok else 'FAIL'}] {group} · {name}: {observed}")
    return bool(ok)


def inside(inner: dict, outer: dict, tol: float = 0.6) -> bool:
    return (
        inner["x"] >= outer["x"] - tol
        and inner["y"] >= outer["y"] - tol
        and inner["right"] <= outer["right"] + tol
        and inner["bottom"] <= outer["bottom"] + tol
    )


# ============================================================
# 0. 源码 / 资源 / README / 工作流
# ============================================================
index_src = (ROOT / "index.html").read_text(encoding="utf-8")
scene_src = (ROOT / "scene.js").read_text(encoding="utf-8")
content_src = (ROOT / "content.js").read_text(encoding="utf-8")
render_src = (ROOT / "render.sh").read_text(encoding="utf-8")
projects_src = (ROOT / "projects.html").read_text(encoding="utf-8")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
css_src = re.search(r"<style>(.*?)</style>", index_src, re.S).group(1)  # type: ignore[union-attr]
css_nc = re.sub(r"/\*.*?\*/", "", css_src, flags=re.S)

tokens = ["--sky", "--ink", "--outline", "--wood-dark", "--parchment", "--parchment-hi",
          "--parchment-shade", "--rust", "--gold", "--gold-hi", "--leaf", "--leaf-hi", "--cream"]
check("源码", "设计令牌完整（天空 / 墨色 / 木头 / 羊皮纸 / 锈红 / 金 / 叶绿）",
      all(t + ":" in css_nc for t in tokens), {t: (t + ":" in css_nc) for t in tokens})
check("源码", "画面为硬边像素风：未使用 blur / backdrop-filter / drop-shadow",
      not re.search(r"blur\(|backdrop-filter|filter:\s*drop-shadow", css_nc),
      "无模糊滤镜；仅有硬偏移阴影与像素字体")
check("源码", "没有远程样式 / 脚本 / 图片 / 字体依赖",
      not re.search(r"https?://[^\"')\s]+\.(?:css|js|png|gif|jpe?g|svg|woff2?)(?:[?#][^\"')\s]*)?", css_nc + index_src + scene_src),
      "字体、样式与场景全部本地内联/相对路径")
check("源码", "场景为独立 Canvas 脚本，尺寸为 320×100 / 320×160 低分辨率像素画布",
      all(x in scene_src for x in ['getContext("2d")', "var W = 320", "var H = social ? 160 : 100", "imageSmoothingEnabled = false"]),
      {"scene.js": f"{len(scene_src):,} chars", "render.sh": bool(render_src)})
row_group = re.search(
    r"ctx\.save\(\);\s*ctx\.translate\(0, ROW_DROP\);(.*?)ctx\.restore\(\);\s*ctx\.restore\(\);",
    scene_src, re.S)
foreground_calls = [
    "drawLeftPines()", "drawWindmill()", "drawSilo()", "drawBarn()", "drawOak()",
    "drawHouse()", "drawMailAndPinwheel()", "drawField()", "drawScarecrow()",
    "drawRobot()", "drawYardLife()", "drawPond()", "drawDetails()",
]
check("源码", "农舍与农场前景整排共用 ROW_DROP 下沉 2 个像素格（8px @1280），天空 / 远山 / 丘陵保持原位",
      re.search(r"var ROW_DROP = 2;", scene_src) is not None and row_group is not None
      and all(call in row_group.group(1) for call in foreground_calls),
      {"ROW_DROP": 2, "pixelShiftAt1280": 8, "groupedCalls": foreground_calls})
check("源码", "文案集中在 content.js，包含预期的全部字段",
      all(re.search(rf"\b{re.escape(k)}\s*:", content_src) for k in REQUIRED_FIELDS),
      REQUIRED_FIELDS)
check("源码", "当前主文件不含旧版设计名称或旧文案",
      not any(x in (index_src + scene_src + content_src + readme) for x in ["Pixel Bloom", "StyleKit", "Portfolio · 个人作品集", "github-cover-editorial"]),
      "已替换为青山农场 · 像素农场风")
check("源码", "封面底部 HUD、跳转按钮及其样式和文案配置均已移除",
      not any(x in (index_src + content_src) for x in
              ["class=\"hud\"", ".hud", "hud__", "profile-link", "id=\"cta\"", "ctaLabel",
               "linkLabel", "quoteNote", "profileUrl", "ctaUrl", "View Projects"])
      and not re.search(r"\.btn(?:\b|__)", css_nc),
      "index.html 与 content.js 不再包含底部横条、按钮或相关字段")
check("源码", "底部窄木边为独立的纯装饰空元素：12px 高、aria-hidden、不承载任何文字",
      '<div class="trim" aria-hidden="true"></div>' in index_src
      and re.search(r"\.trim\s*\{[^}]*height:\s*12px;", css_nc, re.S) is not None
      and "content:" not in re.search(r"\.trim\s*\{([^}]*)\}", css_nc, re.S).group(1),
      "div.trim 空元素 · CSS 高 12px · 无 ::before/::after 文案")

# 像素任务板：与农场封面同一套字体与色板，只保留前三个项目
projects_css = re.search(r"<style>(.*?)</style>", projects_src, re.S).group(1)
check("像素任务板", "沿用农场封面的墨色 / 深木 / 羊皮纸 / 金 / 叶绿令牌",
      all(t in projects_css for t in ["--ink: #3a2116", "--outline: #2a170f", "--wood-dark: #2e1c13", "--wood: #6d3f28",
                                       "--parchment: #f7e5b7", "--parchment-hi: #fff1c9", "--parchment-shade: #d7a56a",
                                       "--rust: #9f4528", "--gold: #f8c34f", "--gold-hi: #ffe38c", "--leaf: #8fc45e",
                                       "--leaf-hi: #d5e981", "--cream: #ffe6ad"]),
      "同一组 13 个青山农场设计令牌")
check("像素任务板", "本地复用 Press Start 2P + Fusion Pixel woff2，无远程资源",
      'url("assets/fonts/press-start-2p-latin-400-normal.woff2")' in projects_css
      and 'url("assets/fonts/fusion-pixel-12px-proportional-zh_hans.woff2")' in projects_css
      and not re.search(r"https?://", projects_src), "两套本地字体；零外链")
check("像素任务板", "五段模板：栏目标题 + 三张项目任务卡 + 更多项目按钮",
      all(f'id="part-{x}"' in projects_src for x in ["title", "salespilot", "self-evolving-agent", "reimburseguard-agent", "more"])
      and projects_src.count('class="part part-card"') == 3, "title · 3 cards · more")
check("像素任务板", "卡片直角、硬偏移阴影；标题 Press Start 2P 32px、中文说明 Fusion Pixel 24px",
      "border-radius" not in projects_css and "8px 8px 0 var(--outline)" in projects_css and "3px 3px 0 var(--gold)" in projects_css
      and "font-size: 32px" in projects_css and "font-size: 24px" in projects_css,
      "0 圆角 · 8px 墨褐硬影 · 金色 3px 字影 · 32px 拉丁项目名 + 24px 中文简介")

font_files = {
    "Press Start 2P": ROOT / "assets/fonts/press-start-2p-latin-400-normal.woff2",
    "Fusion Pixel": ROOT / "assets/fonts/fusion-pixel-12px-proportional-zh_hans.woff2",
    "Press OFL": ROOT / "assets/fonts/LICENSE-press-start-2p.txt",
    "Fusion OFL": ROOT / "assets/fonts/LICENSE-fusion-pixel.txt",
}
check("字体资源", "Press Start 2P（拉丁标题）与 Fusion Pixel（中文）本地随仓库分发",
      font_files["Press Start 2P"].exists() and font_files["Press Start 2P"].stat().st_size == 12012
      and font_files["Fusion Pixel"].exists() and font_files["Fusion Pixel"].stat().st_size > 900_000,
      {"Press Start 2P": font_files["Press Start 2P"].stat().st_size if font_files["Press Start 2P"].exists() else 0,
       "Fusion Pixel": font_files["Fusion Pixel"].stat().st_size if font_files["Fusion Pixel"].exists() else 0})
check("字体资源", "两款字体均附 SIL OFL 许可证，@font-face 使用本地相对路径",
      "SIL Open Font License" in font_files["Press OFL"].read_text(errors="replace")
      and "SIL OPEN FONT LICENSE" in font_files["Fusion OFL"].read_text(errors="replace").upper()
      and 'url("assets/fonts/press-start-2p-latin-400-normal.woff2")' in css_nc
      and 'url("assets/fonts/fusion-pixel-12px-proportional-zh_hans.woff2")' in css_nc,
      "woff2 + OFL 1.1；font-display: block")

# README：只保留主页内容，封面仍在顶部，git-village 像素小镇在底部
pos_cover = readme.find('<img src="dist/github-cover-pixel@2x.png"')
pos_intro = readme.find("## 你好，我是")
pos_projects = readme.find('<img src="dist/projects-title@2x.png"')
pos_card1 = readme.find('<img src="dist/project-salespilot@2x.png"')
pos_card2 = readme.find('<img src="dist/project-self-evolving-agent@2x.png"')
pos_card3 = readme.find('<img src="dist/project-reimburseguard-agent@2x.png"')
pos_more_button = readme.find('<img src="dist/projects-more@2x.png"')
pos_quote = readme.find('<p align="center">人生何处不青山</p>')
pos_tree_img = readme.find('<img src="village/village.gif"')
poem_lines = [
    "穿过雾气昭昭的田野", "分不清哪里是蓝", "哪里是绿", "现在是凌晨的四点四十四分",
    "我在每个不动声色的早晨醒来", "“干涸的喉咙会要了我的命”", "越快驶离这钢铁古城",
    "越感觉到工业化的痕迹在层层剥离出我的心", "激进的不知疲倦的将在前方停下",
    "“一轮弯月在云雾中垂望”", "又见赤色的轮廓从天边升起", "于 哈尔滨到北京的火车 羊圈子镇",
]
poem_html = "<br>".join(poem_lines)
pos_tree_caption = readme.find(poem_html)
check("README", "封面 → 问候 → 像素任务板标题 → 三张任务卡 → 更多项目 → 签名 → 像素小镇 → 题注诗",
      0 <= pos_cover < pos_intro < pos_projects < pos_card1 < pos_card2 < pos_card3 < pos_more_button < pos_quote < pos_tree_img < pos_tree_caption,
      {"封面": pos_cover, "问候": pos_intro, "任务板标题": pos_projects, "卡1": pos_card1, "卡2": pos_card2, "卡3": pos_card3, "更多按钮": pos_more_button, "签名": pos_quote, "像素小镇": pos_tree_img, "题注诗": pos_tree_caption})
check("README", "顶部封面仍引用 2x 成图，并写有有效的 alt 描述",
      0 <= pos_cover < pos_intro and (ROOT / "dist/github-cover-pixel@2x.png").exists()
      and bool(re.search(r'<img src="dist/github-cover-pixel@2x\.png" alt="[^"]{8,}"', readme)),
      "dist/github-cover-pixel@2x.png · alt 非空")

cover_url = "https://github.com/zhishi7u7?tab=repositories"
cover_linked = bool(re.search(
    r'<a\s+href="' + re.escape(cover_url) + r'"[^>]*>\s*<img src="dist/github-cover-pixel@2x\.png"', readme))
check("README", "封面整图仍由 README 外层链接包裹，点击图片可进入仓库列表（图片本身不再叠加按钮）",
      cover_linked, {"coverUrl": cover_url, "anchorWrapsCover": cover_linked})
projects_expect = [
    ("SalesPilot", "SalesPilot", "salespilot", "智能销售助手 Agent：本地知识库 RAG、确定性报价、输出护栏、Reflection 与 Trace 评测"),
    ("self-evolving-agent", "self-evolving-agent", "self-evolving-agent", "自我进化 Agent：通过评测门控与 LLM 变异迭代优化 system prompt 与工具描述"),
    ("reimburseguard-agent", "reimburseguard-agent", "reimburseguard-agent", "智票风控 Agent：政策可配置、风险拦截、可解释评分、评测台与受控 Agent"),
]
cards_ok = True
for repo, title, slug, desc in projects_expect:
    pat = (r'<a href="https://github\.com/zhishi7u7/' + re.escape(repo) + r'"><img src="dist/project-' + re.escape(slug)
           + r'@2x\.png" alt="' + re.escape(title + " — " + desc) + r'" width="100%"></a>')
    cards_ok &= bool(re.search(pat, readme)) and f'<h3 class="name">{title}</h3>' in projects_src and f'<p class="desc">{desc}</p>' in projects_src
check("README", "只保留前三个项目；每张任务卡整图可点并指向对应仓库，alt 与源码文案一致",
      cards_ok and "awesome-dsh-plugin" not in readme and "frontend-system" not in readme
      and "| 项目 | 简介 |" not in readme and "### 最近在做的项目" not in readme,
      ["SalesPilot → /SalesPilot", "self-evolving-agent → /self-evolving-agent", "reimburseguard-agent → /reimburseguard-agent", "后两项与旧 Markdown 表格已移除"])
check("README", "像素任务板标题与「更多项目 → 我的仓库列表」按钮图片已接入，按钮整图链接至仓库列表",
      '<img src="dist/projects-title@2x.png" alt="最近在做的项目" width="100%">' in readme
      and '<a href="https://github.com/zhishi7u7?tab=repositories"><img src="dist/projects-more@2x.png" alt="更多项目：我的仓库列表" width="100%"></a>' in readme
      and 'id="part-more"' in projects_src and "更多项目" in projects_src and "我的仓库列表" in projects_src,
      "dist/projects-title@2x.png · dist/projects-more@2x.png → repositories")
check("README", "主页正文干净：无技术命令、代码块、验收报告或脚本引用",
      not any(x in readme for x in ["render.sh", "audit.py", "PIXEL-验收报告", "```", "node --check", "python3 "]),
      "只保留个人主页内容")
check("README", "签名「人生何处不青山」已去掉句号；签名与下方题注诗均由 <sub> 小字升为正常正文段落（10.5px → 14px）",
      '<p align="center">人生何处不青山</p>' in readme
      and "人生何处不青山。" not in readme
      and "<sub>" not in readme and "</sub>" not in readme
      and poem_html in readme,
      {"signature": "人生何处不青山", "periodRemoved": "人生何处不青山。" not in readme,
       "subTagsRemaining": readme.count("<sub>"), "captionFont": "10.5px → 14px（约 1.33 倍，GitHub README 支持的原生常规正文字号）"})
tree_tag_match = re.search(r'<img src="village/village\.gif"[^>]*>', readme)
tree_tag = tree_tag_match.group(0) if tree_tag_match else ""
check("README", "git-village 像素小镇位于全页最底部并铺满正文宽度显示（原图 768×512 完整场景背景）；题注为十二行诗，旧宣传句与来源链接已移除",
      pos_tree_img > 0 and 'width="100%"' in tree_tag and readme.count(poem_html) == 1
      and readme.rstrip().endswith("</p>") and pos_tree_caption > pos_tree_img
      and (ROOT / "village/village.gif").exists() and "bonsai" not in readme
      and "长成了这座像素小镇" not in readme and "git-village" not in readme and "raynbowy23" not in readme,
      {"tag": tree_tag, "native": "768×512", "display": "100%（铺满正文宽度）", "poemLines": poem_lines,
       "oldCaptionRemoved": "长成了这座像素小镇" not in readme, "sourceLinkRemoved": "git-village" not in readme,
       "gifExists": (ROOT / "village/village.gif").exists()})

workflow = (ROOT / ".github/workflows/village.yml").read_text(encoding="utf-8")
check("自动化", "git-village 工作流：每日定时 + 手动触发、contents: write、固定发布版本 v0.1.0 + SHA-256 校验、historic 完整场景背景",
      "raynbowy23/git-village" in workflow and 'gh release download "v0.1.0"' in workflow and "sha256sum -c" in workflow
      and 'cron: "20 0 * * *"' in workflow and "workflow_dispatch:" in workflow and "contents: write" in workflow
      and "--setting historic --background scene" in workflow and not (ROOT / ".github/workflows/bonsai.yml").exists() and not (ROOT / "output").exists(),
      "cron 00:20 UTC（北京 08:20）· workflow_dispatch · 发布版 v0.1.0 + SHA-256 校验 · historic + --background scene 完整场景 · 旧 bonsai 工作流与 output 已移除")

# 本机路径 / 密钥泄漏扫描（只扫描当前生效源文件）
leak_files = ["index.html", "scene.js", "content.js", "projects.html", "README.md", "render.sh"]
leak_patterns = [
    r"/Users/[^/\s]+/", r"/home/[^/\s]+/", r"C:\\Users\\[^\\\s]+\\",
    r"sk-[A-Za-z0-9]{16,}", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}",
    r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY",
]
leaks = []
for fn in leak_files:
    text = (ROOT / fn).read_text(encoding="utf-8")
    for pat in leak_patterns:
        if re.search(pat, text):
            leaks.append({"file": fn, "pattern": pat})
check("安全", "当前生效源文件不含本机绝对路径、真实密钥或私钥块",
      not leaks, leaks or f"已扫描 {len(leak_files)} 个文件")

# 渲染脚本与输出 GIF
check("导出脚本", "render.sh 导出 1x/2x 头图、社交预览与像素任务板（标题 / 3 卡 / 更多按钮）共 14 张到 dist/",
      all(x in render_src for x in ['"dist/github-cover-pixel.png"', '"dist/github-cover-pixel@2x.png"',
                                    '"dist/github-social-preview-pixel.png"', '"dist/github-social-preview-pixel@2x.png"',
                                    '"dist/projects-title.png"', '"dist/projects-title@2x.png"',
                                    '"dist/project-salespilot.png"', '"dist/project-salespilot@2x.png"',
                                    '"dist/project-self-evolving-agent.png"', '"dist/project-self-evolving-agent@2x.png"',
                                    '"dist/project-reimburseguard-agent.png"', '"dist/project-reimburseguard-agent@2x.png"',
                                    '"dist/projects-more.png"', '"dist/projects-more@2x.png"', "--default-background-color=00000000"]),
      "4 张农场图 + 10 张透明 RGBA 任务板图；文件名与 README 引用一致")

# ============================================================
# 1. 浏览器运行时
# ============================================================
SNAPSHOT_JS = r"""
() => {
  const q = s => document.querySelector(s);
  const qa = s => [...document.querySelectorAll(s)];
  const box = e => { const r = e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}; };
  const css = (s, p) => getComputedStyle(q(s))[p];
  const canvas = q('#farm');
  const data = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
  let opaque = 0; const colors = new Set();
  for (let i = 0; i < data.length; i += 4) {
    if (data[i + 3] === 255) opaque++;
    colors.add((data[i] << 16) | (data[i + 1] << 8) | data[i + 2]);
  }
  const cover = box(q('#cover'));
  const title = box(q('.title'));
  const plaque = box(q('.plaque'));
  const trim = q('.trim');
  return {
    cover, stage: box(q('#stage')), overlay: box(q('.overlay')), farm: box(q('#farm')),
    kicker: box(q('.kicker')), title, plaque, role: box(q('.role')), intro: box(q('.intro')),
    titleLayers: qa('.title__layer').map(e => e.textContent),
    titleAria: q('#cover-title').getAttribute('aria-label'),
    coverAria: q('#cover').getAttribute('aria-label'),
    titleFaceFill: css('.title__layer--face', 'webkitTextFillColor'),
    titleFaceBg: css('.title__layer--face', 'backgroundImage'),
    titleStroke: css('.title__layer--face', 'webkitTextStrokeWidth'),
    titleFont: css('.title', 'fontFamily'),
    cnFont: css('.role', 'fontFamily'),
    imageRendering: css('.farm', 'imageRendering'),
    canvas: {w: canvas.width, h: canvas.height, opaque, colors: colors.size},
    content: window.COVER_CONTENT || {},
    texts: {
      kicker: q('[data-field="kicker"]').textContent,
      role: q('.role').textContent,
      intro: q('.intro').textContent
    },
    hasHud: !!q('.hud'),
    interactiveCount: qa('#cover a, #cover button, #cover [role="button"]').length,
    coverText: q('#cover').innerText,
    trim: box(trim),
    trimText: trim.innerText,
    trimChildCount: trim.children.length,
    trimBg: getComputedStyle(trim).backgroundColor,
    trimTopColor: getComputedStyle(trim).borderTopColor,
    trimTopWidth: getComputedStyle(trim).borderTopWidth,
    trimBottomColor: getComputedStyle(trim).borderBottomColor,
    trimBottomWidth: getComputedStyle(trim).borderBottomWidth,
    fonts: [...document.fonts].map(f => [f.family.replace(/["']/g, ''), f.status]),
    overflow: {
      coverSw: q('#cover').scrollWidth, coverSh: q('#cover').scrollHeight,
      coverCw: q('#cover').clientWidth, coverCh: q('#cover').clientHeight,
      docSw: document.documentElement.scrollWidth, docSh: document.documentElement.scrollHeight,
      iw: innerWidth, ih: innerHeight
    },
    socialClass: q('#cover').classList.contains('cover--social'),
    titleCenterError: Math.abs((title.x + title.right) / 2 - (cover.x + cover.right) / 2),
    plaqueCenterError: Math.abs((plaque.x + plaque.right) / 2 - (cover.x + cover.right) / 2),
    roleColor: css('.role', 'color'),
    fieldKeys: [...new Set(qa('[data-field]').map(e => e.getAttribute('data-field')))].sort()
  };
}
"""


def runtime_header_checks(tag: str, d: dict, social: bool) -> None:
    ch, cw = (640, 1280) if social else (400, 1280)
    canvas_h = 160 if social else 100
    check(tag, f"画布与封面尺寸：{cw}×{ch}，Canvas {320}×{canvas_h}",
          abs(d["cover"]["w"] - cw) < 0.1 and abs(d["cover"]["h"] - ch) < 0.1
          and d["canvas"]["w"] == 320 and d["canvas"]["h"] == canvas_h,
          {"cover": d["cover"], "canvas": d["canvas"]})
    check(tag, "低分辨率画布逐像素整倍放大，image-rendering 为 pixelated",
          d["imageRendering"] in ("pixelated", "crisp-edges"), d["imageRendering"])
    check(tag, "Canvas 完全不透明且颜色数量充足（薄雾、天空、山、农田全部绘制）",
          d["canvas"]["opaque"] == 320 * canvas_h and d["canvas"]["colors"] >= 400,
          {"opaque": d["canvas"]["opaque"], "total": 320 * canvas_h, "colors": d["canvas"]["colors"]})
    check(tag, "两款本地像素字体均已加载",
          sorted(d["fonts"]) == [["Fusion Pixel", "loaded"], ["Press Start 2P", "loaded"]],
          d["fonts"])
    check(tag, "标题主字体为 Press Start 2P，中文说明为 Fusion Pixel",
          "Press Start 2P" in d["titleFont"] and "Fusion Pixel" in d["cnFont"],
          {"title": d["titleFont"], "cn": d["cnFont"]})
    name_latin = d["content"].get("nameLatin", "")
    name_han = d["content"].get("nameHan", "")
    expected_aria = (name_han + " · " + name_latin) if name_han else name_latin
    check(tag, "标题三层文字一致，可访问名称与 content.js 同步",
          bool(name_latin) and d["titleLayers"] == [name_latin, name_latin, name_latin]
          and d["titleAria"] == expected_aria
          and name_latin in (d["coverAria"] or ""),
          {"layers": d["titleLayers"], "aria": d["titleAria"]})
    check(tag, "标题为奶油金渐变字面 + 深色硬描边 + 木质立体投影",
          d["titleFaceFill"] == "rgba(0, 0, 0, 0)" and "linear-gradient" in d["titleFaceBg"] and d["titleStroke"] in ("6px", "7px"),
          {"fill": d["titleFaceFill"], "stroke": d["titleStroke"], "bg": d["titleFaceBg"]})
    content = d["content"]
    has_fields = all(k in content for k in REQUIRED_FIELDS)
    visible_filled = all(str(content.get(k, "")).strip() for k in VISIBLE_FIELDS)
    check(tag, "content.js 字段齐全，封面内可见文案非空",
          has_fields and visible_filled,
          {"fields": has_fields, "visibleFilled": visible_filled, "keys": sorted(content.keys())})
    text_match = all(d["texts"][k] == str(content.get(k, "")) for k in
                     ["kicker", "role", "intro"])
    check(tag, "封面文案全部来自 content.js，data-field 仅覆盖小标题 / 标题 / 身份 / 简介 4 类",
          text_match and d["fieldKeys"] == ["intro", "kicker", "nameLatin", "role"],
          {"texts": d["texts"], "fieldKeys": d["fieldKeys"]})
    check(tag, "旧 HUD 已移除：无 .hud、无内层按钮，也不存在旧 HUD 文案",
          not d["hasHud"] and d["interactiveCount"] == 0
          and all(x not in d["coverText"] for x in ["View Projects", "GitHub /", "人生何处不青山"]),
          {"hasHud": d["hasHud"], "interactiveCount": d["interactiveCount"], "coverText": d["coverText"]})
    check(tag, "底部只保留 12px 高的无字棕色窄木边，铺满整条底边且内部零文本节点",
          d["trim"]["h"] == 12 and abs(d["trim"]["bottom"] - ch) < 0.1
          and abs(d["trim"]["x"] - d["cover"]["x"]) < 0.1 and abs(d["trim"]["w"] - cw) < 0.1
          and d["trimText"] == "" and d["trimChildCount"] == 0
          and d["trimBg"] == "rgb(74, 44, 29)"
          and d["trimTopColor"] == "rgb(134, 84, 53)" and d["trimTopWidth"] == "2px"
          and d["trimBottomColor"] == "rgb(36, 21, 14)" and d["trimBottomWidth"] == "2px",
          {"trim": d["trim"], "text": d["trimText"], "children": d["trimChildCount"],
           "bg": d["trimBg"], "top": [d["trimTopColor"], d["trimTopWidth"]],
           "bottom": [d["trimBottomColor"], d["trimBottomWidth"]]})
    check(tag, "农场 Canvas 铺满整张封面，木边仅贴底轻覆 12px、不占用独立布局高度",
          abs(d["farm"]["y"] - d["cover"]["y"]) < 0.1 and abs(d["farm"]["bottom"] - d["cover"]["bottom"]) < 0.1
          and abs(d["farm"]["h"] - ch) < 0.1 and abs(d["farm"]["w"] - cw) < 0.1,
          {"farm": d["farm"], "cover": d["cover"]})
    check(tag, "无横向或纵向溢出，封面内部内容完整落在画布内",
          d["overflow"]["coverSw"] == cw and d["overflow"]["coverSh"] == ch
          and d["overflow"]["docSw"] == d["overflow"]["iw"]
          and inside(d["overlay"], d["cover"], 1),
          d["overflow"])
    check(tag, "标题与简介牌水平居中（误差 < 0.8px）",
          d["titleCenterError"] < 0.8 and d["plaqueCenterError"] < 0.8,
          {"titleCenterError": round(d["titleCenterError"], 3), "plaqueCenterError": round(d["plaqueCenterError"], 3)})
    gap_k = d["title"]["y"] - d["kicker"]["bottom"]
    gap_p = d["plaque"]["y"] - d["title"]["bottom"]
    expected_gap = 20 if social else 16
    check(tag, f"自上而下留白：小标题 → 大标题 → 简介牌无重叠，标题与简介牌之间留出 {expected_gap}px 空隙",
          gap_k >= 6 and abs(gap_p - expected_gap) < 0.5
          and inside(d["kicker"], d["cover"]) and inside(d["title"], d["cover"]) and inside(d["plaque"], d["cover"]),
          {"kicker→title": round(gap_k, 2), "title→plaque": round(gap_p, 2), "expectedTitleToPlaque": expected_gap,
           "kicker": d["kicker"], "title": d["title"], "plaque": d["plaque"]})
    plaque_limit = 290 if social else 204
    check(tag, "简介牌留在农场上半区，下方给整体下沉后的前景保留空间",
          d["plaque"]["bottom"] <= plaque_limit,
          {"plaqueBottom": round(d["plaque"]["bottom"], 1), "limit": plaque_limit})
    if social:
        check(tag, "社交预览（1280×640）启用 cover--social 加长布局，底部同样只有窄木边",
              d["socialClass"] and not d["hasHud"],
              {"socialClass": d["socialClass"], "hasHud": d["hasHud"]})
    else:
        check(tag, "主页头图（1280×400）使用标准布局，底部同样只有窄木边",
              not d["socialClass"] and not d["hasHud"],
              {"socialClass": d["socialClass"], "hasHud": d["hasHud"]})


with sync_playwright() as pw:
    if not CHROME:
        check("运行环境", "找到可用 Chrome/Chromium", False, "未找到浏览器")
        browser = None
    else:
        browser = pw.chromium.launch(executable_path=CHROME, headless=True)

    if browser:
        base = (ROOT / "index.html").as_uri()

        # ---------- 头图桌面：布局 ----------
        page = browser.new_page(viewport={"width": 1280, "height": 400}, device_scale_factor=1)
        page.goto(base + "?export=1", wait_until="load")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(120)
        header = page.evaluate(SNAPSHOT_JS)
        runtime_header_checks("头图", header, social=False)
        page.screenshot(path=str(SCREENS / "preview-header.png"))
        page.close()

        # ---------- 社交预览（1280×640） ----------
        page = browser.new_page(viewport={"width": 1280, "height": 640}, device_scale_factor=1)
        page.goto(base + "?export=1&size=social", wait_until="load")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(120)
        social = page.evaluate(SNAPSHOT_JS)
        runtime_header_checks("社交预览", social, social=True)
        page.screenshot(path=str(SCREENS / "preview-social.png"))
        page.close()

        # ---------- README 实际展示宽度 846px（@2x 屏幕） ----------
        page = browser.new_page(viewport={"width": 846, "height": 265}, device_scale_factor=2)
        page.goto(base + "?export=1", wait_until="load")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(120)
        r846 = page.evaluate(SNAPSHOT_JS)
        page.screenshot(path=str(SCREENS / "preview-readme-846.png"), clip={"x": 0, "y": 0, "width": 846, "height": 265})
        check("响应式", "README 846px 展示宽度：等比缩放到 846×264，无横向滚动",
              abs(r846["cover"]["w"] - 846) < 1 and abs(r846["cover"]["h"] - 264.375) < 1
              and r846["overflow"]["docSw"] == 846 and r846["overflow"]["iw"] == 846,
              {"cover": r846["cover"], "docSw": r846["overflow"]["docSw"], "iw": r846["overflow"]["iw"]})
        page.close()

        # ---------- 桌面 1440 / 移动端 390 ----------
        page = browser.new_page(viewport={"width": 1440, "height": 400}, device_scale_factor=1)
        page.goto(base + "?export=1", wait_until="load")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(100)
        r1440 = page.evaluate(SNAPSHOT_JS)
        page.screenshot(path=str(SCREENS / "viewport-desktop-1440.png"))
        check("响应式", "1440px 宽屏：1280px 封面水平居中，两侧为深色留白",
              abs(r1440["cover"]["x"] - 80) < 0.5 and abs(r1440["cover"]["w"] - 1280) < 0.1
              and r1440["overflow"]["docSw"] == 1440,
              {"coverX": r1440["cover"]["x"], "coverW": r1440["cover"]["w"], "docSw": r1440["overflow"]["docSw"]})
        page.close()

        page = browser.new_page(viewport={"width": 390, "height": 240}, device_scale_factor=2)
        page.goto(base + "?export=1", wait_until="load")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(100)
        m = page.evaluate(SNAPSHOT_JS)
        page.screenshot(path=str(SCREENS / "viewport-mobile-390.png"))
        check("响应式", "移动端 390px：封面等比缩放为 390×122，无横向滚动",
              abs(m["cover"]["w"] - 390) < 0.6 and abs(m["cover"]["h"] - 121.875) < 0.6
              and m["overflow"]["docSw"] == 390 and m["overflow"]["iw"] == 390,
              {"cover": m["cover"], "docSw": m["overflow"]["docSw"], "iw": m["overflow"]["iw"]})
        page.close()

        page = browser.new_page(viewport={"width": 390, "height": 260}, device_scale_factor=2)
        page.goto(base + "?export=1&size=social", wait_until="load")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(100)
        ms = page.evaluate(SNAPSHOT_JS)
        page.screenshot(path=str(SCREENS / "viewport-social-390.png"))
        check("响应式", "移动端社交预览 390px：缩放为 390×195，无横向滚动",
              abs(ms["cover"]["w"] - 390) < 0.6 and abs(ms["cover"]["h"] - 195) < 0.6
              and ms["overflow"]["docSw"] == 390 and ms["overflow"]["iw"] == 390,
              {"cover": ms["cover"], "docSw": ms["overflow"]["docSw"], "iw": ms["overflow"]["iw"]})
        page.close()

        browser.close()

# ============================================================
# 2. 导出 PNG
# ============================================================
PNG_SPECS = {
    "github-cover-pixel.png": (1280, 400, 1280, 400),
    "github-cover-pixel@2x.png": (2560, 800, 2560, 800),
    "github-social-preview-pixel.png": (1280, 640, 1280, 640),
    "github-social-preview-pixel@2x.png": (2560, 1280, 2560, 1280),
}
png_stats = {}
for name, (w, h, _, _) in PNG_SPECS.items():
    p = DIST / name
    if not p.exists():
        check("导出 PNG", f"{name} 存在", False, "missing")
        continue
    im = Image.open(p)
    im.load()
    cnt = Counter(im.convert("RGB").getdata())
    stat = {"size": list(im.size), "mode": im.mode, "bytes": p.stat().st_size, "colors": len(cnt)}
    png_stats[name] = stat
    check("导出 PNG", f"{name}：{w}×{h} RGB，体积 {stat['bytes'] / 1024:.1f}KB，{len(cnt)} 色",
          im.size == (w, h) and im.mode == "RGB" and 20_000 <= stat["bytes"] <= 200_000 and 100 <= len(cnt) <= 4096,
          stat)

# 像素任务板：透明 RGBA、纯像素色块（无半透明抗锯齿），1x/2x 尺寸成对
PROJECT_PNG_SPECS = {
    "projects-title.png": (1280, 104, 2560, 208),
    "project-salespilot.png": (1280, 156, 2560, 312),
    "project-self-evolving-agent.png": (1280, 156, 2560, 312),
    "project-reimburseguard-agent.png": (1280, 156, 2560, 312),
    "projects-more.png": (1280, 96, 2560, 192),
}
for name, (w, h, w2, h2) in PROJECT_PNG_SPECS.items():
    pair = [(name, w, h), (name.replace(".png", "@2x.png"), w2, h2)]
    for fname, ew, eh in pair:
        p = DIST / fname
        if not p.exists():
            check("像素任务板 PNG", f"{fname} 存在", False, "missing")
            continue
        im = Image.open(p); im.load()
        rgba = im.convert("RGBA")
        cnt = Counter(rgba.getdata())
        alpha = rgba.getchannel("A").getextrema()
        semi = sum(n for c, n in cnt.items() if 0 < c[3] < 255)
        transparent = sum(n for c, n in cnt.items() if c[3] == 0)
        stat = {"size": list(im.size), "mode": im.mode, "bytes": p.stat().st_size, "colors": len(cnt)}
        png_stats[fname] = stat
        check("像素任务板 PNG", f"{fname}：{ew}×{eh} RGBA 透明底、{len(cnt)} 色、{p.stat().st_size / 1024:.1f}KB、无半透明抗锯齿",
              im.size == (ew, eh) and im.mode == "RGBA" and len(cnt) <= 32 and p.stat().st_size <= 16_000
              and alpha == (0, 255) and semi == 0 and transparent > 0,
              {**stat, "alpha": list(alpha), "semi": semi, "transparent_pct": round(transparent / (ew * eh) * 100, 1)})

# @2x 文件应为 @1x 的两倍边长（4 倍像素面积）
if all(k in png_stats for k in ("github-cover-pixel.png", "github-cover-pixel@2x.png",
                                "github-social-preview-pixel.png", "github-social-preview-pixel@2x.png")):
    check("导出 PNG", "@2x 文件严格为 @1x 的两倍边长（高分屏导出正确）",
          all(png_stats[a]["size"][0] * 2 == png_stats[b]["size"][0] and png_stats[a]["size"][1] * 2 == png_stats[b]["size"][1]
              for a, b in [("github-cover-pixel.png", "github-cover-pixel@2x.png"),
                           ("github-social-preview-pixel.png", "github-social-preview-pixel@2x.png")]),
          {"header": [png_stats["github-cover-pixel.png"]["size"], png_stats["github-cover-pixel@2x.png"]["size"]],
           "social": [png_stats["github-social-preview-pixel.png"]["size"], png_stats["github-social-preview-pixel@2x.png"]["size"]]})
if all(name in png_stats and name.replace(".png", "@2x.png") in png_stats for name in PROJECT_PNG_SPECS):
    pairs = [(n, n.replace(".png", "@2x.png")) for n in PROJECT_PNG_SPECS]
    check("像素任务板 PNG", "五张 @2x 均严格为 @1x 的两倍边长",
          all(png_stats[a]["size"][0] * 2 == png_stats[b]["size"][0] and png_stats[a]["size"][1] * 2 == png_stats[b]["size"][1] for a, b in pairs),
          {a: [png_stats[a]["size"], png_stats[b]["size"]] for a, b in pairs})

# 关键配色覆盖：天空、屋顶、谷仓、羊皮纸、池水、草甸、描边、太阳
if "github-cover-pixel.png" in png_stats:
    cnt = Counter(Image.open(DIST / "github-cover-pixel.png").convert("RGB").getdata())
    palette_expect = {
        "天空蓝": ((59, 136, 196), 5000),
        "陶土屋顶": ((199, 90, 55), 1000),
        "谷仓红": ((179, 71, 53), 1000),
        "羊皮纸": ((247, 229, 183), 10000),
        "池塘蓝": ((63, 170, 190), 100),
        "墨色描边": ((42, 23, 15), 5000),
        "暖阳": ((255, 247, 214), 500),
        "暖光窗": ((255, 213, 115), 500),
        "中层草绿": ((108, 170, 82), 3000),
        "底部草甸": ((90, 152, 69), 20000),
        "木边主体": ((74, 44, 29), 10000),
        "木边上沿": ((134, 84, 53), 2400),
        "木边暗线": ((36, 21, 14), 2400),
    }
    cover = {k: cnt.get(rgb, 0) for k, (rgb, _) in palette_expect.items()}
    ok = all(cover[k] >= minimum for k, (_, minimum) in palette_expect.items())
    check("画面内容", "农场关键配色齐全：天空 / 屋顶 / 谷仓 / 羊皮纸 / 池塘 / 草地 / 暖窗 / 底部草甸 / 底部木边",
          ok, {"覆盖像素": cover, "最低要求": {k: v for k, (_, v) in palette_expect.items()}})
    # 采样：左上天空；简介牌中心；木边上方草甸；底部 12px 木边的上沿 / 主体 / 暗线
    im = Image.open(DIST / "github-cover-pixel.png").convert("RGB")
    sky_px = im.getpixel((10, 10))
    plaque_mode = Counter(im.crop((530, 140, 750, 190)).getdata()).most_common(1)[0][0]
    meadow_mode = Counter(im.crop((0, 360, 1280, 388)).getdata()).most_common(1)[0][0]
    trim_mode = Counter(im.crop((0, 388, 1280, 400)).getdata()).most_common(1)[0][0]
    trim_top_px = im.getpixel((640, 388))
    trim_bottom_px = im.getpixel((640, 399))
    samples = {"sky_topleft": sky_px, "plaque_center_mode": plaque_mode,
               "meadow_above_trim_mode": meadow_mode, "trim_top_px": trim_top_px,
               "trim_body_mode": trim_mode, "trim_bottom_px": trim_bottom_px}
    sky_ok = sky_px[2] > sky_px[0] + 80
    plaque_ok = plaque_mode[0] > 180 and plaque_mode[1] > 150 and plaque_mode[2] < plaque_mode[0] - 20
    meadow_ok = meadow_mode[1] > meadow_mode[0] + 40 and meadow_mode[1] > 100
    trim_ok = trim_top_px == (134, 84, 53) and trim_mode == (74, 44, 29) and trim_bottom_px == (36, 21, 14)
    check("画面内容", "采样核验：左上蓝天、简介牌暖羊皮纸、木边上方为草甸、最底 12px 为上亮 / 中棕 / 下暗的窄木边",
          sky_ok and plaque_ok and meadow_ok and trim_ok, samples)

# git-village 成图仍是动画
gif = ROOT / "village" / "village.gif"
if gif.exists():
    gim = Image.open(gif)
    n_frames = getattr(gim, "n_frames", 1)
    alpha = gim.convert("RGBA").getchannel("A").getextrema()
    check("像素小镇", "village/village.gif 为不透明完整场景（黄昏天空 / 海面帆船 / 底部状态条）、循环播放的多帧像素动画且 <1MB",
          gim.format == "GIF" and n_frames > 1 and gim.info.get("loop") == 0 and alpha[0] == 255 and alpha[1] == 255
          and gim.size == (768, 512) and gif.stat().st_size < 1024 * 1024,
          {"size": list(gim.size), "frames": n_frames, "bytes": gif.stat().st_size, "loop": gim.info.get("loop"), "alpha": list(alpha)})
else:
    check("像素小镇", "village/village.gif 存在", False, "missing")

# ============================================================
# 3. 输出 JSON 与验收报告
# ============================================================
total = len(checks)
passed = sum(1 for c in checks if c["pass"])
failed = [c for c in checks if not c["pass"]]
stamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")

result = {
    "project": "青山农场 · 像素风 GitHub 封面",
    "generated_at": stamp,
    "summary": {"total": total, "passed": passed, "failed": len(failed)},
    "png_stats": png_stats,
    "checks": checks,
}
(SCREENS / "audit-result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

groups: dict[str, list[dict]] = {}
for c in checks:
    groups.setdefault(c["group"], []).append(c)

lines = [
    "# 青山农场 · 像素封面验收报告",
    "",
    f"- 生成时间：{stamp}",
    f"- 验收结果：**{passed} / {total} 通过**" + ("，全部通过。" if not failed else f"，{len(failed)} 项失败。"),
    "- 运行方式：`bash render.sh && python3 audit.py`",
    "- 详细机器可读结果：`screens/audit-result.json`",
    "",
    "## 成品规格",
    "",
    "| 文件 | 尺寸 | 体积 | 颜色数 |",
    "|---|---|---:|---:|",
]
for name, st in png_stats.items():
    lines.append(f"| `dist/{name}` | {st['size'][0]} × {st['size'][1]} | {st['bytes'] / 1024:.1f} KB | {st['colors']} |")
lines += ["", "## 验收明细", ""]
for g, items in groups.items():
    ok_n = sum(1 for i in items if i["pass"])
    lines.append(f"### {g}（{ok_n}/{len(items)}）")
    lines.append("")
    for i in items:
        mark = "PASS" if i["pass"] else "FAIL"
        lines.append(f"- **{mark}** · {i['name']}")
    lines.append("")
if failed:
    lines += ["## 失败项", ""]
    for f in failed:
        lines.append(f"- {f['group']} · {f['name']}：`{json.dumps(f['observed'], ensure_ascii=False)}`")
    lines.append("")
lines += [
    "## 设计说明",
    "",
    "- 标题与简介牌是 HTML/CSS 文本层，字体随仓库本地分发；背景农场为 320×100（社交预览 320×160）Canvas 逐像素原创绘制并铺满整张封面，最底部由 12px 无字木边收口。",
    "- 标题与简介牌之间新增呼吸空隙：头图从 8px 放宽到 16px（社交预览从 12px 放宽到 20px）；松林、风车、筒仓、谷仓、大树、农舍、信箱与装饰风车、菜园、稻草人、机器人、家禽、池塘和细节小景统一包裹在同一 `ROW_DROP` 平移组内整体下沉 2 个像素格（1280 宽头图中为 8px），天空、云鸟、远山与丘陵保持原位。",
    "- 画面元素：暖阳、层叠远山、松林、农舍与烟囱、苹果树、长凳与橘猫、母鸡、邮箱、彩色风车、盆景、谷仓、筒仓、荷兰风车、菜园（向日葵、玉米、圆白菜、胡萝卜、南瓜、草莓、西瓜）、稻草人与蓝鸟、浇水的小机器人、池塘、荷叶、芦苇与小鸭、蝴蝶与小花。",
    "- 社交预览加长天空另加热气球、风筝、飞鸟与云朵；封面已移除底部 HUD 横条（GitHub / 签名 / View Projects 按钮），仅在底边保留一条 12px 高、无任何文字的棕色窄木边（2px 暖棕高光上沿 + 8px 木色主体 + 2px 深褐暗线，`div.trim` 空元素且 `aria-hidden`），其余农场草甸自然延伸到木边上方；HTML 保留响应式缩放。",
    "- 「最近在做的项目」改为像素任务板：`projects.html` 复用农场封面色板与两款本地像素字体，导出深木挂牌标题、三张可点击的羊皮纸任务卡（SalesPilot / self-evolving-agent / reimburseguard-agent，各配原创 16×16 图标：增长柱状图 / 头顶嫩芽的机器人 / 带对勾的盾牌）与金色「更多项目 → 我的仓库列表」按钮；透明 RGBA、0 圆角、全硬偏移阴影。",
    "- 主页最底部嵌入 `village/village.gif`：由 `raynbowy23/git-village` v0.1.0 按公开 GitHub 提交生成的不透明完整场景循环像素小镇（当前原图 768×512、288 帧，historic 历史设定 + `--background scene` 完整场景：黄昏天空、海面帆船、复古状态条）；README 通过 `width=\"100%\"` 铺满正文宽度显示（GitHub 移动端 `max-width:100%` 自动适配），工作流仍每日 00:20 UTC（北京 08:20）更新原始 GIF。",
    "- 签名保留「人生何处不青山」（去掉句号）；签名与像素小镇下方的十二行题注诗均为正常正文段落（14px，GitHub README 在不改用标题/粗体、不引入图片的前提下支持的原生最大常规字号）；题注诗为：穿过雾气昭昭的田野 / 分不清哪里是蓝 / 哪里是绿 / 现在是凌晨的四点四十四分 / 我在每个不动声色的早晨醒来 / “干涸的喉咙会要了我的命” / 越快驶离这钢铁古城 / 越感觉到工业化的痕迹在层层剥离出我的心 / 激进的不知疲倦的将在前方停下 / “一轮弯月在云雾中垂望” / 又见赤色的轮廓从天边升起 / 于 哈尔滨到北京的火车 羊圈子镇；不再显示旧宣传句与 git-village 来源链接。",
    "- 全部图像保留在 `dist/`，来源脚本为 `index.html`、`scene.js`、`content.js` 与 `render.sh`。",
    "",
]
(ROOT / "PIXEL-验收报告.md").write_text("\n".join(lines), encoding="utf-8")

print("\n" + "=" * 56)
print(f"验收结果：{passed}/{total} 通过" + (" ✅" if not failed else f" ❌ 失败 {len(failed)} 项"))
for f in failed:
    print(f"  - {f['group']} · {f['name']} -> {f['observed']}")
print("=" * 56)
sys.exit(0 if not failed else 1)
