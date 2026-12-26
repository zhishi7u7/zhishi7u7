# GitHub 封面 · StyleKit「编辑杂志风」适配与验收报告

> **验收结论：84 / 84 项通过，0 项失败。**
> **本次同步：署名 `Lanny Wang`（用户确认）＋ 真实 GitHub 账号 `@zhishi7u7`；页脚 handle、主页链接、主题副标题、导语、Pull Quote 与题注均已按公开 GitHub 主页信息更新，四张成图、取证截图与本报告指标全部重新生成，验收仍为 84 / 84。**
> 规范来源：<https://www.stylekit.top/api/design/editorial/design.md?locale=zh>
> 验收环境：macOS · Google Chrome 159（headless）· Playwright · Pillow 11.1，2026-12-26。
> 复现命令：`bash render.sh && python3 audit.py`（机器可读结果见 `screens/audit-result.json`）。

---

## 1. 交付清单

| 角色 | 文件 | 规格 | 体积 |
|---|---|---|---|
| **主交付 · GitHub 个人主页头图 @1x** | `dist/github-cover-editorial.png` | PNG · 1280 × 400（16:5）· RGB | 47,446 B（46.3 KB） |
| 主交付 · 高分屏 @2x | `dist/github-cover-editorial@2x.png` | PNG · 2560 × 800 · RGB | 105,312 B（102.8 KB） |
| **仓库 Social Preview（分享卡片）@1x** | `dist/github-social-preview-editorial.png` | PNG · 1280 × 640（2:1）· RGB | 49,593 B（48.4 KB） |
| Social Preview · @2x | `dist/github-social-preview-editorial@2x.png` | PNG · 2560 × 1280 · RGB | 110,457 B（107.9 KB） |
| 可交互源文件 | `index.html` | 设计令牌 + 语义结构 + 交互状态 + 响应式适配 | — |
| 文案配置 | `content.js` | 10 个文案字段 + 主页链接 | — |
| 导出脚本 | `render.sh` | 无头 Chrome 导出四个成图 | — |
| 验收脚本 | `audit.py` | 源码 / DOM / 成图三层自动验收，84 项断言 | — |
| 取证截图与结果 | `screens/` | 静止、hover、focus-visible、响应式、`audit-result.json` | — |

**主交付预览（1280 × 400）**

![编辑杂志风 GitHub 封面 1280×400](dist/github-cover-editorial.png)

**仓库 Social Preview 变体（1280 × 640）**

![编辑杂志风仓库分享封面 1280×640](dist/github-social-preview-editorial.png)

---

## 2. 改造思路：把 GitHub 封面当成一页杂志来排

规范的核心句是：**「暖米纸上的衬线杂志版面，秩序来自留白与一条发丝线，而不是分栏装饰。」** 因此这一版没有用任何插画、徽章墙、渐变卡片或动效素材，表现力全部来自字号级差、衬线字形、字距与留白。

| 版面角色 | 对应到封面上的元素 | 杂志语义 |
|---|---|---|
| 刊头 Masthead | 左上 `— PORTFOLIO · 个人作品集`；右上 `ISSUE 01`（数字用衬线） | 栏目名与期号 |
| 封面主标题 | `Lanny Wang` — Georgia 72px / 400 / 1.05 / −0.02em | 封面人物 / 刊名级 Display |
| 副标题 | `AI Agent · 开源工具 · 前端实验` — 衬线斜体 28px / 1.3 | 方向标签（概括自公开仓库主题），斜体只出现在这里与引文 |
| 导语 | `构建 AI Agent 与开源工具，也做一些前端实验。` — 无衬线 16px / 1.7 石墨色 | 正文，承担功能性阅读 |
| 封面特稿 | 右侧 Pull Quote：「人生何处 / 不青山。」衬线斜体 36px / 1.3，左 2px 墨黑竖线，陈玫色引号 | 引自本人公开 GitHub 签名 `人生何处不青山`，题注 `GITHUB BIO · 个人签名` —— 全图唯一暖色与情绪落点 |
| 页脚 Colophon | 左侧 `GITHUB / @ZHISHI7U7` 下划线链接；右侧 `VIEW GITHUB` 反色直角按钮 | 版权页 / 行动号召 |
| 结构线 | 刊头下 1px 发丝线、页脚上 1px 发丝线、引文左 2px 竖线、Section Label 前 24px 横线 | 只用线，不用阴影、圆角、底色块 |

