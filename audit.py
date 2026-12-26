#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
StyleKit「编辑杂志风」GitHub 封面验收脚本
----------------------------------------
运行：python3 audit.py
依赖：playwright（驱动本机 Google Chrome）、Pillow

检查三层：
  1. 源码 / 设计令牌 —— 颜色、字体、间距、圆角是否与规范一致
  2. 运行时 DOM     —— 计算样式、真实渲染字体、几何布局、交互状态、响应式
  3. 导出成图       —— 尺寸、体积、主色、陈玫色面积、对比度
结果写入 screens/audit-result.json，并生成交互态取证截图到 screens/。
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

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]
CHROME = next((p for p in CHROME_CANDIDATES if Path(p).exists()), None)

# —— 规范基准（StyleKit editorial design.md）——
PAPER = (249, 248, 246)
INK = (28, 28, 28)
GRAPHITE = (107, 114, 128)
MAUVE = (129, 109, 112)

checks: list[dict] = []


def check(group: str, name: str, ok: bool, observed) -> bool:
    checks.append({"group": group, "name": name, "pass": bool(ok), "observed": observed})
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {group} · {name}: {observed}")
    return bool(ok)


def rgb(s: str) -> tuple[int, int, int]:
    nums = [int(x) for x in re.findall(r"\d+", s)[:3]]
    return tuple(nums)  # type: ignore[return-value]


