# GitHub 封面 · 像素风改版验收报告

> **验收结论：83 / 83 项通过，0 项失败。**
> 设计方向：**Pixel Bloom · 16-bit botanical title card** —— 把 GitHub 封面改成与贡献盆景同一套像素语言的「16-bit 植物图鉴标题卡」。
> 验收环境：macOS · Google Chrome 159（headless）· Playwright · Pillow 11.1；复现：`bash render.sh && python3 audit.py`。

---

## 1. 这次改了什么

| 项目 | 改版前 | 改版后 |
|---|---|---|
| 封面风格 | StyleKit「编辑杂志风」：Georgia 衬线、发丝线、静默留白 | **像素风**：Press Start 2P 街机拉丁字 + Fusion Pixel 中文点阵、暖米纸、粗墨框、方块点线、零模糊硬阴影 |
| 配色来源 | 墨黑 / 纸白 / 石墨 / 陈玫 | 直接从你的 git-bonsai 盆景取色：树皮棕、陶土红、松针橄榄绿、暖纸色 + 灯光金 / 夜褐 |
| 主标题 | Georgia 72px 衬线大字 | **`LANNY WANG`** → Press Start 2P 64px 全大写，金色 6px 硬投影 |
| 右侧引文 | 纯文字左对齐 | 深褐 **CRT 扫描线像素面板**，居中米白点阵大字「人生何处 / 不青山」 |
| 封面文件 | `dist/github-cover-editorial*.png` | `dist/github-cover-pixel*.png`（旧编辑风文件与旧报告已移除，历史保留在 git） |
| 主页盆景位置 | 简介与项目之间 | **移到整页最底部**：项目 → 签名 → 生长动画盆景 |
| 自动验收 | 84 项编辑风断言 | 重写为 **83 项像素风断言**，含调色板纯度、硬阴影、真实字体、交互、响应式、README 顺序 |

---

## 2. 交付物

| 角色 | 文件 | 规格 | 体积 |
|---|---|---|---|
| **主交付 · 个人主页头图 @1x** | `dist/github-cover-pixel.png` | PNG · 1280×400 · RGB | 10,181 B（9.9 KB） |
| 主交付 @2x | `dist/github-cover-pixel@2x.png` | PNG · 2560×800 · RGB | 21,001 B（20.5 KB） |
| 仓库 Social Preview @1x | `dist/github-social-preview-pixel.png` | PNG · 1280×640 · RGB | 11,668 B（11.4 KB） |
| Social Preview @2x | `dist/github-social-preview-pixel@2x.png` | PNG · 2560×1280 · RGB | 25,981 B（25.4 KB） |
| 交互源文件 | `index.html` | 内联 CSS + 本地 @font-face + 交互 + 响应式 | — |
| 文案配置 | `content.js` | 10 个文案字段 + 主页链接 | — |
| 字体资产 | `assets/fonts/` | Press Start 2P（拉丁）+ Fusion Pixel 12px zh_hans（中文）+ 两份 OFL 许可证 | 12 KB + 936 KB |
| 套图 | `output/bonsai-growth.gif` 等 | git-bonsai 按真实贡献生成并每日自动更新 | 74 KB GIF + 48 KB GIF + 6 KB PNG + 3.5 KB SVG |
| 导出 / 验收 | `render.sh` · `audit.py` | 4 张成图导出 · 83 项自动断言 | — |

**头图 1280 × 400**

![Pixel Bloom GitHub 封面](dist/github-cover-pixel.png)

**仓库 Social Preview 1280 × 640**

![Pixel Bloom 仓库分享封面](dist/github-social-preview-pixel.png)

---

## 3. 像素语言如何落地

### 3.1 取自发丝盆景的 11 色调色板

| 令牌 | 色值 | 名称 | 用途 |
|---|---|---|---|
| `--paper` | `#f3e8cf` | 暖米纸 | 画布底色（67.572% 像素） |
| `--ink` | `#1f1813` | 深墨褐 | 外框、主标题、正文、描边、硬投影 |
| `--ink-soft` | `#4f3a2d` | 柔墨棕 | 导语、ISSUE 标签 |
| `--bark` | `#7a4129` | 树皮棕 | 栏目名、链接下划线、页脚点线 |
| `--rust` | `#a64b2d` | 陶土红 | 副标题、链接 hover |
| `--terra` | `#d27a4d` | 陶土橙 | 引号、CTA hover 底色 |
| `--gold` | `#e7ad4f` | 灯光金 | 标题硬影、面板硬影、按钮底、期号字、题注 |
| `--olive` | `#8e9858` | 松针橄榄绿 | 图标叶片、键盘 focus outline |
| `--cream` | `#fff1d2` | 奶油白 | 深色面板上的引文 |
| `--night` | `#271b16` | 夜褐 | 引文面板底、期号章底 |
| `<svg>` 叶尖高光 | `#c9c97c` | 嫩叶黄绿 | 24/32px 像素叶片高光 |