**关于 Imagery 的适配决策：** 规范偏好低饱和暖调摄影，并明确「不使用插画、图形纹样与图标系统」。本次没有提供任何真实人物 / 项目照片，按 Implementation Contract「只依据真实内容，不编造」，没有用 AI 配图或装饰插画冒充摄影，而是采用纯字体的编辑部封面（Kinfolk / The Gentlewoman 式 typographic cover），把 45/55 分栏的右侧 55% 留给整版 Pull Quote。这是对规范的收束，而不是引入规范外元素。

**双尺寸：** 主交付是个人主页 README 顶部头图 16:5；同一套代码通过 `?size=social` 切换为 GitHub 仓库 Social Preview 官方推荐的 2:1（1280 × 640）。Social 变体只把上下内边距从 32px 升到 48px 间距令牌，其余令牌完全不变，主区在更高的纸面上垂直居中，留白更从容。

---

## 3. 完整风格规范逐项落地

### 3.1 Colors —— 只允许四个令牌，靠透明度分层次

| 令牌 | 规范值 | 封面中的实际用途 | 验收 |
|---|---|---|---|
| `--color-ink` | `#1c1c1c` | 主标题、副标题、引文、期号数字、按钮底、引文竖线、下划线 | ✅ 计算值 `rgb(28,28,28)`，非纯黑 |
| `--color-paper` | `#f9f8f6` | 画布唯一底色；反色按钮上的文字 | ✅ 四角像素精确为 `(249,248,246)`，非冷白 |
| `--color-graphite` | `#6b7280` | 栏目标签、期号标签、导语、题注 | ✅ 仅辅文使用；对纸底 4.55:1 |
| `--color-mauve` | `#816d70` | **只用于两枚引号** `“ ”`；`::selection` 选中态 | ✅ 静态页面仅 `.quote-mark--open/--close` 两处文字色，无背景填充 |
| `rgba(28,28,28,0.1)` | 墨黑 /10 | 刊头下 1px 发丝线、页脚上 1px 发丝线 | ✅ 由 ink token 派生，不引入新颜色 |

**陈玫色 2% 面积上限（实测像素）：**

| 成图 | 纯 `#816d70` 像素 | 含抗锯齿过渡包络 | 占一屏比例 | 上限 |
|---|---:|---:|---:|---:|
| 头图 1280 × 400 | 135 px | 266 px | **0.052%** | 2% ✅ |
| 头图 @2x 2560 × 800 | 709 px | 991 px | **0.0484%** | 2% ✅ |
| Social 1280 × 640 | 135 px | 266 px | **0.0325%** | 2% ✅ |
| Social @2x 2560 × 1280 | 709 px | 991 px | **0.0302%** | 2% ✅ |

**成图色彩纯度：** 头图 1x 的 512,000 个像素中 `paper` 94.187% / `ink` 2.843% / `graphite` 0.0621%；其余全部为这三种墨色与纸色、或陈玫色引号的抗锯齿混合；对允许色轴的杂色像素 **0.0%**。全页计算样式只出现规范四色，无第五种颜色。

**对比度（WCAG 相对亮度计算）：**

| 前景 / 背景 | 对比度 | 结论 |
|---|---:|---|
| ink `#1c1c1c` / paper `#f9f8f6` | **16.06 : 1** | AAA 正文 ✅ |
| graphite `#6b7280` / paper | **4.55 : 1** | AA 正文 ✅ |
| mauve `#816d70` / paper（54px 大号引号） | **4.54 : 1** | 超 AA 大号 3:1，亦达 AA 正文 4.5:1 ✅ |
| paper 文字 / ink 按钮底 | **16.06 : 1** | AAA ✅ |