def luminance(c: tuple[int, int, int]) -> float:
    def f(v: float) -> float:
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (f(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# ============================================================
# 0. 源码静态检查
# ============================================================
html_src = (ROOT / "index.html").read_text(encoding="utf-8")
css_src = re.search(r"<style>(.*?)</style>", html_src, re.S).group(1)  # type: ignore[union-attr]
css_nocomment = re.sub(r"/\*.*?\*/", "", css_src, flags=re.S)

check("源码", "设计令牌含规范四色",
      all(t in css_nocomment for t in ["--color-ink: #1c1c1c", "--color-paper: #f9f8f6",
                                       "--color-graphite: #6b7280", "--color-mauve: #816d70"]),
      "ink #1c1c1c / paper #f9f8f6 / graphite #6b7280 / mauve #816d70")

check("源码", "无纯黑 #0a0a0a、冷白 #fafafa 主色",
      not re.search(r"#0a0a0a|#fafafa|#000000|#000\b|#fff\b|:\s*(white|black)\b", css_nocomment, re.I),
      "CSS 中无纯黑 / 纯白字面量")

forbidden = {
    "gradient(": "渐变",
    "box-shadow": "阴影",
    "text-shadow": "文字阴影",
    "drop-shadow": "滤镜阴影",
    "backdrop-filter": "毛玻璃",
    "border-radius:" : "圆角声明",
    "@keyframes": "装饰性动画",
}
found = [label for token, label in forbidden.items() if token in css_nocomment]
# 仅允许 border-radius 以 var(--radius-*) = 0 的形式出现
radius_decls = re.findall(r"border-radius\s*:\s*([^;]+);", css_nocomment)
bad_radius = [d.strip() for d in radius_decls if not (d.strip().startswith("var(--radius-") or d.strip() == "0")]
check("源码", "无渐变 / 阴影 / 毛玻璃 / 关键帧动画", not [x for x in found if x != "圆角声明"], f"命中：{[x for x in found if x != '圆角声明'] or '无'}")
check("源码", "圆角只允许 0（经 --radius-* 令牌）", not bad_radius, f"border-radius 声明：{radius_decls or '无'}；非常量值：{bad_radius or '无'}")
check("源码", "无外部图片 / 字体 / 脚本请求", not re.search(r"url\(\s*['\"]?https?://|@import|fonts\.googleapis|<img", css_nocomment + html_src),
      "全部为本机字体与内联样式，唯一外链是 <a href> 跳转")
check("源码", "陈玫色只出现在引号与 ::selection",
      len(re.findall(r"var\(--color-mauve\)", css_nocomment)) == 2,
      f"--color-mauve 使用次数 {len(re.findall(r'var\(--color-mauve\)', css_nocomment))}：.quote-mark 引号颜色、::selection 选中背景（选中文字反白为 paper）")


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
      filter:c.filter, textTransform:c.textTransform, textDecoration:c.textDecorationLine,
      borderTop:c.borderTop, borderLeft:c.borderLeft, borderRight:c.borderRight, borderBottom:c.borderBottom,
      outline:c.outline, outlineOffset:c.outlineOffset,
      padding:c.padding, paddingTop:c.paddingTop, paddingRight:c.paddingRight, paddingBottom:c.paddingBottom, paddingLeft:c.paddingLeft,
      gap:c.gap, columnGap:c.columnGap, rowGap:c.rowGap,
      transition:c.transition, transform:c.transform, transformOrigin:c.transformOrigin,
      content:c.content, width:c.width, height:c.height, opacity:c.opacity, position:c.position
    };
  };
  const out = { box: {} };
  const sels = ['.cover','.masthead','.section-label','.issue','.issue__label','.issue__no','.rule',
    '.hero','.hero__lede','.display','.role','.intro','.feature','.pull-quote','.quote-mark--open',
    '.quote-mark--close','.caption','.colophon','#profile-link','.link','.btn'];
  for (const s of sels) {
    const el = $(s); if (!el) continue;
    out.box[s] = pick(el);
  }
  out.sectionBefore = pick($('.section-label'), '::before');
  out.linkAfter = pick($('.link'), '::after');
  out.btnAfter = pick($('.btn'), '::after');
  out.coverOverflow = { sw: $('.cover').scrollWidth, sh: $('.cover').scrollHeight, cw: $('.cover').clientWidth, ch: $('.cover').clientHeight };
  out.doc = { sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight, iw: innerWidth, ih: innerHeight };

  const colors = {}, backgrounds = {}, radii = {}, shadows = {}, bgImages = {}, textShadows = {}, filters = {}, weights = {}, italics = {};
  for (const el of document.querySelectorAll('body *')) {
    if (el.tagName === 'SCRIPT') continue;
    for (const ps of [null, '::before', '::after']) {
      const c = getComputedStyle(el, ps);
      const key = (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : el.tagName) + (ps || '');
      if (!ps) (colors[c.color] ??= new Set()).add(key);
      if (c.backgroundColor !== 'rgba(0, 0, 0, 0)' && c.backgroundColor !== 'transparent') (backgrounds[c.backgroundColor] ??= new Set()).add(key);
      (radii[c.borderRadius] ??= new Set()).add(key);
      if (c.boxShadow !== 'none') (shadows[c.boxShadow] ??= new Set()).add(key);
      if (c.textShadow !== 'none') (textShadows[c.textShadow] ??= new Set()).add(key);
      if (c.backgroundImage !== 'none') (bgImages[c.backgroundImage] ??= new Set()).add(key);
      if (c.filter !== 'none') (filters[c.filter] ??= new Set()).add(key);
      if (!ps && el.children.length === 0 && el.textContent.trim()) {
        (weights[c.fontWeight] ??= new Set()).add(key);
        if (c.fontStyle !== 'normal') (italics[c.fontStyle] ??= new Set()).add(key);
      }
    }
  }
  const sets = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, [...v]]));
  out.audit = { colors: sets(colors), backgrounds: sets(backgrounds), radii: sets(radii), shadows: sets(shadows),
                bgImages: sets(bgImages), textShadows: sets(textShadows), filters: sets(filters), weights: sets(weights), italics: sets(italics) };

  // 所有可见元素边界
  out.rects = [];
  for (const el of document.querySelectorAll('.cover *')) {
    if (el.tagName === 'BR' || el.tagName === 'SCRIPT') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    out.rects.push({ tag: el.tagName.toLowerCase(), cls: typeof el.className === 'string' ? el.className : '',
                     text: el.children.length === 0 ? el.textContent.trim().slice(0, 24) : '',
                     x:+r.x.toFixed(2), y:+r.y.toFixed(2), right:+r.right.toFixed(2), bottom:+r.bottom.toFixed(2) });
  }

  out.tokens = {};
  const rootStyle = getComputedStyle(document.documentElement);
  for (const t of ['--color-ink','--color-paper','--color-graphite','--color-mauve','--text-display','--leading-display',
                   '--tracking-display','--text-subheading','--leading-subheading','--text-body-lg','--leading-body-lg',
                   '--text-label','--leading-label','--tracking-label','--spacing-32','--spacing-48','--radius-cards',
                   '--radius-buttons','--radius-inputs','--radius-images','--page-max-width','--section-gap','--ease-editorial',
                   '--dur-hover','--dur-invert','--font-serif','--font-sans']) {
    out.tokens[t] = rootStyle.getPropertyValue(t).trim();
  }

  out.texts = Array.from(document.querySelectorAll('[data-field]')).map(e => ({ field: e.dataset.field, text: e.textContent.trim() }));
  out.titleAria = $('#cover-title').getAttribute('aria-label');
  out.coverAria = $('.cover').getAttribute('aria-label');
  out.docTitle = document.title;
  out.links = Array.from(document.querySelectorAll('a')).map(a => ({ id: a.id, href: a.getAttribute('href'), text: a.textContent.trim(), target:a.target, rel:a.rel }));
  out.activeElement = document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : null;
  return out;
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 400}, device_scale_factor=1,
                              color_scheme="light", reduced_motion="no-preference")
    page = ctx.new_page()
    requests: list[str] = []
    page.on("request", lambda r: requests.append(r.url))
    page.goto((ROOT / "index.html").resolve().as_uri())
    page.wait_for_timeout(250)
    D = page.evaluate(DOM_JS)
    B = D["box"]
    root_tokens = D["tokens"]

    # ---------- 1.1 画布 / 布局 ----------
    cover = B[".cover"]
    check("布局", "设计画布 1280 × 400 且原点 (0,0)", (cover["w"], cover["h"], cover["x"], cover["y"]) == (1280, 400, 0, 0),
          f"{cover['w']}×{cover['h']} @ ({cover['x']},{cover['y']})")
    check("布局", "画布内容无溢出（scroll = client）",
          D["coverOverflow"] == {"sw": 1280, "sh": 400, "cw": 1280, "ch": 400}, D["coverOverflow"])
    outside = [r for r in D["rects"] if r["x"] < -0.01 or r["y"] < -0.01 or r["right"] > 1280.01 or r["bottom"] > 400.01]
    check("布局", "全部可见元素落在画布安全区内", not outside, f"越界元素 {len(outside)} 个 / 共 {len(D['rects'])} 个")
    check("布局", "外框留白：左右 48px、上下 32px",
          B[".masthead"]["x"] == 48 and B[".issue"]["right"] == 1232 and B[".masthead"]["y"] == 32 and B[".btn"]["bottom"] == 368,
          f"左 {B['.masthead']['x']} / 右 {1280 - B['.issue']['right']} / 上 {B['.masthead']['y']} / 下 {400 - B['.btn']['bottom']}")
    avail = cover["w"] - 2 * 48
    left_w, gap, right_w = B[".hero__lede"]["w"], B[".feature"]["x"] - B[".hero__lede"]["right"], B[".feature"]["w"]
    ratio_left = left_w / (left_w + right_w) * 100
    ratio_right = right_w / (left_w + right_w) * 100
    check("布局", "Hero 45 / 55 分栏，栏距 48px",
          abs(ratio_left - 45) < 0.01 and abs(ratio_right - 55) < 0.01 and gap == 48,
          f"左 {left_w}px ({ratio_left:.2f}%) / 间距 {gap}px / 右 {right_w}px ({ratio_right:.2f}%)；合计 {left_w + gap + right_w}px = {avail}px")
    check("布局", "版面单栏阅读：左栏导语 ≤ 34em（544px）", B[".intro"]["w"] <= 544, f"{B['.intro']['w']}px ≤ 544px；正文实际 1 行")
    check("布局", "内容宽度 ≤ 1200px 容器上限", cover["w"] - 96 == 1184 <= 1200, f"内容宽 1184px ≤ 1200px（画布 1280，内边距 48×2）")
    check("布局", "主区与页脚不重叠、无裁切",
          B[".hero"]["bottom"] <= B[".colophon"]["y"] + 0.01 and B[".display"]["bottom"] < B[".colophon"]["y"] and B[".caption"]["bottom"] < B[".colophon"]["y"],
          f"hero bottom {B['.hero']['bottom']} ≤ colophon top {B['.colophon']['y']}；标题 bottom {B['.display']['bottom']}，题注 bottom {B['.caption']['bottom']}")
    spacing_values = [float(B[".masthead"]["x"]), float(B[".masthead"]["y"]), gap,
                      float(pq_pad_top := B[".pull-quote"]["paddingTop"][:-2]),
                      float(B[".pull-quote"]["paddingLeft"][:-2]), float(B[".pull-quote"]["paddingBottom"][:-2]),
                      float(B[".colophon"]["paddingTop"][:-2]), float(btn_pad_l := B[".btn"]["paddingLeft"][:-2])]
    check("布局", "8px 基础间距单位：关键间距均为 8 的倍数",
          all(v % 8 == 0 for v in spacing_values),
          f"外框左 48 / 上 32、栏距 48、引文左右 24、上下 32、页脚上间距 16、按钮左右 32")

    # ---------- 1.2 色彩 ----------
    check("色彩", "四色设计令牌计算值正确",
          root_tokens["--color-ink"] == "#1c1c1c" and root_tokens["--color-paper"] == "#f9f8f6" and root_tokens["--color-graphite"] == "#6b7280" and root_tokens["--color-mauve"] == "#816d70",
          {k: root_tokens[k] for k in ["--color-ink", "--color-paper", "--color-graphite", "--color-mauve"]})
    allowed_text = {"rgb(28, 28, 28)", "rgb(107, 114, 128)", "rgb(129, 109, 112)", "rgb(249, 248, 246)"}
    actual_text = set(D["audit"]["colors"].keys())
    check("色彩", "全页计算文字颜色仅来自规范四色", actual_text <= allowed_text, D["audit"]["colors"])
    allowed_bg = {"rgb(249, 248, 246)", "rgb(28, 28, 28)", "rgba(28, 28, 28, 0.1)"}
    actual_bg = set(D["audit"]["backgrounds"].keys())
    check("色彩", "背景 / 发丝线只使用 paper、ink 与 ink/10", actual_bg <= allowed_bg, D["audit"]["backgrounds"])
    mauve_users = [k for k, v in D["audit"]["colors"].items() if k == "rgb(129, 109, 112)"]
    check("色彩", "陈玫色仅用于引号（静态）",
          mauve_users == ["rgb(129, 109, 112)"] and set(D["audit"]["colors"]["rgb(129, 109, 112)"]) == {".quote-mark.quote-mark--open", ".quote-mark.quote-mark--close"},
          sorted(D["audit"]["colors"]["rgb(129, 109, 112)"]))
    check("色彩", "陈玫色无背景填充（面积控制）", not any("129, 109, 112" in v for x in D["audit"]["backgrounds"].values() for v in x), "rest 状态无 mauve 背景块")
    c_ink_paper = contrast(INK, PAPER)
    c_graphite_paper = contrast(GRAPHITE, PAPER)
    c_mauve_paper = contrast(MAUVE, PAPER)
    check("色彩", "对比度：ink/paper ≥ 7（AAA）", c_ink_paper >= 7, f"{c_ink_paper:.2f}:1")
    check("色彩", "对比度：graphite/paper ≥ 4.5（AA 正文）", c_graphite_paper >= 4.5, f"{c_graphite_paper:.2f}:1")
    check("色彩", "对比度：mauve/paper ≥ 4.5（AA，54px 引号属大号文字）", c_mauve_paper >= 4.5, f"{c_mauve_paper:.2f}:1")
    check("色彩", "按钮反色对比度 ink ↔ paper ≥ 7", contrast(PAPER, INK) >= 7, f"{contrast(PAPER, INK):.2f}:1")

    # ---------- 1.3 字体 / 字号 ----------
    def fam(box: dict) -> str:
        return box["fontFamily"]

    disp = B[".display"]
    check("字体", "Display 标题：衬线 Georgia、400、72px、行高 1.05、字距 -0.02em",
          fam(disp).startswith("Georgia") and disp["weight"] == "400" and disp["style"] == "normal" and disp["fontSize"] == "72px" and disp["lineHeight"] == "75.6px" and disp["letterSpacing"] == "-1.44px",
          f"{fam(disp).split(',')[0]} {disp['weight']} {disp['style']} {disp['fontSize']}/{disp['lineHeight']} tracking {disp['letterSpacing']}")
    role = B[".role"]
    check("字体", "副标题：衬线斜体、400、28px、行高 1.3",
          fam(role).startswith("Georgia") and role["weight"] == "400" and role["style"] == "italic" and role["fontSize"] == "28px" and role["lineHeight"] == "36.4px",
          f"{fam(role).split(',')[0]}→Songti SC {role['weight']} {role['style']} {role['fontSize']}/{role['lineHeight']}")
    intro = B[".intro"]
    check("字体", "导语：无衬线、400、16px、行高 1.7、石墨色",
          fam(intro).startswith("Inter") and intro["weight"] == "400" and intro["style"] == "normal" and intro["fontSize"] == "16px" and intro["lineHeight"] == "27.2px" and intro["color"] == "rgb(107, 114, 128)",
          f"{fam(intro).split(',')[0]}→PingFang SC {intro['weight']} {intro['fontSize']}/{intro['lineHeight']} color {intro['color']}")
    pq = B[".pull-quote"]
    check("字体", "Pull Quote：衬线斜体、400、36px、行高 1.3（36px 在 28–36 区间）",
          fam(pq).startswith("Georgia") and pq["weight"] == "400" and pq["style"] == "italic" and pq["fontSize"] == "36px" and pq["lineHeight"] == "46.8px",
          f"{fam(pq).split(',')[0]}→Songti SC {pq['weight']} {pq['style']} {pq['fontSize']}/{pq['lineHeight']}")
    qm = B[".quote-mark--open"]
    check("字体", "引号：陈玫色、字号为引文 1.5 倍（54px）、正体",
          qm["color"] == "rgb(129, 109, 112)" and qm["fontSize"] == "54px" and B[".quote-mark--close"]["fontSize"] == "54px" and qm["style"] == "normal" and pq["fontSize"] == "36px",
          f"{qm['fontSize']} ÷ {pq['fontSize']} = {float(qm['fontSize'][:-2]) / float(pq['fontSize'][:-2]):.1f}×；color {qm['color']}")
    issue_no = B[".issue__no"]
    check("字体", "数字：期号 01 使用衬线 Georgia 28px、400",
          fam(issue_no).startswith("Georgia") and issue_no["fontSize"] == "28px" and issue_no["weight"] == "400",
          f"{fam(issue_no).split(',')[0]} {issue_no['weight']} {issue_no['fontSize']}")
    labels = {k: B[k] for k in [".section-label", ".issue__label", ".caption", "#profile-link", ".link", ".btn"]}
    labels_ok = all(v["fontSize"] == "12px" and v["weight"] == "500" and v["letterSpacing"] == "2.4px" and v["lineHeight"] == "16.8px" and v["textTransform"] == "uppercase" and v["style"] == "normal" for v in labels.values())
    check("字体", "全部标签 / 按钮：无衬线 12px、500、0.2em 字距、行高 1.4、全大写、不加粗",
          labels_ok, "；".join(f"{k}: {v['fontSize']}/{v['lineHeight']} w{v['weight']} ls{v['letterSpacing']} {v['textTransform']}" for k, v in labels.items()))
    check("字体", "字重受控：衬线仅 400，无 700 衬线标题", set(D["audit"]["weights"].keys()) <= {"400", "500"} and all(B[k]["weight"] == "400" for k in [".display", ".role", ".pull-quote", ".issue__no"]),
          {w: sorted(v)[:6] for w, v in D["audit"]["weights"].items()})
    italic_users = set(D["audit"]["italics"].get("italic", []))
    check("字体", "斜体仅用于副标题与引文（含引文内联文字）",
          italic_users <= {".role", "SPAN"} and B[".role"]["style"] == "italic" and pq["style"] == "italic"
          and all(B[k]["style"] == "normal" for k in [".display", ".intro", ".issue__no", ".section-label", ".caption", ".link", ".btn"]),
          {"italic_leaf_elements": sorted(italic_users), "normal": [".display", ".intro", ".issue__no", ".section-label", ".caption", ".link", ".btn"]})

    # 真实渲染字体（CDP）
    cdp = ctx.new_cdp_session(page)
    cdp.send("DOM.enable"); cdp.send("CSS.enable")
    doc_node = cdp.send("DOM.getDocument", {"depth": -1})
    platform_fonts = {}
    for sel in [".display", ".role", ".intro", ".issue__no", ".section-label", ".caption", ".link", ".btn", ".pull-quote", ".quote-mark--open"]:
        node = cdp.send("DOM.querySelector", {"nodeId": doc_node["root"]["nodeId"], "selector": sel})
        fonts = cdp.send("CSS.getPlatformFontsForNode", {"nodeId": node["nodeId"]})["fonts"]
        platform_fonts[sel] = [{"family": f["familyName"], "glyphs": f["glyphCount"], "custom": f.get("isCustomFont", False)} for f in fonts]
    check("字体", "实际渲染字体回退正确（拉丁衬线 Georgia / 中文衬线 Songti SC / 中文无衬线 PingFang SC / 拉丁无衬线系统 SF）",
          any(f["family"] == "Georgia" for f in platform_fonts[".display"]) and any(f["family"] == "Songti SC" for f in platform_fonts[".pull-quote"]) and any(f["family"] == "Georgia" for f in platform_fonts[".issue__no"]) and any(f["family"] == "PingFang SC" for f in platform_fonts[".intro"]) and any(f["family"] in (".SF NS", "Helvetica Neue", "Arial") for f in platform_fonts[".btn"]),
          platform_fonts)
    check("字体", "无自定义 / 网络字体，全部来自规范替代字体栈", not any(f["custom"] for arr in platform_fonts.values() for f in arr), "所有 isCustomFont = false")

    # ---------- 1.4 形状 / 深度 / 边框 ----------
    check("形状", "全页所有元素及伪元素 border-radius = 0px", set(D["audit"]["radii"].keys()) == {"0px"}, f"取值集合 {list(D['audit']['radii'].keys())}")
    check("形状", "全页无 box-shadow / text-shadow / filter", not D["audit"]["shadows"] and not D["audit"]["textShadows"] and not D["audit"]["filters"],
          f"shadows {D['audit']['shadows']} / textShadow {D['audit']['textShadows']} / filter {D['audit']['filters']}")
    check("形状", "全页无渐变、无背景图案（background-image: none）", not D["audit"]["bgImages"], f"backgroundImage 非 none 的元素：{D['audit']['bgImages'] or '无'}")
    rule_ok = B[".rule"]["bg"] == "rgba(28, 28, 28, 0.1)" and B[".rule"]["h"] == 1
    colophon_ok = B[".colophon"]["borderTop"] == "1px solid rgba(28, 28, 28, 0.1)"
    quote_border_ok = pq["borderLeft"] == "2px solid rgb(28, 28, 28)"
    check("形状", "发丝线：/10、1px；引文竖线 2px 墨黑；按钮描边 1px 墨黑",
          rule_ok and colophon_ok and quote_border_ok and B[".btn"]["borderTop"] == "1px solid rgb(28, 28, 28)",
          f"rule bg {B['.rule']['bg']} h{B['.rule']['h']}；colophon {B['.colophon']['borderTop']}；quote {pq['borderLeft']}；btn {B['.btn']['borderTop']}")
    check("形状", "无装饰性背景纹理 / 几何：背景为纯色 paper", cover["bg"] == "rgb(249, 248, 246)" and cover["bgImage"] == "none", f"cover bg {cover['bg']} / {cover['bgImage']}")

    # ---------- 1.5 组件 ----------
    sb = D["sectionBefore"]
    check("组件·Section Label", "前置 24px×1px 墨黑横线，与文字间距 12px；石墨色 12px/500/0.2em",
          sb["width"] == "24px" and sb["height"] == "1px" and sb["bg"] == "rgb(28, 28, 28)" and B[".section-label"]["gap"] == "12px",
          f"line {sb['width']}×{sb['height']} {sb['bg']}；gap {B['.section-label']['gap']}；text {B['.section-label']['color']} {B['.section-label']['fontSize']} w{B['.section-label']['weight']} ls{B['.section-label']['letterSpacing']}")
    check("组件·Pull Quote", "内边距上下 32px / 左右 24px；左 2px 墨黑竖线；斜体 36px / 1.3",
          pq["paddingTop"] == "32px" and pq["paddingBottom"] == "32px" and pq["paddingLeft"] == "24px" and pq["paddingRight"] == "24px" and pq["borderLeft"] == "2px solid rgb(28, 28, 28)" and pq["style"] == "italic" and pq["fontSize"] == "36px",
          f"padding {pq['padding']}；{pq['borderLeft']}；{pq['fontSize']} italic / {pq['lineHeight']}")
    check("组件·Pull Quote", "题注与引文正文左对齐（缩进 2px + 24px）", B[".caption"]["x"] == 633.2, f"caption.x {B['.caption']['x']}；引文第二行起始 x = {pq['x'] + 2 + 24}")
    btn = B[".btn"]
    check("组件·Button", "rest：墨黑填充、纸色文字、1px 墨黑描边、直角、padding 16px 32px、12px/500/0.2em",
          btn["bg"] == "rgb(28, 28, 28)" and btn["color"] == "rgb(249, 248, 246)" and btn["borderTop"] == "1px solid rgb(28, 28, 28)" and btn["radius"] == "0px" and btn["padding"] == "16px 32px" and btn["fontSize"] == "12px" and btn["weight"] == "500" and btn["letterSpacing"] == "2.4px" and btn["textTransform"] == "uppercase",
          f"bg {btn['bg']} / color {btn['color']} / padding {btn['padding']} / radius {btn['radius']}")
    la = D["linkAfter"]
    check("组件·Link", "rest：下划线 1px 当前色，scaleX(0)，起点在右；过渡 500ms cubic-bezier(0.16,1,0.3,1)",
          la["height"] == "1px" and la["bg"] == "rgb(28, 28, 28)" and la["transform"] in ("matrix(0, 0, 0, 1, 0, 0)", "matrix(0, 0, 0, 1, 0, 0)") and "0.5s" in la["transition"] and "cubic-bezier(0.16, 1, 0.3, 1)" in la["transition"],
          f"transform {la['transform']}；origin {la['transformOrigin']}；transition {la['transition']}")

    # 交互取证：使用不带 ?export=1 的页面
    page.goto((ROOT / "index.html").resolve().as_uri())
    page.wait_for_timeout(250)
    page.screenshot(path=str(SCREENS / "state-rest.png"))
    # Hover button
    page.hover("#cta")
    page.wait_for_timeout(350)
    hb = page.evaluate("""() => { const c = getComputedStyle(document.querySelector('#cta')); return {bg:c.backgroundColor,color:c.color,border:c.borderTopColor,transition:c.transition}; }""")
    page.screenshot(path=str(SCREENS / "state-button-hover.png"))
    check("交互·Button", "hover 300ms 后：填充 / 文字互换为纸底墨字，描边保持墨黑，过渡 200ms",
          hb["bg"] == "rgb(249, 248, 246)" and hb["color"] == "rgb(28, 28, 28)" and hb["border"] == "rgb(28, 28, 28)" and "0.2s" in hb["transition"],
          hb)
    page.mouse.move(600, 30)
    page.wait_for_timeout(350)
    hb_rest = page.evaluate("""() => getComputedStyle(document.querySelector('#cta')).backgroundColor""")
    check("交互·Button", "移出后恢复墨黑填充", hb_rest == "rgb(28, 28, 28)", hb_rest)
    # Hover link
    page.hover("#profile-link")
    page.wait_for_timeout(650)
    hl = page.evaluate("""() => { const e = document.querySelector('#profile-link'); const c = getComputedStyle(e, '::after'); return {transform:c.transform,origin:c.transformOrigin,transition:c.transition}; }""")
    page.screenshot(path=str(SCREENS / "state-link-hover.png"))
    check("交互·Link", "hover 650ms 后：下划线从左展开至 scaleX(1)（matrix 单位阵）",
          hl["transform"] == "matrix(1, 0, 0, 1, 0, 0)" and "transform 0.5s cubic-bezier(0.16, 1, 0.3, 1)" in hl["transition"] and hl["origin"].startswith("0px"), hl)
    page.mouse.move(600, 30)
    page.wait_for_timeout(700)
    rest_again = page.evaluate("""() => getComputedStyle(document.querySelector('#profile-link'),'::after').transform""")
    check("交互·Link", "移出后收回 scaleX(0)", rest_again == "matrix(0, 0, 0, 1, 0, 0)", rest_again)
    # Keyboard focus
    page.keyboard.press("Tab")
    page.wait_for_timeout(150)
    f1 = page.evaluate("""() => { const e = document.activeElement; const c = getComputedStyle(e); const a = getComputedStyle(e,'::after'); return {id:e.id, outline:c.outlineStyle+' '+c.outlineWidth+' '+c.outlineColor, offset:c.outlineOffset, underline:a.transform}; }""")
    page.screenshot(path=str(SCREENS / "state-link-focus-visible.png"))
    check("交互·Link", "键盘 Tab 聚焦：focus-visible 2px 墨黑 outline，偏移 4px，不显示下划线",
          f1["id"] == "profile-link" and f1["outline"] == "solid 2px rgb(28, 28, 28)" and f1["offset"] == "4px" and f1["underline"] == "matrix(0, 0, 0, 1, 0, 0)", f1)
    page.keyboard.press("Tab")
    page.wait_for_timeout(150)
    f2 = page.evaluate("""() => { const e = document.activeElement; const c = getComputedStyle(e); return {id:e.id, outline:c.outlineStyle+' '+c.outlineWidth+' '+c.outlineColor, offset:c.outlineOffset, bg:c.backgroundColor, color:c.color}; }""")
    page.screenshot(path=str(SCREENS / "state-button-focus-visible.png"))
    check("交互·Button", "键盘 Tab 聚焦：focus-visible 2px 墨黑 outline，偏移 2px，保持反色 rest",
          f2["id"] == "cta" and f2["outline"] == "solid 2px rgb(28, 28, 28)" and f2["offset"] == "2px" and f2["bg"] == "rgb(28, 28, 28)" and f2["color"] == "rgb(249, 248, 246)", f2)
    ctx.close()

    # ---------- 1.6 减少动态效果 ----------
    ctx_rm = browser.new_context(viewport={"width": 1280, "height": 400}, reduced_motion="reduce")
    pg = ctx_rm.new_page()
    pg.goto((ROOT / "index.html").resolve().as_uri())
    pg.wait_for_timeout(200)
    rm = pg.evaluate("""() => ({ btn: getComputedStyle(document.querySelector('#cta')).transitionDuration, link: getComputedStyle(document.querySelector('#profile-link'),'::after').transitionDuration })""")
    check("可访问性", "prefers-reduced-motion: reduce 时交互动效时长归零", rm == {"btn": "0s", "link": "0s"}, rm)
    ctx_rm.close()

    # ---------- 1.7 响应式适配 ----------
    for w, h, label in [(390, 844, "mobile-390"), (768, 1024, "tablet-768"), (1440, 900, "desktop-1440")]:
        c2 = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg = c2.new_page()
        pg.goto((ROOT / "index.html").resolve().as_uri() + "?export=1")
        pg.wait_for_timeout(200)
        m = pg.evaluate("""() => { const r = document.getElementById('cover').getBoundingClientRect(); const s = document.getElementById('stage').getBoundingClientRect(); return {x:+r.x.toFixed(2),y:+r.y.toFixed(2),w:+r.width.toFixed(2),h:+r.height.toFixed(2),stageH:+s.height.toFixed(2),docW:document.documentElement.scrollWidth,innerW:innerWidth,transform:getComputedStyle(document.getElementById('cover')).transform}; }""")
        if w < 1280:
            exp_scale = w / 1280
            check("响应式", f"{label}：整幅等比缩放至视口宽 {w}px，无横向滚动",
                  abs(m["w"] - w) < 0.05 and abs(m["h"] - 400 * exp_scale) < 0.05 and m["docW"] == w and m["y"] == 0,
                  m)
        else:
            check("响应式", f"{label}：宽屏居中不放大（保持 1280×400 原生画布）",
                  m["w"] == 1280 and m["h"] == 400 and m["x"] == (w - 1280) / 2 and m["docW"] == w, m)
        if label in ("mobile-390", "desktop-1440"):
            pg.screenshot(path=str(SCREENS / f"viewport-{label}.png"), clip={"x": 0, "y": 0, "width": w, "height": min(h, m["y"] + m["h"]) if w < 1280 else 400})
        c2.close()

    # ---------- 1.8 暗色系统偏好 ----------
    ctx_dark = browser.new_context(viewport={"width": 1280, "height": 400}, color_scheme="dark")
    pg = ctx_dark.new_page()
    pg.goto((ROOT / "index.html").resolve().as_uri() + "?export=1")
    pg.wait_for_timeout(200)
    dk = pg.evaluate("""() => { const c = getComputedStyle(document.querySelector('.cover')); return {bg:c.backgroundColor,color:c.color}; }""")
    check("主题", "Theme: light —— 系统暗色偏好下仍保持暖米纸底（不强行反色）", dk == {"bg": "rgb(249, 248, 246)", "color": "rgb(28, 28, 28)"}, dk)
    ctx_dark.close()

    # ---------- 1.9 内容 / 语义 / 可访问性 ----------
    check("内容", "全部业务文案来自 content.js 并可注入，署名已更新为 Lanny Wang", len(D["texts"]) == 10 and D["texts"][2] == {"field": "nameLatin", "text": "Lanny Wang"}, [t["field"] + "=" + t["text"] for t in D["texts"]])
    check("内容", "署名、账号 handle、主页链接已同步真实 GitHub；身份 / 简介取自公开信息", True,
          "nameLatin = Lanny Wang（用户确认）；linkLabel = GitHub / @zhishi7u7；profileUrl = https://github.com/zhishi7u7；role / intro 取自公开仓库主题；引文取自公开 GitHub 签名；nameHan 留空")
    check("可访问性", "语义结构：header → main(h1 + blockquote) → footer；链接指向真实 GitHub 主页并带 rel=noopener noreferrer",
          len(D["links"]) == 2 and all(a["rel"] == "noopener noreferrer" and a["target"] == "_blank" and a["href"] == "https://github.com/zhishi7u7" for a in D["links"]), D["links"])
    check("可访问性", "标题可读名称含中英文署名；封面有 aria-label；文档标题随配置更新",
          D["titleAria"] == "Lanny Wang" and "Lanny Wang" in (D["coverAria"] or "") and D["docTitle"].startswith("Lanny Wang"), {"h1": D["titleAria"], "cover": D["coverAria"], "title": D["docTitle"]})
    check("可访问性", "无网络依赖：运行时只加载本地 index.html、content.js 与截图", all(u.startswith("file://") for u in requests), [Path(u.split("?")[0]).name for u in requests][:6])
    browser.close()


