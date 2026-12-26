# 青山农场 · 像素封面验收报告

- 生成时间：2026-12-26 18:02 CST
- 验收结果：**80 / 80 通过**，全部通过。
- 运行方式：`bash render.sh && python3 audit.py`
- 详细机器可读结果：`screens/audit-result.json`

## 成品规格

| 文件 | 尺寸 | 体积 | 颜色数 |
|---|---|---:|---:|
| `dist/github-cover-pixel.png` | 1280 × 400 | 30.7 KB | 757 |
| `dist/github-cover-pixel@2x.png` | 2560 × 800 | 47.3 KB | 806 |
| `dist/github-social-preview-pixel.png` | 1280 × 640 | 35.4 KB | 794 |
| `dist/github-social-preview-pixel@2x.png` | 2560 × 1280 | 55.8 KB | 833 |
| `dist/projects-title.png` | 1280 × 104 | 2.3 KB | 11 |
| `dist/projects-title@2x.png` | 2560 × 208 | 4.3 KB | 11 |
| `dist/project-salespilot.png` | 1280 × 156 | 3.6 KB | 13 |
| `dist/project-salespilot@2x.png` | 2560 × 312 | 6.8 KB | 13 |
| `dist/project-self-evolving-agent.png` | 1280 × 156 | 3.8 KB | 14 |
| `dist/project-self-evolving-agent@2x.png` | 2560 × 312 | 7.0 KB | 14 |
| `dist/project-reimburseguard-agent.png` | 1280 × 156 | 4.0 KB | 12 |
| `dist/project-reimburseguard-agent@2x.png` | 2560 × 312 | 7.3 KB | 12 |
| `dist/projects-more.png` | 1280 × 96 | 1.5 KB | 5 |
| `dist/projects-more@2x.png` | 2560 × 192 | 3.4 KB | 5 |

## 验收明细

### 源码（6/6）

- **PASS** · 设计令牌完整（天空 / 墨色 / 木头 / 羊皮纸 / 锈红 / 金 / 叶绿）
- **PASS** · 画面为硬边像素风：未使用 blur / backdrop-filter / drop-shadow
- **PASS** · 没有远程样式 / 脚本 / 图片 / 字体依赖
- **PASS** · 场景为独立 Canvas 脚本，尺寸为 320×100 / 320×160 低分辨率像素画布
- **PASS** · 文案集中在 content.js，包含预期的全部字段
- **PASS** · 当前主文件不含旧版设计名称或旧文案

### 像素任务板（4/4）

- **PASS** · 沿用农场封面的墨色 / 深木 / 羊皮纸 / 金 / 叶绿令牌
- **PASS** · 本地复用 Press Start 2P + Fusion Pixel woff2，无远程资源
- **PASS** · 五段模板：栏目标题 + 三张项目任务卡 + 更多项目按钮
- **PASS** · 卡片直角、硬偏移阴影；标题 Press Start 2P 32px、中文说明 Fusion Pixel 24px

### 字体资源（2/2）

- **PASS** · Press Start 2P（拉丁标题）与 Fusion Pixel（中文）本地随仓库分发
- **PASS** · 两款字体均附 SIL OFL 许可证，@font-face 使用本地相对路径

### README（7/7）

- **PASS** · 封面 → 问候 → 像素任务板标题 → 三张任务卡 → 更多项目 → 签名 → 像素小镇 → 六行诗
- **PASS** · 顶部封面仍引用 2x 成图，并写有有效的 alt 描述
- **PASS** · 封面整图包裹 CTA 目标链接（README 图片没有独立热点，整图可点才有实际跳转）
- **PASS** · 只保留前三个项目；每张任务卡整图可点并指向对应仓库，alt 与源码文案一致
- **PASS** · 像素任务板标题与「更多项目 → 我的仓库列表」按钮图片已接入，按钮整图链接至仓库列表
- **PASS** · 主页正文干净：无技术命令、代码块、验收报告或脚本引用
- **PASS** · git-village 像素小镇位于全页最底部，不锁 width；题注改为六行诗，旧宣传句与来源链接已移除

### 自动化（1/1）

- **PASS** · git-village 工作流：每日定时 + 手动触发、contents: write、固定提交 SHA

### 安全（1/1）