### 3.2 Typography —— 衬线是识别核心，无衬线只做功能文本

**计算样式实测：**

| 角色 | 元素 | 字体栈 | 字重 | 字号 | 行高 | 字距 / 样式 | 颜色 |
|---|---|---|---|---:|---|---|---|
| display | `h1.display` | Georgia → Times New Roman → Songti SC | 400 | **72px** | **1.05**（75.6px） | **−0.02em**（−1.44px） | ink |
| subheading（副标题） | `.role` | 同上 | 400 | **28px** | **1.3**（36.4px） | *italic* | ink |
| pull quote | `.pull-quote` | 同上 | 400 | **36px**（规范 28–36 上限） | **1.3**（46.8px） | *italic* | ink |
| 引号 | `.quote-mark` | Georgia | 400 | **54px = 36 × 1.5** | 不撑行高 | normal | **mauve** |
| body-lg（导语） | `.intro` | Inter → system-ui → PingFang SC | 400 | **16px** | **1.7**（27.2px） | normal | graphite |
| 期号数字 | `.issue__no` | **Georgia** | 400 | 28px | 1.3 | — | ink |
| label（全部标签 / 链接 / 按钮） | `.label` | Inter → system-ui → SF / PingFang | **500** | **12px** | **1.4**（16.8px） | **0.2em**（2.4px）· uppercase | graphite 或 ink |

- **字重受控：** DOM 中实际使用的字重只有 `400` 与 `500`；所有衬线元素（display / role / quote / issue number）均为 `400`，没有把标题加粗成 700 的无衬线或粗衬线。`--font-weight-bold: 700` 仅作为规范令牌保留，未使用。
- **斜体受控：** 仅 `.role`（副标题）与 `.pull-quote`（引文及其内联文字）计算为 italic；标题、导语、期号、标签、链接、按钮均为 normal。中文斜体由 Songti SC 合成倾斜，与 Georgia 斜体英文自然混排。
- **数字衬线：** 页面上唯一的数字「01」经 Chromium CSS.getPlatformFontsForNode 确认由 **Georgia** 渲染 2 个字形，未使用无衬线数字。

**真实渲染字体（不是只看 CSS 声明，CDP `CSS.getPlatformFontsForNode` 取证）：**

| 元素 | 实际栅格化字体 | 是否自定义 / 网络字体 |
|---|---|---|
| `Lanny Wang`（display） | Georgia × 10 glyphs | 否 |
| 副标题 | Georgia × 14 + Songti SC × 8（中文） | 否 |
| 导语 | PingFang SC × 17 + `.SF NS` × 10（拉丁 / 数字 / 空格） | 否 |
| `01` 期号 | Georgia × 2 | 否 |
| 标签 / 题注 | `.SF NS`（拉丁）+ PingFang SC（中文） | 否 |
| 链接 / 按钮 | `.SF NS` | 否 |
| 引文正文 | Georgia × 2（标点/空格）+ Songti SC × 7 | 否 |
| 引号 | Georgia | 否 |

全部来自规范给出的替代字体栈，零网络字体、零 `@font-face`、零外部图片。Georgia 与 Songti SC 的系统级衬线质感是这版能成立的关键：拉丁大字、中文斜体、中文引文均由衬线承担。

### 3.3 Spacing & Layout —— 8px 基数、1200 上限、45/55 Hero