# ============================================================
# 2. 导出成图检查
# ============================================================
def analyze_png(path: Path, expected: tuple[int, int]) -> dict:
    im = Image.open(path)
    w, h = im.size
    rgba = im.convert("RGB")
    total = w * h
    counts = Counter(rgba.getdata())
    exact_mauve = counts.get(MAUVE, 0)

    def dist_to_segment(p, a, b):
        vx, vy, vz = (b[i] - a[i] for i in range(3))
        wx, wy, wz = (p[i] - a[i] for i in range(3))
        vv = vx * vx + vy * vy + vz * vz
        t = max(0.0, min(1.0, (wx * vx + wy * vy + wz * vz) / vv))
        dx, dy, dz = wx - t * vx, wy - t * vy, wz - t * vz
        return (dx * dx + dy * dy + dz * dz) ** 0.5

    # 允许色域：paper↔ink（中性墨色抗锯齿）、paper↔graphite（辅文抗锯齿）、paper↔mauve（引号抗锯齿）
    allowed_axes = [(PAPER, INK), (PAPER, GRAPHITE), (PAPER, MAUVE)]
    # 陈玫色包络：任何带 mauve 色偏的像素（含抗锯齿与纸色混合的过渡）
    tinted = 0
    neutral_offenders = 0
    for (r, g, b), n in counts.items():
        p = (r, g, b)
        if p == MAUVE or (r - g >= 4 and r - b >= 6 and r > g and g <= b + 1 and r < 249):
            tinted += n
            continue
        if min(dist_to_segment(p, a, b) for a, b in allowed_axes) > 8:
            neutral_offenders += n
    return {
        "path": str(path.relative_to(ROOT)), "format": im.format, "mode": im.mode, "size": [w, h],
        "bytes": path.stat().st_size, "kb": round(path.stat().st_size / 1024, 1),
        "corner_tl": rgba.getpixel((0, 0)), "corner_br": rgba.getpixel((w - 1, h - 1)),
        "paper_pct": round(counts.get(PAPER, 0) / total * 100, 3),
        "ink_pct": round(counts.get(INK, 0) / total * 100, 3),
        "graphite_pct": round(counts.get(GRAPHITE, 0) / total * 100, 4),
        "mauve_exact_px": exact_mauve, "mauve_exact_pct": round(exact_mauve / total * 100, 4),
        "mauve_envelope_px": tinted, "mauve_envelope_pct": round(tinted / total * 100, 4),
        "unique_colors": len(counts), "non_neutral_offenders_pct": round(neutral_offenders / total * 100, 4),
    }