**成图色彩纯度：** 四张 PNG 都只有 **15 种精确颜色** = 11 个设计色 + 4 个 3.5% 奶油色扫描线叠在夜褐上的混色；**没有任何抗锯齿灰阶过渡色**。1x 头图主色：paper 67.572% / ink 9.159% / night 7.532% / gold 4.789% / rust 0.891% / bark 0.830% / cream 0.812% / ink-soft 0.738% / terra 0.060% / olive 0.023%。这使 1280×400 成图只有 **9.9 KB**。

### 3.2 两款 OFL 开源像素字体

| 字体 | 来源 | 许可证 | 封面角色 |
|---|---|---|---|
| **Press Start 2P** | `@fontsource/press-start-2p@6.0.0`（Google Fonts，OFL 1.1） | `assets/fonts/LICENSE-press-start-2p.txt` | 主标题 `LANNY WANG` 64px / 期号 `01` 24px / ISSUE、页脚链接、CTA 16px |
| **Fusion Pixel 12px Proportional zh_hans** | `TakWolf/fusion-pixel-font` v2026.11.10（OFL 1.1） | `assets/fonts/LICENSE-fusion-pixel.txt` | 全部中文点阵：栏目名 24px / 副标题 36px / 导语 24px / 引文题注 24px / 引文 48px |

全部为本地 woff2 `@font-face`，零网络字体。CDP `CSS.getPlatformFontsForNode` 实测：`.display / .issue__no / .link / .btn` 实际栅格化字体是 `Press Start 2P`；`.role / .intro / .kicker / .quote-label / .pull-quote` 实际栅格化字体是 `Fusion Pixel 12px Prop zh-Hans`，`isCustomFont = true`。字号只用整数倍：Press Start 16/24/64，Fusion Pixel 24/36/48，边缘保持硬像素，无模糊。

### 3.3 版式与像素细节

| 区块 | 头图 1280×400 实测 | Social 1280×640 |
|---|---|---|
| 外框 | 4px 墨色内框 `inset 0 0 0 4px #1f1813`；暖米纸纯色底 | 同左 |
| 内边距 | 上 28 / 左右 48 / 下 24 | 上 46 / 左右 48 / 下 46（更 airy 的海报留白） |
| 刊头 | 左：深褐方章里的 32px 手绘像素叶 + `PORTFOLIO · 个人作品集`；右：`ISSUE` + 金 on 墨的 `01` 期号章 + 4px 金影 | 同左，y46–86 |
| 顶部分隔 | 4px 高方块点线：墨色 8px 实 / 8px 空 | 同左，y94–98 |
| 左栏 | x48–748，宽 **700px** | 同左，垂直居中于 y222–397 |
| 主标题 | `LANNY WANG`，Press Start 2P 64px，字距 −1.92px，金影 `6px 6px 0 #e7ad4f`；实际字宽 620.8px | 同左 |
| 副标题 | `AI Agent · 开源工具 · 前端实验`，Fusion 36px / 46.8px，陶土红 `#a64b2d`，实际字宽 594.8px | 同左 |
| 导语 | `构建 AI Agent 与开源工具，也做一些前端实验。`，Fusion 24px / 36px，柔墨棕 `#4f3a2d`，实际字宽 536.5px | 同左 |
| 右栏引文面板 | x784–1232，**448×195.2px**，深褐 `#271b16` + 4px 墨框 + **8px 金色硬影** + 细微横向 CRT 扫描线；在 Hero y80–303 中上下各留 13.9px | y211.9–407.1，Hero y98–521 中垂直居中 |
| 引文内容 | 题注 `GITHUB BIO · 个人签名` 金 24px 居中；引文 `“人生何处 / 不青山”` 奶油白 48px / 57.6px 居中，两枚引号陶土橙 43.2px | 同左 |
| 页脚 | y303–376；4px 方块点线（树皮棕 4px 实 / 8px 空）；左 `GITHUB / @ZHISHI7U7` + 4px 树皮棕实线下划线；右金色 `VIEW GITHUB` 按钮，4px 墨描边 + 6px 墨硬影 | y521–594，底留 46px |
| 行 / 溢出 | 所有文字单行，全部 23+ 可见元素在画布内；`scrollWidth = clientWidth = 1280`，`scrollHeight = clientHeight` | 640 高同样零越界 |

页面没有任何圆角、模糊阴影、毛玻璃或平滑渐变；层次全部来自点阵字形、粗细描边、方块阴影与硬边错位。标题的金影、面板的金影、按钮的墨影、链接的实线下划线都是 **0 blur** 的纯偏移阴影。

### 3.4 对比度（WCAG 相对亮度）