| 规范项 | 规范要求 | 头图 1280×400 实测 | Social 1280×640 实测 |
|---|---|---|---|
| 画布 | GitHub Profile Header 常用 1280×400 | 1280 × 400 ✅ | 1280 × 640（2:1）✅ |
| 容器 | 单栏 max 1200px | 左右各 48 → 内容宽 **1184px ≤ 1200px**，等效 1200 容器居中 | 同左 |
| 外边距 | 桌面容器内边距 24–48px，8px 基数 | 左右 48 / 上下 32，全部 ∈ 间距令牌 | 四边均 **48px** |
| Hero 分栏 | 左文字 45% / 右 55%，栏间距 48px | 左 **511.2px（45.00%）** + gap **48px** + 右 **624.8px（55.00%）** = 1184px ✅ | 同为 511.2 / 48 / 624.8 ✅ |
| 阅读宽度 | 正文 ≤ 34em（16px × 34 = 544px） | 导语容器 511.2px，实际 1 行 27.2px 高 ✅ | 同左 |
| 区块留白 | 区块间距 ≥ 96px，airy | 单幅封面只有一个 Hero 区块；上下以发丝线分区，Hero 净高 214.8px，内容垂直居中，左栏上下各余约 21.8px、右栏上下各余约 12.2px | Hero 净高 **422.8px**，上下大量呼吸留白 |
| 元素间距 | 8 / 16 / 24 / 32 / 48 / 64 … | 标题→副标题 16，副标题→导语 16，题注上 16，栏距 48，引文 padding 32/24，CTA padding 16/32 ✅ | 同左 |
| 溢出 / 裁切 | 无意外横向溢出、不遮挡 | 23 个可见元素全部落在安全区；`scrollWidth = clientWidth = 1280`，`scrollHeight = clientHeight = 400`；Hero 底 300.2 = 页脚顶 300.2，不重叠 ✅ | 同样 0 越界，scroll = 1280×640 ✅ |
| 层级关系 | 不堆叠元素，宁可留白 | 全图只有：刊头、主标题组、一条 Pull Quote、页脚两个动作；无 badge、无统计卡、无装饰图形 ✅ | 同左且更空 |

**窄屏 / 宽屏适配（源文件在浏览器中打开时）：** 封面始终是 1280 宽的像素级设计画布，用整体等比缩放适配容器，不重排、不改变字体比例。

| 视口 | 实测 | 结论 |
|---|---|---|
| 390 × 844（手机）头图 | 缩放矩阵 `0.304688`，显示 390 × 121.88，stage 高 122，`scrollWidth = 390` | 无横向滚动 ✅ |
| 390 × 844 Social | 显示 390 × 195，无横向滚动 | 等比完整可见 ✅ |
| 768 × 1024（平板） | 缩放 `0.6`，显示 768 × 240 | ✅ |
| 1440 × 900（桌面宽屏） | scale 1，`transform: none`，画布居中 x = 80，保持 1280 × 400 原生清晰度 | ✅ |

屏幕预览：`screens/viewport-desktop-1440.png`、`screens/viewport-mobile-390.png`、`screens/viewport-social-390.png`。

### 3.4 Surfaces / Elevation / Border Radius —— 零阴影、零圆角、零渐变

| 规范禁令 | 运行时实测（全部元素 + ::before/::after） |
|---|---|
| 不用阴影表达层次 | `box-shadow` 非 none：**0 个**；`text-shadow`：**0 个**；`filter`：**0 个** |
| 不用任何圆角（卡片 / 按钮 / 输入框 / 图片） | 全页 `border-radius` 取值集合 = `{0px}`；唯一声明 `border-radius: var(--radius-buttons)` 解析为 0 |
| 不用渐变 | `background-image` 非 none：**0 个**；CSS 中无 `gradient(`、无 `backdrop-filter` |
| 不用背景图案 / 装饰几何 | `.cover` 背景为纯色 `rgb(249,248,246)`，`background-image: none`；没有纹理、噪点、网格、光斑 |
| 深度只来自留白与 1px 线 | 全部线条：刊头下 `1px rgba(28,28,28,.1)`、页脚上 `1px rgba(28,28,28,.1)`、引文左 `2px solid #1c1c1c`、Section Label 前 `24×1px #1c1c1c`、按钮描边 `1px solid #1c1c1c`、链接下划线 `1px currentColor` |
| 不用纯黑 / 冷白 | 只使用 `#1c1c1c` / `#f9f8f6`，CSS 与成图均无 `#000` `#fff` `#0a0a0a` `#fafafa` |