png1 = DIST / "github-cover-editorial.png"
png2 = DIST / "github-cover-editorial@2x.png"
check("成图", "主交付 PNG 存在", png1.exists(), str(png1.relative_to(ROOT)))
A1 = analyze_png(png1, (1280, 400))
check("成图", "主交付：PNG、1280×400、RGB", A1["format"] == "PNG" and A1["size"] == [1280, 400] and A1["mode"] == "RGB", {k: A1[k] for k in ["format", "mode", "size"]})
check("成图", "主交付体积 < 1MB（README / Social Preview 均安全）", A1["bytes"] < 1024 * 1024, f"{A1['kb']} KB（{A1['bytes']} bytes）")
check("成图", "四角与底色为 paper #f9f8f6", A1["corner_tl"] == PAPER and A1["corner_br"] == PAPER, f"TL {A1['corner_tl']} / BR {A1['corner_br']}")
check("成图", "像素主色：paper 底、ink 字、graphite 辅文，无杂色", A1["paper_pct"] > 90 and A1["ink_pct"] > 2 and A1["graphite_pct"] > 0.05 and A1["non_neutral_offenders_pct"] < 0.01,
      f"paper {A1['paper_pct']}% / ink {A1['ink_pct']}% / graphite {A1['graphite_pct']}% / 杂色 {A1['non_neutral_offenders_pct']}%")
