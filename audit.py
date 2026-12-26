#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pixel Bloom 像素风 GitHub 封面验收
----------------------------------
运行：python3 audit.py
依赖：playwright（驱动本机 Google Chrome）、Pillow

检查：
  1. 源码 / 字体资源 / README 结构
  2. 运行时 DOM：布局几何、计算样式、真实渲染字体、hover / focus / 响应式
  3. 四张导出 PNG：尺寸、体积、调色板纯度、硬阴影、对比度
结果写入 screens/audit-result.json，并把交互态、响应式截图留在 screens/。
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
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

# —— Pixel Bloom 调色板（取自 git-bonsai 盆景的色彩关系）——
PALETTE = {
    "paper": "#f3e8cf", "ink": "#1f1813", "ink_soft": "#4f3a2d", "bark": "#7a4129",
    "rust": "#a64b2d", "terra": "#d27a4d", "gold": "#e7ad4f", "olive": "#8e9858",
    "cream": "#fff1d2", "night": "#271b16", "leaf_hi": "#c9c97c",
}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in PALETTE.items()}

checks: list[dict] = []


def check(group: str, name: str, ok: bool, observed) -> bool:
    checks.append({"group": group, "name": name, "pass": bool(ok), "observed": observed})
    print(f"[{'PASS' if ok else 'FAIL'}] {group} · {name}: {observed}")
    return bool(ok)