### 3.5 Components —— 规范组件在封面中的落位

| 规范组件 | 是否使用 | 实现与实测 |
|---|---|---|
| **Contrast Lockup Button** | ✅ 页脚 CTA `VIEW GITHUB` | rest：ink 填充、paper 文字、1px ink 描边、直角、padding **16px 32px**、12px/500/0.2em 全大写。hover：300ms 后计算值变为 bg `rgb(249,248,246)`、color `rgb(28,28,28)`、边框仍 ink，过渡 `background-color 0.2s, color 0.2s`；移出恢复。focus-visible（键盘 Tab）：`outline: 2px solid rgb(28,28,28)`、offset 2px，rest 反色不变。 |
| **Underline Text Link** | ✅ 页脚 `GITHUB / @ZHISHI7U7` | rest：无填充无边框，`::after` 为 `1px × 100%` 当前色线，`scaleX(0)`，transform-origin 在右。hover 650ms 后：`matrix(1,0,0,1,0,0)`，origin `0px`（从左展开），过渡 `transform 0.5s cubic-bezier(0.16, 1, 0.3, 1)`；移出 700ms 后收回 `matrix(0,…)`。focus-visible：2px ink outline、offset 4px、下划线保持 `scaleX(0)`。 |
| **Section Label** | ✅ 左上栏目名；另题注 / 期号标签同用 label 体系 | `::before` 实测宽 **24px**、高 **1px**、背景 `rgb(28,28,28)`，flex gap **12px**；文字 graphite、12px、500、字距 2.4px、行高 16.8px、uppercase。 |
| **Pull Quote** | ✅ 右栏 55% 个人签名 | padding **32px 24px**；border-left **2px solid rgb(28,28,28)**；衬线斜体 400 / **36px** / **1.3**（46.8px）；引号陈玫色 **54px = 正文 ×1.5**；引文两行「人生何处 / 不青山」，题注 `GITHUB BIO · 个人签名` 从 x=633.2 起与正文第二行严格左对齐（2px 线 + 24px 缩进）。 |
| **Hairline Card** | — 未实例化（封面没有文章列表 / 卡片） | 其发丝线语言以 ink/10 1px 用于刊头与页脚分隔；不为凑组件而增加卡片堆叠，符合「宁可多留一屏白」。 |

**交互态取证截图：** `screens/state-rest.png`、`state-button-hover.png`、`state-button-focus-visible.png`、`state-link-hover.png`、`state-link-focus-visible.png`。静态 PNG 由 `?export=1` 导出，强制禁用 transition、固定 rest 状态，不会把悬停样式带进成图。

**减少动态效果：** `prefers-reduced-motion: reduce` 上下文实测按钮 `transition-duration: 0s`、链接 `::after` `transition-duration: 0s`，状态切换瞬时完成。封面本身没有任何自动播放动画、GIF 或闪烁。

### 3.6 Do's and Don'ts 对照