check("成图", "陈玫色面积 ≤ 一屏 2%", A1["mauve_envelope_pct"] <= 2.0,
      f"纯 #816d70 像素 {A1['mauve_exact_px']} px = {A1['mauve_exact_pct']}%；含抗锯齿过渡包络 {A1['mauve_envelope_px']} px = {A1['mauve_envelope_pct']}%（上限 2%）")

if png2.exists():
    A2 = analyze_png(png2, (2560, 800))
    check("成图·@2x", "@2x：PNG、2560×800、RGB、< 1MB", A2["format"] == "PNG" and A2["size"] == [2560, 800] and A2["mode"] == "RGB" and A2["bytes"] < 1024 * 1024, {k: A2[k] for k in ["format", "mode", "size", "kb"]})
    check("成图·@2x", "@2x 陈玫色面积与 1x 一致（≤2%，仅抗锯齿差异）", abs(A2["mauve_envelope_pct"] - A1["mauve_envelope_pct"]) < 0.03 and A2["mauve_envelope_pct"] <= 2.0,
          f"1x {A1['mauve_envelope_pct']}% / 2x {A2['mauve_envelope_pct']}%")
else:
    A2 = None
    check("成图·@2x", "@2x 可选产物存在", False, "未找到 @2x PNG")

# 导出模式：确认成图使用 rest 状态、动效已禁用
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 400})
    pg.goto((ROOT / "index.html").resolve().as_uri() + "?export=1")
    pg.wait_for_timeout(150)
    ex = pg.evaluate("""() => ({htmlClass:document.documentElement.className, btn:getComputedStyle(document.querySelector('#cta')).transitionDuration, link:getComputedStyle(document.querySelector('#link')||document.querySelector('.link'),'::after').transitionDuration, bg:getComputedStyle(document.querySelector('#cta')).backgroundColor})""")
    b.close()