- **PASS** · 当前生效源文件不含本机绝对路径、真实密钥或私钥块

### 导出脚本（1/1）

- **PASS** · render.sh 导出 1x/2x 头图、社交预览与像素任务板（标题 / 3 卡 / 更多按钮）共 14 张到 dist/

### 头图（16/16）

- **PASS** · 画布与封面尺寸：1280×400，Canvas 320×100
- **PASS** · 低分辨率画布逐像素整倍放大，image-rendering 为 pixelated
- **PASS** · Canvas 完全不透明且颜色数量充足（薄雾、天空、山、农田全部绘制）
- **PASS** · 两款本地像素字体均已加载
- **PASS** · 标题主字体为 Press Start 2P，中文说明为 Fusion Pixel
- **PASS** · 标题三层文字一致，可访问名称与 content.js 同步
- **PASS** · 标题为奶油金渐变字面 + 深色硬描边 + 木质立体投影
- **PASS** · content.js 字段齐全、可见文案非空、profileUrl 与 ctaUrl 均为有效链接
- **PASS** · 页面可见文案全部来自 content.js
- **PASS** · 双链接分工明确：左侧去 GitHub 主页，右侧 CTA 去独立目标；均为新标签打开
- **PASS** · 无横向或纵向溢出，封面内部内容完整落在画布内
- **PASS** · 标题与简介牌水平居中（误差 < 0.8px）
- **PASS** · 自上而下留白节奏：小标题 → 大标题 → 简介牌，无重叠
- **PASS** · 简介牌位于农场画面上方，不遮挡主体建筑
- **PASS** · 底部 HUD 三段信息（GitHub / 签名 / 按钮）互不重叠且居中分布
- **PASS** · 头图（1280×400）HUD 高 56px，贴底 344→400

### 交互态（3/3）

- **PASS** · 默认态：链接为浅金、按钮为暖金
- **PASS** · hover：链接变亮金并改下划线，按钮变亮、下沉 2px、阴影缩短
- **PASS** · 键盘 Tab：链接 → 按钮，二者均出现 3px 嫩绿 focus-visible 描边

### 社交预览（16/16）

- **PASS** · 画布与封面尺寸：1280×640，Canvas 320×160
- **PASS** · 低分辨率画布逐像素整倍放大，image-rendering 为 pixelated
- **PASS** · Canvas 完全不透明且颜色数量充足（薄雾、天空、山、农田全部绘制）
- **PASS** · 两款本地像素字体均已加载
- **PASS** · 标题主字体为 Press Start 2P，中文说明为 Fusion Pixel
- **PASS** · 标题三层文字一致，可访问名称与 content.js 同步
- **PASS** · 标题为奶油金渐变字面 + 深色硬描边 + 木质立体投影
- **PASS** · content.js 字段齐全、可见文案非空、profileUrl 与 ctaUrl 均为有效链接
- **PASS** · 页面可见文案全部来自 content.js
- **PASS** · 双链接分工明确：左侧去 GitHub 主页，右侧 CTA 去独立目标；均为新标签打开
- **PASS** · 无横向或纵向溢出，封面内部内容完整落在画布内
- **PASS** · 标题与简介牌水平居中（误差 < 0.8px）
- **PASS** · 自上而下留白节奏：小标题 → 大标题 → 简介牌，无重叠
- **PASS** · 简介牌位于农场画面上方，不遮挡主体建筑
- **PASS** · 底部 HUD 三段信息（GitHub / 签名 / 按钮）互不重叠且居中分布
- **PASS** · 社交预览（1280×640）使用独立加长画布并启用 cover--social 布局

### 响应式（4/4）

- **PASS** · README 846px 展示宽度：等比缩放到 846×264，无横向滚动
- **PASS** · 1440px 宽屏：1280px 封面水平居中，两侧为深色留白
- **PASS** · 移动端 390px：封面等比缩放为 390×122，无横向滚动
- **PASS** · 移动端社交预览 390px：缩放为 390×195，无横向滚动

### 导出 PNG（5/5）