| 规范条目 | 落地证据 | 判定 |
|---|---|---|
| Do 标题衬线、正文无衬线，成对出现 | `h1` Georgia 72；副标题 / 引文 Songti SC 衬线；导语 PingFang SC 无衬线；标签 SF 无衬线 | ✅ |
| Do 用透明度构建灰度，不引入新颜色 | ink/10 发丝线；灰阶仅 graphite，或 ink 的透明度派生（`--ink-60/--ink-40` 令牌备用）；全页仅四色 | ✅ |
| Do 区块间距 ≥96px，容器内边距 24–48 | 单 Hero 封面；外边距 48/32（Social 48），主区与页脚间距充足；未出现 <96px 的多个文章区块 | ✅ |
| Do 标签 12px 全大写 0.2em，不加粗 | 6 处标签计算值全部 12px / 500 / 2.4px / uppercase | ✅ |
| Do 斜体只用于副标题与引文 | 仅 `.role`、`.pull-quote`（含内联文字）italic | ✅ |
| Do 交互只用下划线展开与颜色反转，500ms 上下 | Link 500ms 下划线展开；Button 200ms（规范按钮 200ms）颜色反转；无其它动效 | ✅ |
| Don't 其它彩色强调，陈玫仅引号 / 选中，≤2% | 成图陈玫包络 0.052%（头图）/ 0.0325%（Social）；其余均黑灰纸色 | ✅ |
| Don't 阴影表达层次 | 所有元素及伪元素 shadow/text-shadow/filter 均 none | ✅ |
| Don't 纯黑 / 冷白主色 | 仅 #1c1c1c / #f9f8f6 | ✅ |
| Don't 标题用无衬线 | Display、副标题、引文、期号数字均衬线；按钮 / 标签才无衬线 | ✅ |
| Don't 任何圆角 | 全部计算值 0px | ✅ |
| Don't 渐变、背景图案、装饰几何 | backgroundImage 全 none；纯色 paper；无伪装饰元素 | ✅ |
| Don't 堆叠元素 | 仅必要层级，无图标、无徽章墙、无卡片堆叠 | ✅ |
| Imagery：摄影为主，不用插画 / 纹样 / 图标 | 未使用任何插画、纹样、图标；无真实照片输入时不伪造，采用纯字体 editorial 版面（见 §2 说明） | ✅（有边界的适配） |

### 3.7 主题

规范 **Theme: light**。源文件声明 `color-scheme: light only`；在 `prefers-color-scheme: dark` 的系统偏好下实测 `.cover` 仍为 `rgb(249,248,246)` 纸底 + `rgb(28,28,28)` 墨字。GitHub 暗色主题下这张暖米纸图会作为浅色「印刷页」出现，这是编辑杂志风的身份，不擅自反色破坏陈玫与纸感。嵌入 GitHub 时也不需要 `<picture>` 双版本。

---

## 4. 验收执行结果

### 4.1 自动验收分组汇总（共 84 项）

| 分组 | 通过 | 失败 |
|---|---:|---:|
| 源码静态（令牌 / 禁项 / 无外链 / 陈玫用途） | 6 | 0 |
| 布局（画布、溢出、留白、45/55、间距） | 9 | 0 |
| 色彩（令牌、颜色集合、陈玫专用、对比度） | 9 | 0 |
| 字体（各级字号行高字距、字重、斜体、字体回退、真实字体） | 11 | 0 |
| 形状（圆角、阴影、渐变、发丝线、纯色背景） | 5 | 0 |
| 组件 · Section Label / Pull Quote / Button / Link | 5 | 0 |
| 交互 · Button hover / restore / focus-visible | 3 | 0 |
| 交互 · Link hover / restore / focus-visible | 3 | 0 |
| 可访问性（reduced-motion、语义、可读名称、本地零请求） | 4 | 0 |
| 响应式（390 / 768 / 1440） | 3 | 0 |
| 主题（暗色系统偏好下保持 light） | 1 | 0 |
| 内容（配置注入、真实账号同步） | 2 | 0 |
| 成图 · 头图 1x / @2x | 9 | 0 |
| 成图 · Social 1x / @2x | 7 | 0 |
| Social · 布局 / 令牌 / 响应式 | 7 | 0 |
| **合计** | **84** | **0** |

### 4.2 成图硬指标