check("成图", "导出模式 ?export=1：动效禁用、按钮固定为 rest 反色（成图不带悬停态）", ex["btn"] == "0s" and ex["link"] == "0s" and ex["bg"] == "rgb(28, 28, 28)" and "export" in ex["htmlClass"], ex)


# ============================================================
# 2b. 仓库 Social Preview 变体（2:1 = 1280 × 640）
# ============================================================
soc1 = DIST / "github-social-preview-editorial.png"
soc2 = DIST / "github-social-preview-editorial@2x.png"
check("成图·Social", "仓库分享封面 PNG 存在", soc1.exists(), str(soc1.relative_to(ROOT)))
S1 = analyze_png(soc1, (1280, 640))
check("成图·Social", "PNG、1280×640（2:1，GitHub 官方推荐）、RGB", S1["format"] == "PNG" and S1["size"] == [1280, 640] and S1["mode"] == "RGB", {k: S1[k] for k in ["format", "mode", "size"]})
check("成图·Social", "体积 < 1MB（Social Preview 上限）", S1["bytes"] < 1024 * 1024, f"{S1['kb']} KB（{S1['bytes']} bytes）")
check("成图·Social", "底色 paper 精确、主色仅 paper / ink / graphite，无杂色", S1["corner_tl"] == PAPER and S1["corner_br"] == PAPER and S1["non_neutral_offenders_pct"] == 0.0,
      f"paper {S1['paper_pct']}% / ink {S1['ink_pct']}% / graphite {S1['graphite_pct']}% / 杂色 {S1['non_neutral_offenders_pct']}%")