- **PASS** · github-cover-pixel.png：1280×400 RGB，体积 30.7KB，757 色
- **PASS** · github-cover-pixel@2x.png：2560×800 RGB，体积 47.3KB，806 色
- **PASS** · github-social-preview-pixel.png：1280×640 RGB，体积 35.4KB，794 色
- **PASS** · github-social-preview-pixel@2x.png：2560×1280 RGB，体积 55.8KB，833 色
- **PASS** · @2x 文件严格为 @1x 的两倍边长（高分屏导出正确）

### 像素任务板 PNG（11/11）

- **PASS** · projects-title.png：1280×104 RGBA 透明底、11 色、2.3KB、无半透明抗锯齿
- **PASS** · projects-title@2x.png：2560×208 RGBA 透明底、11 色、4.3KB、无半透明抗锯齿
- **PASS** · project-salespilot.png：1280×156 RGBA 透明底、13 色、3.6KB、无半透明抗锯齿
- **PASS** · project-salespilot@2x.png：2560×312 RGBA 透明底、13 色、6.8KB、无半透明抗锯齿
- **PASS** · project-self-evolving-agent.png：1280×156 RGBA 透明底、14 色、3.8KB、无半透明抗锯齿
- **PASS** · project-self-evolving-agent@2x.png：2560×312 RGBA 透明底、14 色、7.0KB、无半透明抗锯齿
- **PASS** · project-reimburseguard-agent.png：1280×156 RGBA 透明底、12 色、4.0KB、无半透明抗锯齿
- **PASS** · project-reimburseguard-agent@2x.png：2560×312 RGBA 透明底、12 色、7.3KB、无半透明抗锯齿
- **PASS** · projects-more.png：1280×96 RGBA 透明底、5 色、1.5KB、无半透明抗锯齿
- **PASS** · projects-more@2x.png：2560×192 RGBA 透明底、5 色、3.4KB、无半透明抗锯齿
- **PASS** · 五张 @2x 均严格为 @1x 的两倍边长

### 画面内容（2/2）

- **PASS** · 农场关键配色齐全：天空 / 屋顶 / 谷仓 / 羊皮纸 / 池塘 / 草地 / 暖窗 / 金按钮
- **PASS** · 采样核验：左上是蓝天、HUD 空白带为深木色、简介牌中心为暖羊皮纸色

### 像素小镇（1/1）

- **PASS** · village/village.gif 为透明背景、循环播放的多帧像素动画且 <1MB

## 设计说明

- 标题、简介牌与底部 HUD 是 HTML/CSS 文本层，字体随仓库本地分发；下方农场为 320×100（社交预览 320×160）Canvas 逐像素原创绘制。
- 画面元素：暖阳、层叠远山、松林、农舍与烟囱、苹果树、长凳与橘猫、母鸡、邮箱、彩色风车、盆景、谷仓、筒仓、荷兰风车、菜园（向日葵、玉米、圆白菜、胡萝卜、南瓜、草莓、西瓜）、稻草人与蓝鸟、浇水的小机器人、池塘、荷叶、芦苇与小鸭、蝴蝶与小花。
- 社交预览加长天空另加热气球、风筝、飞鸟与云朵；底部 HUD 含 GitHub 链接、签名与按钮，HTML 中保留 hover / focus-visible / 响应式缩放。
- 「最近在做的项目」改为像素任务板：`projects.html` 复用农场封面色板与两款本地像素字体，导出深木挂牌标题、三张可点击的羊皮纸任务卡（SalesPilot / self-evolving-agent / reimburseguard-agent，各配原创 16×16 图标：增长柱状图 / 头顶嫩芽的机器人 / 带对勾的盾牌）与金色「更多项目 → 我的仓库列表」按钮；透明 RGBA、0 圆角、全硬偏移阴影。
- 主页最底部嵌入 `village/village.gif`：由 `raynbowy23/git-village` v0.1.0 按公开 GitHub 提交生成的透明背景循环像素小镇（当前 182×134、289 帧）；GitHub Actions 每天 00:20 UTC（北京 08:20）自动重绘并提交变化。
- 像素小镇下方题注改为六行小诗：风掠过青草 / 会流泪的心 / 被风带走 / 草不问我为什么 / 只一浪一浪地 / 把风送远；不再显示旧宣传句与 git-village 来源链接。
- 全部图像保留在 `dist/`，来源脚本为 `index.html`、`scene.js`、`content.js` 与 `render.sh`。