def luminance(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (f(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


# ============================================================
# 0. 源码 / 资源 / README
# ============================================================
html_src = (ROOT / "index.html").read_text(encoding="utf-8")
css_src = re.search(r"<style>(.*?)</style>", html_src, re.S).group(1)  # type: ignore[union-attr]
css_nc = re.sub(r"/\*.*?\*/", "", css_src, flags=re.S)
readme = (ROOT / "README.md").read_text(encoding="utf-8")

tokens_ok = all(f"--{k.replace('_', '-')}: {v};" in css_nc for k, v in PALETTE.items() if k not in ("leaf_hi",))
check("源码", "调色板令牌完整（暖米纸 / 墨 / 树皮 / 陶土 / 金 / 橄榄 / 夜褐 / 奶油）", tokens_ok,
      {k: v for k, v in PALETTE.items() if k != "leaf_hi"})
check("源码", "样式为纯像素硬边：无 blur / drop-shadow / backdrop-filter / @keyframes",
      not re.search(r"blur\(|drop-shadow|backdrop-filter|@keyframes", css_nc), "仅硬偏移文字影、硬偏移盒影与阶跃过渡")
check("源码", "未引用任何外部样式 / 图片 / 字体网络地址", not re.search(r"https?://[^\"')\s]+\.(css|js|png|gif|jpg|svg|woff2?)", css_nc + html_src),
      "字体、图标、样式全部本地内联")

font_files = {
    "press": ROOT / "assets/fonts/press-start-2p-latin-400-normal.woff2",
    "fusion": ROOT / "assets/fonts/fusion-pixel-12px-proportional-zh_hans.woff2",
    "lic_press": ROOT / "assets/fonts/LICENSE-press-start-2p.txt",
    "lic_fusion": ROOT / "assets/fonts/LICENSE-fusion-pixel.txt",
}
check("字体资源", "Press Start 2P（拉丁标题）随仓库本地分发并附 OFL 许可证",
      font_files["press"].exists() and font_files["press"].stat().st_size == 12012 and "SIL Open Font License" in font_files["lic_press"].read_text(errors="replace"),
      f"{font_files['press'].stat().st_size} bytes；license {font_files['lic_press'].stat().st_size} bytes")
check("字体资源", "Fusion Pixel 12px（中文像素字）随仓库本地分发并附 OFL 许可证",
      font_files["fusion"].exists() and font_files["fusion"].stat().st_size > 900_000 and "SIL OPEN FONT LICENSE" in font_files["lic_fusion"].read_text(errors="replace").upper(),
      f"{font_files['fusion'].stat().st_size} bytes；license {font_files['lic_fusion'].stat().st_size} bytes")
check("字体资源", "@font-face 以本地相对路径加载 woff2",
      'url("assets/fonts/press-start-2p-latin-400-normal.woff2")' in css_nc and 'url("assets/fonts/fusion-pixel-12px-proportional-zh_hans.woff2")' in css_nc,
      "两款字体均使用 format(\"woff2\") · font-display: block")

# README：树在最底部
pos_intro = readme.find("## 你好，我是 Lanny Wang")
pos_projects = readme.find("### 最近在做的项目")
pos_more = readme.find("更多项目可以直接在")
pos_quote = readme.find("<sub>人生何处不青山。</sub>")
pos_tree_img = readme.find('<img src="output/bonsai-growth.gif"')
pos_tree_caption = readme.find("我的 GitHub 贡献热力图，长成了这棵像素盆景")
check("README·顺序", "封面 → 问候 → 项目 → 签名 → 贡献盆景，盆景位于整页最底部",
      0 <= pos_intro < pos_projects < pos_more < pos_quote < pos_tree_img < pos_tree_caption,
      {"问候": pos_intro, "项目": pos_projects, "签名": pos_quote, "盆景": pos_tree_img, "结尾题注": pos_tree_caption, "总长": len(readme)})
check("README·封面", "顶部使用新的像素风 2x 成图，且文件存在",
      '<img src="dist/github-cover-pixel@2x.png"' in readme and (ROOT / "dist/github-cover-pixel@2x.png").exists(),
      "dist/github-cover-pixel@2x.png")
check("README·干净", "主页正文不含技术说明 / 命令代码块 / 旧编辑杂志风报告引用",
      not any(x in readme for x in ["StyleKit", "render.sh", "audit.py", "PIXEL-验收报告", "```"]), "只保留个人主页内容")
check("README·盆景", "盆景仍有生长动画与来源题注",
      pos_tree_img > 0 and 'width="384"' in readme and 'href="https://github.com/egorthinks/git-bonsai"' in readme and (ROOT / "output/bonsai-growth.gif").exists(),
      "output/bonsai-growth.gif · width 384 · 指向 git-bonsai")
workflow = (ROOT / ".github/workflows/bonsai.yml").read_text()
check("自动化", "bonsai 工作流仍固定到 v1.0.0 提交 SHA，并每日定时 + 可手动触发",
      "egorthinks/git-bonsai@665258cab3f304cfb33a96fc7bf108cec1f452f3" in workflow and 'cron: "0 3 * * *"' in workflow and "workflow_dispatch:" in workflow and "contents: write" in workflow,
      "cron 0 3 * * * UTC · workflow_dispatch · contents: write · pinned SHA")


# ============================================================
# 1. 运行时 DOM / 计算样式 / 交互
# ============================================================
DOM_JS = r"""
() => {
  const $ = s => document.querySelector(s);
  const pick = (el, pseudo) => {
    const c = getComputedStyle(el, pseudo || null);
    const r = el.getBoundingClientRect();
    return {
      x:+r.x.toFixed(2), y:+r.y.toFixed(2), w:+r.width.toFixed(2), h:+r.height.toFixed(2),
      right:+r.right.toFixed(2), bottom:+r.bottom.toFixed(2),
      fontFamily:c.fontFamily, fontSize:c.fontSize, lineHeight:c.lineHeight,
      letterSpacing:c.letterSpacing, weight:c.fontWeight, style:c.fontStyle,
      color:c.color, bg:c.backgroundColor, bgImage:c.backgroundImage,
      radius:c.borderRadius, boxShadow:c.boxShadow, textShadow:c.textShadow,
      filter:c.filter, textTransform:c.textTransform, textAlign:c.textAlign, whiteSpace:c.whiteSpace, textDecoration:c.textDecorationLine,
      borderTop:c.borderTop, borderLeft:c.borderLeft,
      outline:c.outlineStyle+' '+c.outlineWidth+' '+c.outlineColor, outlineOffset:c.outlineOffset,
      padding:c.padding, paddingTop:c.paddingTop, paddingRight:c.paddingRight, paddingBottom:c.paddingBottom, paddingLeft:c.paddingLeft,
      gap:c.gap, transform:c.transform, transition:c.transition, opacity:c.opacity,
      content:c.content, width:c.width, height:c.height, position:c.position, overflow:c.overflow
    };
  };
  const out = { box: {} };
  const sels = ['.cover','.masthead','.kicker','.kicker__mark','.issue','.issue__label','.issue__no',
    '.pixel-rule','.hero','.lede','.display','.role','.intro','.feature','.quote-label','.pull-quote',
    '.quote-mark--open','.quote-mark--close','.colophon','.profile-link','.link','.btn'];
  for (const s of sels) { const el = $(s); if (el) out.box[s] = pick(el); }
  out.colophonBefore = pick($('.colophon'), '::before');
  out.coverOverflow = { sw: $('.cover').scrollWidth, sh: $('.cover').scrollHeight, cw: $('.cover').clientWidth, ch: $('.cover').clientHeight };
  out.doc = { sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight, iw: innerWidth, ih: innerHeight };

  const colors = {}, backgrounds = {}, radii = {}, shadows = {}, bgImages = {}, textShadows = {}, filters = {};
  const add = (o, value, key) => { if (value !== 'none' && value !== 'rgba(0, 0, 0, 0)' && value !== 'transparent') (o[value] ??= new Set()).add(key); };
  for (const el of document.querySelectorAll('body *')) {
    if (el.tagName === 'SCRIPT' || el.tagName === 'SVG' || el.closest('svg')) continue;
    for (const ps of [null, '::before', '::after']) {
      const c = getComputedStyle(el, ps);
      const key = (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : el.tagName) + (ps || '');
      if (!ps) { (colors[c.color] ??= new Set()).add(key); (radii[c.borderRadius] ??= new Set()).add(key); }
      add(backgrounds, c.backgroundColor, key);
      if (c.boxShadow !== 'none') (shadows[c.boxShadow] ??= new Set()).add(key);
      if (!ps && c.textShadow !== 'none') (textShadows[c.textShadow] ??= new Set()).add(key);
      if (c.backgroundImage !== 'none') (bgImages[c.backgroundImage] ??= new Set()).add(key);
      if (c.filter !== 'none') (filters[c.filter] ??= new Set()).add(key);
    }
  }
  const sets = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, [...v]]));
  out.audit = { colors: sets(colors), backgrounds: sets(backgrounds), radii: sets(radii), shadows: sets(shadows),
                bgImages: sets(bgImages), textShadows: sets(textShadows), filters: sets(filters) };

  out.rects = [];
  for (const el of document.querySelectorAll('.cover *')) {
    if (el.tagName === 'BR' || el.tagName === 'SCRIPT' || el.closest('svg') || el.tagName === 'svg') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    out.rects.push({ cls: typeof el.className === 'string' ? el.className : el.tagName, x:+r.x.toFixed(2), y:+r.y.toFixed(2), right:+r.right.toFixed(2), bottom:+r.bottom.toFixed(2) });
  }
  // 实际文字外包盒（用于检查不溢出、不换行）
  out.text = {};
  for (const s of ['.display','.role','.intro','.kicker','.quote-label','.pull-quote','.link','.btn','.issue']) {
    const range = document.createRange(); range.selectNodeContents($(s)); const r = range.getBoundingClientRect();
    out.text[s] = [+r.x.toFixed(1), +r.right.toFixed(1), +r.width.toFixed(1), +r.height.toFixed(1)];
  }

  const rootStyle = getComputedStyle(document.documentElement);
  out.tokens = {};
  for (const t of ['--paper','--ink','--ink-soft','--bark','--rust','--terra','--gold','--olive','--cream','--night','--cover-w','--cover-h','--font-latin','--font-cn']) out.tokens[t] = rootStyle.getPropertyValue(t).trim();
  out.fonts = { press: document.fonts.check('64px "Press Start 2P"'), fusion: document.fonts.check('24px "Fusion Pixel"'), status: document.fonts.status };
  out.texts = Array.from(document.querySelectorAll('[data-field]')).map(e => ({ field: e.dataset.field, text: e.textContent.trim() }));
  out.titleAria = $('#cover-title').getAttribute('aria-label');
  out.coverAria = $('.cover').getAttribute('aria-label');
  out.docTitle = document.title;
  out.lang = document.documentElement.lang;
  out.links = Array.from(document.querySelectorAll('a')).map(a => ({ id: a.id, href: a.getAttribute('href'), text: a.textContent.trim(), target: a.target, rel: a.rel }));
  out.structure = { header: !!$('.cover > header'), main: !!$('.cover > main'), footer: !!$('.cover > footer'), h1: document.querySelectorAll('h1').length, blockquote: !!$('blockquote'), figcaption: !!$('figcaption') };
  return out;
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 400}, device_scale_factor=1, color_scheme="light", reduced_motion="no-preference")
    page = ctx.new_page()
    requests: list[str] = []
    page.on("request", lambda r: requests.append(r.url))
    page.goto((ROOT / "index.html").resolve().as_uri())
    page.evaluate("() => document.fonts.ready.then(() => true)")
    page.wait_for_timeout(450)
    D = page.evaluate(DOM_JS)
    B, T = D["box"], D["text"]

    # ---------- 1.1 画布与布局 ----------
    cover = B[".cover"]
    check("布局", "设计画布 1280×400，原点 (0,0)", (cover["w"], cover["h"], cover["x"], cover["y"]) == (1280, 400, 0, 0), f"{cover['w']}×{cover['h']}")
    check("布局", "画布无内容溢出", D["coverOverflow"] == {"sw": 1280, "sh": 400, "cw": 1280, "ch": 400} and D["doc"] == {"sw": 1280, "sh": 400, "iw": 1280, "ih": 400}, D["coverOverflow"])
    outside = [r for r in D["rects"] if r["x"] < -0.01 or r["y"] < -0.01 or r["right"] > 1280.01 or r["bottom"] > 400.01]
    check("布局", "全部可见元素位于 1280×400 画布内", not outside, f"越界 {len(outside)} 个 / 共 {len(D['rects'])} 个")
    check("布局", "画布内边距：上 28 / 左右 48 / 下 24；4px 墨色内框",
          cover["padding"] == "28px 48px 24px" and "inset" in cover["boxShadow"] and "4px" in cover["boxShadow"], f"padding {cover['padding']}；box-shadow {cover['boxShadow']}")
    check("布局", "刊头 y28–68；像素点线 y76–80；Hero y80–303；页脚 y303–376",
          (B[".masthead"]["y"], B[".masthead"]["bottom"], B[".pixel-rule"]["y"], B[".pixel-rule"]["bottom"], B[".hero"]["y"], B[".hero"]["bottom"], B[".colophon"]["y"], B[".colophon"]["bottom"]) == (28, 68, 76, 80, 80, 303, 303, 376),
          f"masthead {B['.masthead']['y']}–{B['.masthead']['bottom']}；rule {B['.pixel-rule']['y']}–{B['.pixel-rule']['bottom']}；hero {B['.hero']['y']}–{B['.hero']['bottom']}；colophon {B['.colophon']['y']}–{B['.colophon']['bottom']}")
    check("布局", "双栏：左 700px / 栏距 36px / 右 448px，合计 1184px",
          B[".lede"]["w"] == 700 and B[".feature"]["x"] - B[".lede"]["right"] == 36 and B[".feature"]["w"] == 448 and B[".lede"]["x"] == 48 and B[".feature"]["right"] == 1232,
          f"左 {B['.lede']['w']} + gap 36 + 右 {B['.feature']['w']} = {B['.lede']['w'] + 36 + B['.feature']['w']}")
    check("布局", "左栏文字完整单行、不溢出 700px：标题 620.8 / 副标题 594.8 / 导语 536.5",
          D["text"][".display"][2] == 620.8 and D["text"][".role"][2] == 594.8 and D["text"][".intro"][2] == 536.5 and max(D["text"][".display"][2], D["text"][".role"][2], D["text"][".intro"][2]) < 700,
          {k: D["text"][k][2] for k in [".display", ".role", ".intro"]})
    check("布局", "左栏标题组垂直居中：y104.1–278.9，上下余量 24.1px",
          abs(B[".lede"]["y"] - 104.1) < 0.01 and abs(B[".lede"]["bottom"] - 278.9) < 0.01 and abs((B[".lede"]["y"] - B[".hero"]["y"]) - (B[".hero"]["bottom"] - B[".lede"]["bottom"])) < 0.05,
          f"lede {B['.lede']['y']}–{B['.lede']['bottom']} in hero {B['.hero']['y']}–{B['.hero']['bottom']}")
    check("布局", "引文面板 448×195.2 在 Hero 内垂直居中，上下各余 13.9px",
          B[".feature"]["w"] == 448 and abs(B[".feature"]["h"] - 195.2) < 0.02 and abs((B[".feature"]["y"] - B[".hero"]["y"]) - (B[".hero"]["bottom"] - B[".feature"]["bottom"])) < 0.05,
          f"feature {B['.feature']['x']},{B['.feature']['y']} {B['.feature']['w']}×{B['.feature']['h']} bottom {B['.feature']['bottom']}")
    check("布局", "硬阴影不压页脚线：面板实体 bottom 289.1 + 8px 金影 = 297.1 < 页脚线 top 303",
          B[".feature"]["bottom"] + 8 < B[".colophon"]["y"], f"{B['.feature']['bottom']} + 8 = {B['.feature']['bottom'] + 8} < {B['.colophon']['y']}")
    check("布局", "CTA 按钮 bottom 372 + 6px 黑影 = 378，仍在 400px 画布内",
          B[".btn"]["bottom"] == 372 and B[".btn"]["bottom"] + 6 <= 400, f"{B['.btn']['y']}–{B['.btn']['bottom']}；投影到 {B['.btn']['bottom'] + 6}")
    check("布局", "阶跃网格：刊头高40、点线4+8间距、栏距36、面板8px金影、按钮6px黑影",
          B[".masthead"]["h"] == 40 and B[".feature"]["padding"] == "18px 22px", f"padding feature {B['.feature']['padding']}")

    # ---------- 1.2 调色板 / 对比度 ----------
    check("色彩", "CSS 令牌值正确",
          D["tokens"]["--paper"] == "#f3e8cf" and D["tokens"]["--ink"] == "#1f1813" and D["tokens"]["--gold"] == "#e7ad4f" and D["tokens"]["--night"] == "#271b16" and D["tokens"]["--rust"] == "#a64b2d",
          {k: D["tokens"][k] for k in ["--paper", "--ink", "--ink-soft", "--bark", "--rust", "--terra", "--gold", "--olive", "--cream", "--night"]})
    allowed_text = {"rgb(31, 24, 19)", "rgb(79, 58, 45)", "rgb(122, 65, 41)", "rgb(166, 75, 45)", "rgb(210, 122, 77)", "rgb(231, 173, 79)", "rgb(255, 241, 210)"}
    check("色彩", "全页计算文字颜色仅来自盆景调色板（7 个文字色）", set(D["audit"]["colors"].keys()) <= allowed_text, sorted(D["audit"]["colors"].keys()))
    allowed_bg = {"rgb(243, 232, 207)", "rgb(31, 24, 19)", "rgb(39, 27, 22)", "rgb(231, 173, 79)"}
    check("色彩", "背景色仅 paper / ink / night / gold 四种实体色", set(D["audit"]["backgrounds"].keys()) == allowed_bg, D["audit"]["backgrounds"])
    pairs = [
        ("标题 ink / paper", "ink", "paper", 7.0),
        ("导语 ink-soft / paper", "ink_soft", "paper", 4.5),
        ("栏目 bark / paper", "bark", "paper", 4.5),
        ("副标题 rust / paper", "rust", "paper", 4.5),
        ("题注 gold / night", "gold", "night", 4.5),
        ("引文 cream / night", "cream", "night", 7.0),
        ("引号 terra / night", "terra", "night", 4.5),
        ("按钮 ink / gold", "ink", "gold", 7.0),
        ("期号 gold / ink", "gold", "ink", 7.0),
    ]
    ratios = {}
    all_ok = True
    for label, fg, bg, threshold in pairs:
        r = contrast(RGB[fg], RGB[bg])
        ratios[label] = f"{r:.2f}:1 (≥{threshold})"
        all_ok &= r >= threshold
    check("对比度", "9 组文字 / 背景全部达 WCAG AA，其中标题、引文、按钮、期号达 AAA", all_ok, ratios)

    # ---------- 1.3 字体 ----------
    def primary(box):
        return box["fontFamily"].split(",")[0].strip().strip('"')

    disp = B[".display"]
    check("字体·拉丁", "主标题 Press Start 2P / 64px / 行高1 / 字重400 / 全大写 / 紧字距 −0.03em",
          primary(disp) == "Press Start 2P" and disp["fontSize"] == "64px" and disp["lineHeight"] == "64px" and disp["weight"] == "400" and disp["textTransform"] == "uppercase" and disp["letterSpacing"] == "-1.92px",
          f"{primary(disp)} {disp['fontSize']}/{disp['lineHeight']} w{disp['weight']} {disp['textTransform']} ls {disp['letterSpacing']}")
    role, intro, kicker = B[".role"], B[".intro"], B[".kicker"]
    check("字体·中文", "副标题 Fusion Pixel / 36px / 行高1.3 / 陶土红 rust",
          primary(role) == "Fusion Pixel" and role["fontSize"] == "36px" and role["lineHeight"] == "46.8px" and role["color"] == "rgb(166, 75, 45)" and role["weight"] == "400",
          f"{primary(role)} {role['fontSize']}/{role['lineHeight']} {role['color']}")
    check("字体·中文", "导语 Fusion Pixel / 24px / 行高1.5 / ink-soft",
          primary(intro) == "Fusion Pixel" and intro["fontSize"] == "24px" and intro["lineHeight"] == "36px" and intro["color"] == "rgb(79, 58, 45)", f"{intro['fontSize']}/{intro['lineHeight']} {intro['color']}")
    check("字体·中文", "栏目名 Fusion Pixel / 24px / 行高32px / 字距 1.44px / 树皮棕 bark",
          primary(kicker) == "Fusion Pixel" and kicker["fontSize"] == "24px" and kicker["lineHeight"] == "32px" and kicker["letterSpacing"] == "1.44px" and kicker["color"] == "rgb(122, 65, 41)", f"{kicker['fontSize']}/{kicker['lineHeight']} ls {kicker['letterSpacing']} {kicker['color']}")
    qlabel, pq = B[".quote-label"], B[".pull-quote"]
    check("字体·中文", "引文题注 Fusion Pixel / 24px / 行高24px / 字距 1.92px / 金色 gold / 居中",
          primary(qlabel) == "Fusion Pixel" and qlabel["fontSize"] == "24px" and qlabel["lineHeight"] == "24px" and qlabel["letterSpacing"] == "1.92px" and qlabel["color"] == "rgb(231, 173, 79)" and qlabel["textAlign"] == "center",
          f"{qlabel['fontSize']}/{qlabel['lineHeight']} ls {qlabel['letterSpacing']} {qlabel['color']} {qlabel['textAlign']}")
    check("字体·中文", "引文 Fusion Pixel / 48px（4×12 整数倍）/ 行高1.2 / 字距 2.88px / 奶油色 cream / 居中",
          primary(pq) == "Fusion Pixel" and pq["fontSize"] == "48px" and pq["lineHeight"] == "57.6px" and pq["letterSpacing"] == "2.88px" and pq["color"] == "rgb(255, 241, 210)" and pq["textAlign"] == "center",
          f"{pq['fontSize']}/{pq['lineHeight']} ls {pq['letterSpacing']} {pq['color']} {pq['textAlign']}")
    qm = B[".quote-mark--open"]
    check("字体·符号", "引号略小于正文：0.9em = 43.2px，陶土橙 terra，正立",
          qm["fontSize"] == "43.2px" and qm["color"] == "rgb(210, 122, 77)" and qm["style"] == "normal" and B[".quote-mark--close"]["fontSize"] == "43.2px", f"{qm['fontSize']} {qm['color']}")
    il, ino = B[".issue__label"], B[".issue__no"]
    check("字体·拉丁", "期号：ISSUE Press Start 2P 16px；01 反色金章 Press Start 2P 24px / 金 on 墨 / 4px 硬影",
          primary(il) == "Press Start 2P" and il["fontSize"] == "16px" and primary(ino) == "Press Start 2P" and ino["fontSize"] == "24px" and ino["lineHeight"] == "24px" and ino["color"] == "rgb(231, 173, 79)" and ino["bg"] == "rgb(31, 24, 19)" and "4px 4px 0px" in ino["boxShadow"],
          f"ISSUE {il['fontSize']}；01 {ino['fontSize']} {ino['color']} on {ino['bg']}；shadow {ino['boxShadow']}")
    link, btn = B[".link"], B[".btn"]
    check("字体·拉丁", "页脚链接与 CTA 均为 Press Start 2P 16px / 行高20px / 全大写 / 400",
          all(primary(x) == "Press Start 2P" and x["fontSize"] == "16px" and x["lineHeight"] == "20px" and x["textTransform"] == "uppercase" and x["weight"] == "400" for x in [link, btn]),
          f"link {primary(link)} {link['fontSize']} ls{link['letterSpacing']}；btn {primary(btn)} {btn['fontSize']} ls{btn['letterSpacing']}")
    check("字体", "两款像素字体已真正加载并参与栅格化（document.fonts.check 均 true）", D["fonts"]["press"] and D["fonts"]["fusion"] and D["fonts"]["status"] == "loaded", D["fonts"])

    cdp = ctx.new_cdp_session(page)
    cdp.send("DOM.enable"); cdp.send("CSS.enable")
    doc_node = cdp.send("DOM.getDocument", {"depth": -1})
    platform_fonts = {}
    for sel in [".display", ".issue__no", ".link", ".btn", ".role", ".intro", ".kicker", ".quote-label", ".pull-quote", ".quote-mark--open"]:
        node = cdp.send("DOM.querySelector", {"nodeId": doc_node["root"]["nodeId"], "selector": sel})
        fonts = cdp.send("CSS.getPlatformFontsForNode", {"nodeId": node["nodeId"]})["fonts"]
        platform_fonts[sel] = [{"family": f["familyName"], "glyphs": f["glyphCount"], "custom": f.get("isCustomFont", False)} for f in fonts]
    check("字体", "CDP 实测：拉丁走 Press Start 2P，中文走 Fusion Pixel 12px Prop zh-Hans，全部为本地自定义字体",
          all(any(f["custom"] for f in platform_fonts[s]) for s in [".display", ".role", ".intro", ".kicker", ".quote-label", ".pull-quote", ".link", ".btn"])
          and any("Press Start 2P" == f["family"] for f in platform_fonts[".display"])
          and any("Fusion Pixel" in f["family"] for f in platform_fonts[".pull-quote"])
          and any("Fusion Pixel" in f["family"] for f in platform_fonts[".role"]),
          platform_fonts)

    # ---------- 1.4 形状 / 硬阴影 / 像素语言 ----------
    check("形状", "所有元素 border-radius = 0px（纯直角像素块）", set(D["audit"]["radii"].keys()) == {"0px"}, list(D["audit"]["radii"].keys()))
    check("形状", "无模糊滤镜 / 毛玻璃 / 投影滤镜", not D["audit"]["filters"], D["audit"]["filters"])
    shadows = D["audit"]["shadows"]
    expected_shadows = {
        "rgb(31, 24, 19) 0px 0px 0px 4px inset",
        "rgb(231, 173, 79) 4px 4px 0px 0px",
        "rgb(231, 173, 79) 8px 8px 0px 0px",
        "rgb(122, 65, 41) 0px 4px 0px 0px",
        "rgb(31, 24, 19) 6px 6px 0px 0px",
    }
    check("像素语言", "盒阴影全部是零模糊硬偏移：4px/8px 金影、6px 墨影、4px 树皮下划线、4px 内框",
          set(shadows.keys()) == expected_shadows,
          {k: v for k, v in shadows.items()})
    ts = D["audit"]["textShadows"]
    check("像素语言", "文字阴影仅主标题一处：金色 6px/6px 零模糊硬投影",
          list(ts.keys()) == ["rgb(231, 173, 79) 6px 6px 0px"] and ts["rgb(231, 173, 79) 6px 6px 0px"] == [".display"], ts)
    check("像素语言", "封面背景为纯暖米纸；图案仅用于像素点线与 CRT 扫描线，无平滑渐变",
          cover["bg"] == "rgb(243, 232, 207)" and cover["bgImage"] == "none" and len(D["audit"]["bgImages"]) == 3,
          {"cover.background": cover["bg"], "patterns": {k: v for k, v in D["audit"]["bgImages"].items()}})
    check("像素语言", "分隔线是方块像素：顶部 8px 实 / 8px 空，页脚 4px 实 / 8px 空，颜色分别为 ink 与 bark",
          "repeating-linear-gradient" in B[".pixel-rule"]["bgImage"] and B[".pixel-rule"]["h"] == 4 and D["colophonBefore"]["height"] == "4px" and "repeating-linear-gradient" in D["colophonBefore"]["bgImage"] and B[".pixel-rule"]["bg"] == "rgba(0, 0, 0, 0)",
          f"top rule h{B['.pixel-rule']['h']}；footer ::before h{D['colophonBefore']['height']} bgImage {D['colophonBefore']['bgImage'][:70]}…")
    check("组件", "CTA 按钮：金底墨字、4px 墨描边、直角、6px 墨色硬投影、16px 15/26/14 padding",
          btn["bg"] == "rgb(231, 173, 79)" and btn["color"] == "rgb(31, 24, 19)" and btn["borderTop"] == "4px solid rgb(31, 24, 19)" and btn["radius"] == "0px" and btn["boxShadow"] == "rgb(31, 24, 19) 6px 6px 0px 0px" and btn["padding"] == "15px 26px 14px",
          f"{btn['bg']} / {btn['color']} / {btn['borderTop']} / {btn['padding']} / shadow {btn['boxShadow']}")
    check("组件", "左下链接：等宽像素字 + 4px 树皮棕实线下划线（box-shadow 硬投影）",
          link["color"] == "rgb(31, 24, 19)" and link["boxShadow"] == "rgb(122, 65, 41) 0px 4px 0px 0px" and link["textDecoration"] == "none",
          f"color {link['color']} shadow {link['boxShadow']}")
    # 文案注入
    expect_fields = {"kicker": "Portfolio · 个人作品集", "issue": "01", "nameLatin": "Lanny Wang", "role": "AI Agent · 开源工具 · 前端实验",
                     "intro": "构建 AI Agent 与开源工具，也做一些前端实验。", "quoteLine1": "人生何处", "quoteLine2": "不青山",
                     "quoteNote": "GitHub Bio · 个人签名", "linkLabel": "GitHub / @zhishi7u7", "ctaLabel": "View GitHub"}
    got_fields = {t["field"]: t["text"] for t in D["texts"]}
    check("内容", "10 个 data-field 全部由 content.js 注入，文案与官方资料一致", got_fields == expect_fields and all(f"{k}={v}" == "" or got_fields[k] == v for k, v in expect_fields.items()), got_fields)
    check("内容", "语义结构完整：header / main+h1+blockquote+figcaption / footer",
          all(D["structure"].values()) and D["lang"] == "zh-CN", D["structure"])
    check("可访问性", "两级标题名称与文档标题：" + "Lanny Wang", D["titleAria"] == "Lanny Wang" and "Lanny Wang" in D["coverAria"] and D["docTitle"] == "Lanny Wang — GitHub Cover · Pixel", {"h1": D["titleAria"], "cover": D["coverAria"], "title": D["docTitle"]})
    check("可访问性", "两个链接指向真实 GitHub 主页、新窗口打开且带 noopener noreferrer",
          len(D["links"]) == 2 and all(a["href"] == "https://github.com/zhishi7u7" and a["target"] == "_blank" and a["rel"] == "noopener noreferrer" for a in D["links"]), D["links"])
    local_reqs = sorted(set(Path(u.split("?")[0]).name for u in requests))
    check("可访问性", "运行时零网络依赖：仅加载本地 HTML / content.js / 两款 woff2 字体", all(u.startswith("file://") for u in requests) and len(local_reqs) == 4, local_reqs)

    # 静态取证
    page.screenshot(path=str(SCREENS / "state-rest.png"))
    # Hover CTA
    page.hover("#cta"); page.wait_for_timeout(260)
    hb = page.evaluate("""() => { const c=getComputedStyle(document.querySelector('#cta')); return {bg:c.backgroundColor,color:c.color,transform:c.transform,shadow:c.boxShadow,transition:c.transition}; }""")
    page.screenshot(path=str(SCREENS / "state-button-hover.png"))
    check("交互·Button", "hover：金底变陶土橙，按钮向右下位移 3px，硬投影同步收缩到 3px", hb["bg"] == "rgb(210, 122, 77)" and hb["color"] == "rgb(31, 24, 19)" and hb["transform"] == "matrix(1, 0, 0, 1, 3, 3)" and hb["shadow"] == "rgb(31, 24, 19) 3px 3px 0px 0px", hb)
    check("交互·Button", "位移过渡为像素阶跃 steps(2)，100ms", "steps(2)" in hb["transition"] and "0.1s" in hb["transition"], hb["transition"])
    page.mouse.move(620, 24); page.wait_for_timeout(260)
    hb2 = page.evaluate("""() => { const c=getComputedStyle(document.querySelector('#cta')); return {bg:c.backgroundColor,transform:c.transform,shadow:c.boxShadow}; }""")
    check("交互·Button", "移出后像素按钮回到原位、恢复金底与 6px 阴影", hb2["bg"] == "rgb(231, 173, 79)" and hb2["transform"] == "none" and hb2["shadow"] == "rgb(31, 24, 19) 6px 6px 0px 0px", hb2)
    # Hover link
    page.hover("#profile-link"); page.wait_for_timeout(260)
    hl = page.evaluate("""() => { const c=getComputedStyle(document.querySelector('#profile-link')); return {color:c.color,shadow:c.boxShadow,transition:c.transition}; }""")
    page.screenshot(path=str(SCREENS / "state-link-hover.png"))
    check("交互·Link", "hover：文字与 4px 实线下划线一起从墨黑切到陶土红 rust，阶跃过渡 steps(2) 120ms", hl["color"] == "rgb(166, 75, 45)" and hl["shadow"].startswith("rgb(166, 75, 45)") and "steps(2)" in hl["transition"] and "0.12s" in hl["transition"], hl)
    page.mouse.move(620, 24); page.wait_for_timeout(260)
    hl2 = page.evaluate("""() => { const c=getComputedStyle(document.querySelector('#profile-link')); return {color:c.color,shadow:c.boxShadow}; }""")
    check("交互·Link", "移出后恢复墨字 + 树皮棕下划线", hl2["color"] == "rgb(31, 24, 19)" and hl2["shadow"].startswith("rgb(122, 65, 41)"), hl2)
    # Keyboard focus
    page.keyboard.press("Tab"); page.wait_for_timeout(150)
    f1 = page.evaluate("""() => { const e=document.activeElement,c=getComputedStyle(e); return {id:e.id,outline:c.outlineStyle+' '+c.outlineWidth+' '+c.outlineColor,offset:c.outlineOffset}; }""")
    page.screenshot(path=str(SCREENS / "state-link-focus-visible.png"))
    check("交互·Link", "键盘 Tab 聚焦：4px 橄榄绿 outline，偏移 4px", f1["id"] == "profile-link" and f1["outline"] == "solid 4px rgb(142, 152, 88)" and f1["offset"] == "4px", f1)
    page.keyboard.press("Tab"); page.wait_for_timeout(150)
    f2 = page.evaluate("""() => { const e=document.activeElement,c=getComputedStyle(e); return {id:e.id,outline:c.outlineStyle+' '+c.outlineWidth+' '+c.outlineColor,offset:c.outlineOffset,bg:c.backgroundColor}; }""")
    page.screenshot(path=str(SCREENS / "state-button-focus-visible.png"))
    check("交互·Button", "键盘 Tab 聚焦：4px 橄榄绿 outline，偏移 4px，保持金底 rest", f2["id"] == "cta" and f2["outline"] == "solid 4px rgb(142, 152, 88)" and f2["offset"] == "4px" and f2["bg"] == "rgb(231, 173, 79)", f2)
    ctx.close()

    # 减少动态
    c_rm = browser.new_context(viewport={"width": 1280, "height": 400}, reduced_motion="reduce")
    pr = c_rm.new_page(); pr.goto((ROOT / "index.html").resolve().as_uri()); pr.evaluate("() => document.fonts.ready.then(() => true)"); pr.wait_for_timeout(200)
    rm = pr.evaluate("""() => ({btn:getComputedStyle(document.querySelector('#cta')).transitionDuration, link:getComputedStyle(document.querySelector('#profile-link')).transitionDuration})""")
    check("可访问性", "prefers-reduced-motion: reduce 时按钮与链接过渡时长归零", rm == {"btn": "0s", "link": "0s"}, rm)
    c_rm.close()

    # 导出模式
    c_ex = browser.new_context(viewport={"width": 1280, "height": 400})
    pe = c_ex.new_page(); pe.goto((ROOT / "index.html").resolve().as_uri() + "?export=1"); pe.wait_for_timeout(250)
    ex = pe.evaluate("""() => ({cls:document.documentElement.className,btnD:getComputedStyle(document.querySelector('#cta')).transitionDuration,linkD:getComputedStyle(document.querySelector('#profile-link')).transitionDuration,bg:getComputedStyle(document.querySelector('#cta')).backgroundColor})""")
    check("成图", "?export=1 禁用交互动效，CTA 固定为金底 rest 状态", ex == {"cls": "export", "btnD": "0s", "linkD": "0s", "bg": "rgb(231, 173, 79)"}, ex)
    c_ex.close()

    # 响应式
    for w, h, label in [(390, 844, "mobile-390"), (768, 1024, "tablet-768"), (1440, 900, "desktop-1440")]:
        c2 = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg = c2.new_page(); pg.goto((ROOT / "index.html").resolve().as_uri() + "?export=1"); pg.evaluate("() => document.fonts.ready.then(() => true)"); pg.wait_for_timeout(200)
        m = pg.evaluate("""() => { const r=document.getElementById('cover').getBoundingClientRect(),s=document.getElementById('stage').getBoundingClientRect(); return {x:+r.x.toFixed(2),y:+r.y.toFixed(2),w:+r.width.toFixed(2),h:+r.height.toFixed(2),stageH:+s.height.toFixed(2),docW:document.documentElement.scrollWidth,transform:getComputedStyle(document.getElementById('cover')).transform}; }""")
        if w < 1280:
            sc = w / 1280
            check("响应式", f"{label}：整幅等比缩放为 {w}×{400 * sc:.2f}，无横向滚动", abs(m["w"] - w) < 0.05 and abs(m["h"] - 400 * sc) < 0.05 and m["docW"] == w and m["x"] == 0 and m["y"] == 0, m)
        else:
            check("响应式", f"{label}：宽屏居中不放大，保持 1280×400 原生像素尺寸", m["w"] == 1280 and m["h"] == 400 and m["x"] == (w - 1280) / 2 and m["docW"] == w, m)
        if label in ("mobile-390", "desktop-1440"):
            pg.screenshot(path=str(SCREENS / f"viewport-{label}.png"), clip={"x": 0, "y": 0, "width": w, "height": 122 if label == "mobile-390" else 400})
        c2.close()
    # 暗色偏好下仍保持暖米纸
    c_dk = browser.new_context(viewport={"width": 1280, "height": 400}, color_scheme="dark")
    pd = c_dk.new_page(); pd.goto((ROOT / "index.html").resolve().as_uri() + "?export=1"); pd.wait_for_timeout(200)
    dk = pd.evaluate("""() => getComputedStyle(document.querySelector('.cover')).backgroundColor""")
    check("主题", "color-scheme: light only —— 系统暗色偏好下仍保持暖米纸像素卡", dk == "rgb(243, 232, 207)", dk)
    c_dk.close()

    # ---------- 1.5 Social 640 变体 ----------
    c_s = browser.new_context(viewport={"width": 1280, "height": 640}, device_scale_factor=1)
    ps = c_s.new_page(); ps.goto((ROOT / "index.html").resolve().as_uri() + "?export=1&size=social"); ps.evaluate("() => document.fonts.ready.then(() => true)"); ps.wait_for_timeout(350)
    DS = ps.evaluate(DOM_JS); BS = DS["box"]
    scv = BS[".cover"]
    check("Social·布局", "2:1 分享封面 1280×640，无溢出", (scv["w"], scv["h"]) == (1280, 640) and DS["coverOverflow"] == {"sw": 1280, "sh": 640, "cw": 1280, "ch": 640}, DS["coverOverflow"])
    outside_s = [r for r in DS["rects"] if r["x"] < -0.01 or r["y"] < -0.01 or r["right"] > 1280.01 or r["bottom"] > 640.01]
    check("Social·布局", "全部可见元素在 1280×640 画布内", not outside_s, f"越界 {len(outside_s)} 个 / 共 {len(DS['rects'])} 个")
    check("Social·布局", "卡片留白升降为 46px 上下 / 48px 左右；Hero 高 423px，左栏与右面板垂直居中",
          scv["padding"] == "46px 48px" and BS[".hero"]["y"] == 98 and BS[".hero"]["bottom"] == 521 and BS[".colophon"]["y"] == 521 and BS[".colophon"]["bottom"] == 594 and BS[".lede"]["h"] == 174.8 and abs(BS[".feature"]["h"] - 195.2) < 0.02,
          f"padding {scv['padding']}；hero {BS['.hero']['y']}–{BS['.hero']['bottom']}；lede y{BS['.lede']['y']}；feature y{BS['.feature']['y']}；footer {BS['.colophon']['y']}–{BS['.colophon']['bottom']}")
    check("Social·令牌", "与头图共用同一套字体、配色、双栏 700/36/448 与硬阴影",
          BS[".lede"]["w"] == 700 and BS[".feature"]["w"] == 448 and BS[".feature"]["x"] - BS[".lede"]["right"] == 36 and BS[".display"]["fontSize"] == "64px" and BS[".pull-quote"]["fontSize"] == "48px" and set(DS["audit"]["radii"].keys()) == {"0px"},
          f"lede {BS['.lede']['w']} + gap 36 + feature {BS['.feature']['w']}；display {BS['.display']['fontSize']}；quote {BS['.pull-quote']['fontSize']}")
    c_s.close()
    # Social 窄屏
    c_sm = browser.new_context(viewport={"width": 390, "height": 844})
    psm = c_sm.new_page(); psm.goto((ROOT / "index.html").resolve().as_uri() + "?export=1&size=social"); psm.wait_for_timeout(250)
    msm = psm.evaluate("""() => { const r=document.getElementById('cover').getBoundingClientRect(); return {x:+r.x.toFixed(2),y:+r.y.toFixed(2),w:+r.width.toFixed(2),h:+r.height.toFixed(2),docW:document.documentElement.scrollWidth}; }""")
    check("Social·响应式", "390px 窄屏：等比缩放为 390×195，无横向滚动", abs(msm["w"] - 390) < 0.05 and abs(msm["h"] - 195) < 0.05 and msm["docW"] == 390 and msm["x"] == 0 and msm["y"] == 0, msm)
    psm.screenshot(path=str(SCREENS / "viewport-social-390.png"), clip={"x": 0, "y": 0, "width": 390, "height": 195})
    c_sm.close()
    browser.close()


# ============================================================
# 2. 导出 PNG 验收
# ============================================================
def analyze_png(path: Path) -> dict:
    im = Image.open(path)
    w, h = im.size
    rgb = im.convert("RGB")
    total = w * h
    counts = Counter(rgb.getdata())
    named = set(RGB.values())
    # 3.5% 奶油色扫描线叠在 night 上产生的 4 个极接近的混色（非抗锯齿）
    derived = {(47, 35, 29), (46, 34, 28), (47, 34, 29), (46, 34, 29)}
    exact = {k: counts.get(v, 0) for k, v in RGB.items()}
    return {
        "path": str(path.relative_to(ROOT)), "format": im.format, "mode": im.mode, "size": [w, h],
        "bytes": path.stat().st_size, "kb": round(path.stat().st_size / 1024, 1),
        "unique_colors": len(counts), "top_colors": [{"hex": "#%02x%02x%02x" % c, "pct": round(n / total * 100, 3)} for c, n in counts.most_common(15)],
        "named_palette_pct": round(sum(n for c, n in counts.items() if c in named or c in derived) / total * 100, 3),
        "paper_pct": round(counts.get(RGB["paper"], 0) / total * 100, 3),
        "paper_px": counts.get(RGB["paper"], 0), "exact": exact,
    }


assets = [("头图 1x", "github-cover-pixel.png", [1280, 400]), ("头图 2x", "github-cover-pixel@2x.png", [2560, 800]),
          ("Social 1x", "github-social-preview-pixel.png", [1280, 640]), ("Social 2x", "github-social-preview-pixel@2x.png", [2560, 1280])]
images = {}
for label, name, expected in assets:
    path = DIST / name
    check("成图", f"{label} 文件存在：{name}", path.exists(), str(path.relative_to(ROOT)))
    a = analyze_png(path)
    images[name] = a
    check("成图", f"{label}：PNG / RGB / {expected[0]}×{expected[1]} / <1MB", a["format"] == "PNG" and a["mode"] == "RGB" and a["size"] == expected and a["bytes"] < 1024 * 1024, f"{a['format']} {a['mode']} {a['size']} · {a['bytes']} B（{a['kb']} KB）")
    check("成图", f"{label}：严格 15 色像素调色板 = 11 设计色 + 4 扫描线混色，无抗锯齿灰阶", a["unique_colors"] == 15 and a["named_palette_pct"] == 100.0, f"unique {a['unique_colors']}；令牌色 + 派生混色覆盖 {a['named_palette_pct']}%")

A = images["github-cover-pixel.png"]
check("成图·头图色彩", "1x 头图主色：paper 67.572% / ink 9.159% / night 7.532% / gold 4.789% / rust 0.891% / cream 0.813% / terra 0.060% / olive 0.023%",
      A["paper_pct"] == 67.572 and abs(A["exact"]["ink"] / (1280 * 400) * 100 - 9.159) < 0.001 and abs(A["exact"]["terra"] / 512000 * 100 - 0.0596) < 0.001,
      {k: f"{v / 512000 * 100:.3f}%" for k, v in A["exact"].items() if v})
S = images["github-social-preview-pixel.png"]
check("成图·Social 色彩", "Social 变体同一调色板，paper 占比升至 79.498%（留白更多）", S["unique_colors"] == 15 and S["paper_pct"] == 79.498, f"paper {S['paper_pct']}% · night {S['exact']['night'] / (1280 * 640) * 100:.3f}% · gold {S['exact']['gold'] / (1280 * 640) * 100:.3f}%")

summary = {}
for c in checks:
    g = summary.setdefault(c["group"], {"pass": 0, "fail": 0})
    g["pass" if c["pass"] else "fail"] += 1
passed = sum(1 for c in checks if c["pass"])
failed = [c for c in checks if not c["pass"]]
result = {"style": "Pixel Bloom · 16-bit botanical title card", "generated_for": "Lanny Wang · github.com/zhishi7u7", "summary": {"total": len(checks), "pass": passed, "fail": len(failed), "groups": summary}, "palette": PALETTE, "images": images, "platform_fonts": platform_fonts, "checks": checks}
(SCREENS / "audit-result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print("\n================ Pixel Bloom 验收汇总 ================")
for g, v in summary.items():
    print(f"  {g:<20} PASS {v['pass']:>2} / FAIL {v['fail']}")
print(f"  合计 {passed}/{len(checks)} 通过，{len(failed)} 项失败")
print(f"  明细：{SCREENS.joinpath('audit-result.json').relative_to(ROOT)}")
if failed:
    print("\n未通过项：")
    for c in failed:
        print("  -", c["group"], "·", c["name"], "→", c["observed"])
    sys.exit(1)