| 前景 / 背景 | 对比度 | 判定 |
|---|---:|---|
| ink `#1f1813` / paper `#f3e8cf`（主标题等） | 14.40 : 1 | AAA ✅ |
| ink-soft / paper（导语） | 8.73 : 1 | AAA ✅ |
| bark / paper（栏目名） | 6.60 : 1 | AA ✅ |
| rust / paper（副标题 36px 大字） | 4.71 : 1 | AA ✅ |
| gold / night（引文题注） | 8.36 : 1 | AAA ✅ |
| cream / night（引文） | 14.96 : 1 | AAA ✅ |
| terra / night（引号） | 5.29 : 1 | AA ✅ |
| ink / gold（CTA 按钮） | 8.75 : 1 | AAA ✅ |
| gold / ink（期号 01） | 8.75 : 1 | AAA ✅ |

---

## 4. 交互与响应式（源文件可体验）

| 交互 | 实测 |
|---|---|
| CTA rest | 金底墨字、4px 墨框、6px 墨色硬投影、padding `15px 26px 14px` |
| CTA hover | 背景金 → 陶土橙 `#d27a4d`，整体 `translate(3px,3px)`，墨影由 6px 收到 3px，`steps(2)` 100ms 像素阶跃；移出复原 |
| CTA focus-visible | 键盘 Tab：4px 橄榄绿 outline，offset 4px，保持金底 rest |
| Link rest | 墨字 + 4px 树皮棕下划线（`box-shadow: 0 4px 0 #7a4129`） |
| Link hover | 文字与下划线一起变 rust，`steps(2)` 120ms；移出复原 |
| Link focus-visible | 4px 橄榄绿 outline，offset 4px |
| 减少动态 | `prefers-reduced-motion: reduce` 时按钮 / 链接 `transition-duration = 0s` |
| 导出模式 | `?export=1` 禁用过渡并固定 rest 状态，成图不包含 hover |
| 窄屏 | 390 → 缩放 `0.304688`，显示 390×121.88；768 → `0.6`，768×240；Social 390 → 390×195；全部无横向滚动 |
| 宽屏 | 1440 时 scale 1、居中 x=80，保持原生 1280×400 像素清晰 |
| 主题 | `color-scheme: light only`，系统暗色偏好下仍保持暖米纸像素卡 |

取证截图在 `screens/`：`state-rest.png`、`state-button-hover.png`、`state-button-focus-visible.png`、`state-link-hover.png`、`state-link-focus-visible.png`、`viewport-desktop-1440.png`、`viewport-mobile-390.png`、`viewport-social-390.png`、`audit-result.json`。

---

## 5. README：盆景移到底部

最终顺序（实测字符位置 0 → 1154）：

1. **封面** `dist/github-cover-pixel@2x.png`（像素风新图）
2. `## 你好，我是 Lanny Wang`
3. 简介段落
4. `### 最近在做的项目` + 5 个项目表 + 仓库列表链接
5. 居中签名「人生何处不青山。」
6. **最底部：git-bonsai 生长动画 GIF（宽 384）+ 题注 + 来源链接**

README 正文仍然只有个人主页内容，不含 StyleKit / 命令 / 技术说明。

---

## 6. 自动验收汇总（83 项）

| 分组 | 通过 |
|---|---:|
| 源码 / 字体资源（本地 woff2、OFL 许可证）/ README 顺序·封面·干净·盆景 / 自动化 | 11 |
| 布局（画布、留白、双栏、文字宽度、垂直居中、硬影不压线） | 12 |
| 色彩 + 对比度 | 4 |
| 字体（拉丁 / 中文 / 符号 / 真实加载与 CDP 栅格化） | 11 |
| 形状 + 像素语言（直角、零滤镜、硬阴影、点线、扫描线） | 6 |
| 组件、内容注入、可访问性 | 8 |
| 交互（Button 4 / Link 3） | 7 |
| 成图（四张尺寸体积 + 调色板 + 头图/Social 配色） | 15 |
| 响应式（头图 3）、主题 | 4 |
| Social 布局 3 / Social 令牌 1 / Social 响应式 1 | 5 |
| **合计** | **83 / 83** |

**成图硬指标**

| 指标 | 头图 1x | 头图 2x | Social 1x | Social 2x |
|---|---:|---:|---:|---:|
| 尺寸 | 1280×400 | 2560×800 | 1280×640 | 2560×1280 |
| 体积 | 9.9 KB | 20.5 KB | 11.4 KB | 25.4 KB |
| 精确颜色数 | 15 | 15 | 15 | 15 |
| paper 占比 | 67.572% | 67.572% | 79.498% | 79.498% |
| SHA-256 前缀…后缀 | `17fb8d68…793ac014` | `ac50c073…fd7214e1` | `2728ceda…684fc6a5` | `b5719d23…fdcc8128` |

**未验证边界：** 未在这里重新上传 GitHub 账号头像或改动 GitHub 资料；本次改版范围是主页封面成图、源文件与 README 布局。线上 GitHub 页面渲染在提交推送后用浏览器实际打开复核。