| 指标 | 头图 1280×400 | 头图 @2x | Social 1280×640 | Social @2x |
|---|---:|---:|---:|---:|
| 格式 / 模式 | PNG / RGB | PNG / RGB | PNG / RGB | PNG / RGB |
| 像素尺寸 | 1280×400 | 2560×800 | 1280×640 | 2560×1280 |
| 文件体积 | 46.3 KB | 102.8 KB | 48.4 KB | 107.9 KB |
| 体积门槛 | <1MB ✅ | <1MB ✅ | <1MB（Social 硬上限）✅ | <1MB ✅ |
| 底色四角 | `#f9f8f6` ✅ | `#f9f8f6` ✅ | `#f9f8f6` ✅ | `#f9f8f6` ✅ |
| paper 像素占比 | 94.187% | 94.813% | 96.367% | 96.758% |
| 非规范色轴杂色 | 0.0% | 0.0% | 0.0% | 0.0% |
| 陈玫包络面积 | 0.052% | 0.0484% | 0.0325% | 0.0302% |
| SHA-256 | `dddec830…d53f57aa` | `97f26579…6f0787df` | `8431c115…3ee87c7d` | `9841c8e0…83facb5b` |

四张成图均由 Chrome 以 sRGB、设备缩放 1 或 2 导出，无后期调色、无压缩失真、无第三方水印。1440 宽桌面预览取证见 `screens/viewport-desktop-1440.png`；390 宽手机预览见 `screens/viewport-mobile-390.png` 与 `screens/viewport-social-390.png`。

### 4.3 人工视觉复核

除自动断言外，对 1x 头图原图、900px 宽的 GitHub 实际显示尺度预览、引文与左侧局部放大、Social 1x 原图，以及五张交互态截图逐张查看：

- 标题 `Lanny Wang` 基线与字面完整，未被裁切，字面宽度在 45% 左栏内舒展且留有余量；Georgia 的 L 与 W 大写字重与纸感克制，72px 在 900px 显示宽度下仍是最强视觉锚点。
- 副标题中英文混排——Georgia 斜体英文 + Songti SC 倾斜中文——字面高度协调，石墨色导语一行收束，不换行、不显拥挤。
- 引号陈玫色只在两处小面积出现，起到「印刷套色」的点睛作用，不抢正文；闭合引号位于句号之后，版面自然收口。
- 右侧 55% 大量留白与左上刊头、右下黑色 CTA 形成对角平衡；页脚细线与两条竖线一起构成秩序，没有需要靠阴影或圆角补足的地方。
- hover 按钮反色为纸底墨字、focus 外框清晰可见；链接 hover 下划线从左展开；所有交互态均不改变版面几何。

---

## 5. 信息同步与确认状态

按照规范的 Implementation Contract：「以用户请求中的真实内容为依据，只实施指定范围；标明缺失的业务信息，不编造数据或能力。」本次同步的规则是：**用户明确提供的事实优先；其余只采用其公开 GitHub 主页上可核实的信息，或由公开仓库主题做出的概括；不编造履历、指标或能力。**

| 字段 | 当前值 | 来源 / 状态 |
|---|---|---|
| `nameLatin` | `Lanny Wang` | ✅ 用户明确提供（2026-12-26 更正）；主标题、`h1` aria-label、封面 aria-label、文档标题、四张成图全部已更新 |
| `nameHan` | `""`（空字符串） | 用户未提供中文署名，留空；`h1` 无障碍名称回退为 `Lanny Wang`，封面不显示中文名 |
| `linkLabel` | `GitHub / @zhishi7u7` | ✅ 来自 `gh api user` 的已登录公开账号 `login = zhishi7u7`；页脚显示并由 CSS 转为大写 `@ZHISHI7U7` |
| `profileUrl` | `https://github.com/zhishi7u7` | ✅ 公开 GitHub 主页；页脚链接与 `VIEW GITHUB` 按钮的 `href` 均指向它 |
| `role` | `AI Agent · 开源工具 · 前端实验` | ✅ 取自公开仓库主题的概括：`self-evolving-agent`、`SalesPilot`、`agent-api-kit`、`ReimburseGuard` 等 AI Agent / 工具项目，`frontend-system` 等前端项目，`dsh-*`、`awesome-dsh-plugin`、`kaogong-mianshi` 等开源插件 / 技能包。它是方向标签，不是职级或任职声明 |
| `intro` | `构建 AI Agent 与开源工具，也做一些前端实验。` | ✅ 对上述公开仓库事实的中性概括，未声称任何成果指标 |
| `quoteLine1` | `人生何处` | ✅ 引文取自该 GitHub 账号公开签名 `bio = 人生何处不青山` 的前四字；仅做分行排版，不改字 |
| `quoteLine2` | `不青山` | ✅ 签名的后三字；与上一行连读为 `人生何处不青山` |
| `quoteNote` | `GitHub Bio · 个人签名` | ✅ 标明引文出处是本人 GitHub 签名，不冒充名家语录或第三方引文 |
| `kicker` / `issue` / `ctaLabel` | `Portfolio · 个人作品集` / `01` / `View GitHub` | 通用版式栏目名、期号与按钮文案，不含个人事实声明 |