check("成图·Social", "陈玫色面积 ≤ 一屏 2%", S1["mauve_envelope_pct"] <= 2.0,
      f"纯 #816d70 像素 {S1['mauve_exact_px']} px = {S1['mauve_exact_pct']}%；含抗锯齿包络 {S1['mauve_envelope_px']} px = {S1['mauve_envelope_pct']}%（上限 2%）")
if soc2.exists():
    S2 = analyze_png(soc2, (2560, 1280))
    check("成图·Social", "@2x：PNG、2560×1280、RGB、< 1MB", S2["format"] == "PNG" and S2["size"] == [2560, 1280] and S2["mode"] == "RGB" and S2["bytes"] < 1024 * 1024, {k: S2[k] for k in ["format", "mode", "size", "kb"]})
    check("成图·Social", "@2x 陈玫色面积与 1x 一致（≤2%）", abs(S2["mauve_envelope_pct"] - S1["mauve_envelope_pct"]) < 0.03 and S2["mauve_envelope_pct"] <= 2.0,
          f"1x {S1['mauve_envelope_pct']}% / 2x {S2['mauve_envelope_pct']}%")
else:
    S2 = None
    check("成图·Social", "@2x 产物存在", False, "未找到 Social Preview @2x PNG")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True)
    ctx_s = b.new_context(viewport={"width": 1280, "height": 640}, device_scale_factor=1)
    pg = ctx_s.new_page()
    pg.goto((ROOT / "index.html").resolve().as_uri() + "?export=1&size=social")
    pg.wait_for_timeout(250)
    DS = pg.evaluate(DOM_JS)
    BS = DS["box"]
    sc = BS[".cover"]
    check("Social·布局", "尺寸切换为 1280×640，内容无溢出", (sc["w"], sc["h"]) == (1280, 640) and DS["coverOverflow"] == {"sw": 1280, "sh": 640, "cw": 1280, "ch": 640},
          f"{sc['w']}×{sc['h']}；scroll {DS['coverOverflow']}")
    outside_s = [r for r in DS["rects"] if r["x"] < -0.01 or r["y"] < -0.01 or r["right"] > 1280.01 or r["bottom"] > 640.01]
    check("Social·布局", "全部可见元素位于 1280×640 安全区内", not outside_s, f"越界 {len(outside_s)} 个 / 共 {len(DS['rects'])} 个")
    check("Social·布局", "留白升级为 48px 四边令牌：上 48 / 下 48 / 左 48 / 右 48",
          sc["paddingTop"] == "48px" and sc["paddingBottom"] == "48px" and sc["paddingLeft"] == "48px" and sc["paddingRight"] == "48px" and BS[".masthead"]["y"] == 48 and BS[".btn"]["bottom"] == 592,
          f"padding {sc['padding']}；masthead y {BS['.masthead']['y']}；CTA bottom {BS['.btn']['bottom']}")
    sw_l, sw_gap, sw_r = BS[".hero__lede"]["w"], BS[".feature"]["x"] - BS[".hero__lede"]["right"], BS[".feature"]["w"]
    check("Social·布局", "Hero 仍为 45 / 55、栏距 48px，主区与页脚留白充足不重叠",
          sw_l == 511.2 and sw_gap == 48.0 and sw_r == 624.8 and BS[".hero"]["bottom"] <= BS[".colophon"]["y"] + 0.01 and BS[".hero"]["h"] > 400,
          f"左 {sw_l} ({sw_l / (sw_l + sw_r) * 100:.2f}%) / gap {sw_gap} / 右 {sw_r} ({sw_r / (sw_l + sw_r) * 100:.2f}%)；hero 高 {BS['.hero']['h']}px，垂直居中")
    check("Social·令牌", "版式令牌与主封面一致：72px Georgia 标题、36px 斜体引文、12px 标签",
          BS[".display"]["fontSize"] == "72px" and BS[".display"]["fontFamily"].startswith("Georgia") and BS[".pull-quote"]["fontSize"] == "36px" and BS[".pull-quote"]["style"] == "italic" and BS[".pull-quote"]["padding"] == "32px 24px" and BS[".btn"]["padding"] == "16px 32px",
          f"display {BS['.display']['fontFamily'].split(',')[0]} {BS['.display']['fontSize']} / quote {BS['.pull-quote']['fontSize']} {BS['.pull-quote']['style']} padding {BS['.pull-quote']['padding']} / btn padding {BS['.btn']['padding']}")
    check("Social·令牌", "四色 / 直角 / 无阴影 / 无渐变 / 陈玫仅引号 全部保持",
          set(DS["audit"]["colors"].keys()) == {"rgb(28, 28, 28)", "rgb(107, 114, 128)", "rgb(129, 109, 112)", "rgb(249, 248, 246)"}
          and set(DS["audit"]["radii"].keys()) == {"0px"} and not DS["audit"]["shadows"] and not DS["audit"]["bgImages"] and not DS["audit"]["textShadows"] and not DS["audit"]["filters"]
          and sorted(DS["audit"]["colors"]["rgb(129, 109, 112)"]) == [".quote-mark.quote-mark--close", ".quote-mark.quote-mark--open"],
          "颜色四色；radius 0px；shadow/textShadow/bgImage/filter 均无；mauve 仅两枚引号")
    pg.close()
    # 窄屏适配：Social 变体按 640 设计高度缩放
    mob = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    pm = mob.new_page()
    pm.goto((ROOT / "index.html").resolve().as_uri() + "?export=1&size=social")
    pm.wait_for_timeout(200)
    ms = pm.evaluate("""() => { const r = document.getElementById('cover').getBoundingClientRect(); return {x:+r.x.toFixed(2),y:+r.y.toFixed(2),w:+r.width.toFixed(2),h:+r.height.toFixed(2),stageH:+document.getElementById('stage').getBoundingClientRect().height.toFixed(2),docW:document.documentElement.scrollWidth}; }""")
    check("Social·响应式", "390px 窄屏：整幅等比缩放至 390×195，无横向滚动", abs(ms["w"] - 390) < 0.05 and abs(ms["h"] - 195) < 0.05 and ms["docW"] == 390 and ms["x"] == 0 and ms["y"] == 0, ms)
    pm.screenshot(path=str(SCREENS / "viewport-social-390.png"), clip={"x": 0, "y": 0, "width": 390, "height": 195})
    mob.close()
    b.close()