**后续修改方式：** 编辑 `content.js` 对应字段 → `bash render.sh` 重新导出 → `python3 audit.py` 复核。只改文案不改令牌即可保持本报告全部设计结论；自动验收会检查是否仍落在安全区且不重叠。

---

## 6. 如何发布到 GitHub

1. **个人主页头图：** 把 `dist/github-cover-editorial@2x.png`（或 1x）复制到你的 `用户名/用户名` 公开仓库的 `assets/`，在 `README.md` 顶部加入：

   ```html
   <p align="center">
     <img src="assets/github-cover-editorial.png"
          alt="Lanny Wang — AI Agent、开源工具与前端实验。人生何处不青山。"
          width="100%">
   </p>
   ```

   记得同步 `alt` 里的姓名、身份与标语。GitHub 会把 1280px 宽图缩到约 900px 的内容栏显示，本图已验证在 900px 宽下标题、导语、引文、CTA 均清晰。
2. **仓库分享封面：** 打开目标仓库 → **Settings** → **Social preview** → **Edit** → 上传 `dist/github-social-preview-editorial.png`（1280×640，48.4KB，远小于 1MB 上限）。
3. 上传后建议强刷页面或等待链接卡片缓存刷新再检查实际预览。

---

## 7. 已验证 / 未验证边界

**已实际运行并验证：** `render.sh` 四次无头导出；`audit.py` 84 项断言全过；Chromium 计算样式、CDP 平台字体、鼠标 hover、键盘 Tab focus-visible、`prefers-reduced-motion`、暗色系统偏好、390 / 768 / 1440 视口；四张 PNG 的尺寸、体积、像素色彩、陈玫面积、对比度；1x/2x 成图不含 hover 态。

**未验证 / 环境相关：**

- 身份与文案的边界：署名 **Lanny Wang** 由用户明确提供；账号、公开签名、仓库主题来自该 GitHub 账号的公开信息。`role` 是对公开仓库方向的中性概括而非雇主 / 职级声明，`intro` 未包含任何量化成果；如果本人希望换一种自我描述，只需修改 `content.js` 并重新导出。
- 没有你的 GitHub 账号授权，也没有收到「上传 / 提交 / 推送」指令，因此**没有实际上传到 GitHub，也没有创建 git 提交或推送**；GitHub 线上渲染与 Social Preview 缓存刷新未实测。
- 拉丁衬线在 macOS 用 Georgia、中文衬线用 Songti SC、中文无衬线用 PingFang SC、拉丁无衬线用系统 SF；这是规范列出的替代字体在本机的真实回退。若在 Windows / Linux 重新运行 `render.sh` 而未安装对应字体，回退字形可能不同。**直接使用已导出的 PNG 不受影响**，因为字形已经栅格化。
- 头像照片、真实项目截图、个人履历与数据均未提供，本版未编造也未使用；若后续要加入真实摄影，需要另做一次含图像素材的 45/55 hero 适配与重新验收。
- 按钮与链接的 hover / focus 仅存在于可交互的 `index.html` 源文件；GitHub README 的静态 PNG 不承载交互，这是静态封面的预期行为。