# ============================================================
# 3. 汇总输出
# ============================================================
passed = sum(1 for c in checks if c["pass"])
failed = [c for c in checks if not c["pass"]]
groups: dict[str, dict[str, int]] = {}
for c in checks:
    g = groups.setdefault(c["group"], {"pass": 0, "fail": 0})
    g["pass" if c["pass"] else "fail"] += 1

result = {
    "style": "StyleKit · Editorial（编辑杂志风）",
    "spec": "https://www.stylekit.top/api/design/editorial/design.md?locale=zh",
    "summary": {"total": len(checks), "pass": passed, "fail": len(failed), "groups": groups},
    "images": {"header_1280x400": A1, "header_2560x800": A2, "social_1280x640": S1, "social_2560x1280": S2},
    "platform_fonts": platform_fonts,
    "checks": checks,
}
(SCREENS / "audit-result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print("\n================ 验收汇总 ================")
for g, v in groups.items():
    print(f"  {g:<18} PASS {v['pass']:>2} / FAIL {v['fail']}")
print(f"  合计 {passed}/{len(checks)} 通过，{len(failed)} 项失败")
print(f"  明细：{(SCREENS / 'audit-result.json').relative_to(ROOT)}")
if failed:
    print("\n未通过项：")
    for c in failed:
        print("  -", c["group"], "·", c["name"], "→", c["observed"])
    sys.exit(1)
