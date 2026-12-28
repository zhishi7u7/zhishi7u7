# 青山农场 · 像素封面验收报告

- 生成时间：2026-12-28 17:40 CST
- 验收结果：**83 / 83 通过**，全部通过。
- 运行方式：`bash render.sh && python3 audit.py`
- 详细机器可读结果：`screens/audit-result.json`

## 成品规格

| 文件 | 尺寸 | 体积 | 颜色数 |
|---|---|---:|---:|
| `dist/github-cover-pixel.png` | 1280 × 400 | 28.4 KB | 737 |
| `dist/github-cover-pixel@2x.png` | 2560 × 800 | 41.9 KB | 786 |
| `dist/github-social-preview-pixel.png` | 1280 × 640 | 32.9 KB | 774 |
| `dist/github-social-preview-pixel@2x.png` | 2560 × 1280 | 50.0 KB | 813 |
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

### 源码（9/9）

- **PASS** · 设计令牌完整（天空 / 墨色 / 木头 / 羊皮纸 / 锈红 / 金 / 叶绿）
- **PASS** · 画面为硬边像素风：未使用 blur / backdrop-filter / drop-shadow
- **PASS** · 没有远程样式 / 脚本 / 图片 / 字体依赖
- **PASS** · 场景为独立 Canvas 脚本，尺寸为 320×100 / 320×160 低分辨率像素画布
- **PASS** · 农舍与农场前景整排共用 ROW_DROP 下沉 2 个像素格（8px @1280），天空 / 远山 / 丘陵保持原位
- **PASS** · 文案集中在 content.js，包含预期的全部字段
- **PASS** · 当前主文件不含旧版设计名称或旧文案
- **PASS** · 封面底部 HUD、跳转按钮及其样式和文案配置均已移除
- **PASS** · 底部窄木边为独立的纯装饰空元素：12px 高、aria-hidden、不承载任何文字

### 像素任务板（4/4）

- **PASS** · 沿用农场封面的墨色 / 深木 / 羊皮纸 / 金 / 叶绿令牌
- **PASS** · 本地复用 Press Start 2P + Fusion Pixel woff2，无远程资源
- **PASS** · 五段模板：栏目标题 + 三张项目任务卡 + 更多项目按钮
- **PASS** · 卡片直角、硬偏移阴影；标题 Press Start 2P 32px、中文说明 Fusion Pixel 24px

### 字体资源（2/2）

- **PASS** · Press Start 2P（拉丁标题）与 Fusion Pixel（中文）本地随仓库分发
- **PASS** · 两款字体均附 SIL OFL 许可证，@font-face 使用本地相对路径

### README（8/8）

- **PASS** · 封面 → 问候 → 像素任务板标题 → 三张任务卡 → 更多项目 → 签名 → 像素小镇 → 题注诗
- **PASS** · 顶部封面仍引用 2x 成图，并写有有效的 alt 描述
- **PASS** · 封面整图仍由 README 外层链接包裹，点击图片可进入仓库列表（图片本身不再叠加按钮）
- **PASS** · 只保留前三个项目；每张任务卡整图可点并指向对应仓库，alt 与源码文案一致
- **PASS** · 像素任务板标题与「更多项目 → 我的仓库列表」按钮图片已接入，按钮整图链接至仓库列表
- **PASS** · 主页正文干净：无技术命令、代码块、验收报告或脚本引用
- **PASS** · 签名「人生何处不青山」已去掉句号；签名与下方题注诗均由 <sub> 小字升为正常正文段落（10.5px → 14px）
- **PASS** · git-village 像素小镇位于全页最底部并铺满正文宽度显示（原图 768×512 完整场景背景）；题注为十二行诗，旧宣传句与来源链接已移除

### 自动化（1/1）

- **PASS** · git-village 工作流：每日定时 + 手动触发、contents: write、固定发布版本 v0.1.0 + SHA-256 校验、historic 完整场景背景

### 安全（1/1）

- **PASS** · 当前生效源文件不含本机绝对路径、真实密钥或私钥块

### 导出脚本（1/1）

- **PASS** · render.sh 导出 1x/2x 头图、社交预览与像素任务板（标题 / 3 卡 / 更多按钮）共 14 张到 dist/

### 头图（17/17）

- **PASS** · 画布与封面尺寸：1280×400，Canvas 320×100
- **PASS** · 低分辨率画布逐像素整倍放大，image-rendering 为 pixelated
- **PASS** · Canvas 完全不透明且颜色数量充足（薄雾、天空、山、农田全部绘制）
- **PASS** · 两款本地像素字体均已加载
- **PASS** · 标题主字体为 Press Start 2P，中文说明为 Fusion Pixel
- **PASS** · 标题三层文字一致，可访问名称与 content.js 同步
- **PASS** · 标题为奶油金渐变字面 + 深色硬描边 + 木质立体投影
- **PASS** · content.js 字段齐全，封面内可见文案非空
- **PASS** · 封面文案全部来自 content.js，data-field 仅覆盖小标题 / 标题 / 身份 / 简介 4 类
- **PASS** · 旧 HUD 已移除：无 .hud、无内层按钮，也不存在旧 HUD 文案
- **PASS** · 底部只保留 12px 高的无字棕色窄木边，铺满整条底边且内部零文本节点
- **PASS** · 农场 Canvas 铺满整张封面，木边仅贴底轻覆 12px、不占用独立布局高度
- **PASS** · 无横向或纵向溢出，封面内部内容完整落在画布内
- **PASS** · 标题与简介牌水平居中（误差 < 0.8px）
- **PASS** · 自上而下留白：小标题 → 大标题 → 简介牌无重叠，标题与简介牌之间留出 16px 空隙
- **PASS** · 简介牌留在农场上半区，下方给整体下沉后的前景保留空间
- **PASS** · 主页头图（1280×400）使用标准布局，底部同样只有窄木边

### 社交预览（17/17）

- **PASS** · 画布与封面尺寸：1280×640，Canvas 320×160
- **PASS** · 低分辨率画布逐像素整倍放大，image-rendering 为 pixelated
- **PASS** · Canvas 完全不透明且颜色数量充足（薄雾、天空、山、农田全部绘制）
- **PASS** · 两款本地像素字体均已加载
- **PASS** · 标题主字体为 Press Start 2P，中文说明为 Fusion Pixel
- **PASS** · 标题三层文字一致，可访问名称与 content.js 同步
- **PASS** · 标题为奶油金渐变字面 + 深色硬描边 + 木质立体投影
- **PASS** · content.js 字段齐全，封面内可见文案非空
- **PASS** · 封面文案全部来自 content.js，data-field 仅覆盖小标题 / 标题 / 身份 / 简介 4 类
- **PASS** · 旧 HUD 已移除：无 .hud、无内层按钮，也不存在旧 HUD 文案
- **PASS** · 底部只保留 12px 高的无字棕色窄木边，铺满整条底边且内部零文本节点
- **PASS** · 农场 Canvas 铺满整张封面，木边仅贴底轻覆 12px、不占用独立布局高度
- **PASS** · 无横向或纵向溢出，封面内部内容完整落在画布内
- **PASS** · 标题与简介牌水平居中（误差 < 0.8px）
- **PASS** · 自上而下留白：小标题 → 大标题 → 简介牌无重叠，标题与简介牌之间留出 20px 空隙
- **PASS** · 简介牌留在农场上半区，下方给整体下沉后的前景保留空间
- **PASS** · 社交预览（1280×640）启用 cover--social 加长布局，底部同样只有窄木边

### 响应式（4/4）

- **PASS** · README 846px 展示宽度：等比缩放到 846×264，无横向滚动
- **PASS** · 1440px 宽屏：1280px 封面水平居中，两侧为深色留白
- **PASS** · 移动端 390px：封面等比缩放为 390×122，无横向滚动
- **PASS** · 移动端社交预览 390px：缩放为 390×195，无横向滚动

### 导出 PNG（5/5）

- **PASS** · github-cover-pixel.png：1280×400 RGB，体积 28.4KB，737 色
- **PASS** · github-cover-pixel@2x.png：2560×800 RGB，体积 41.9KB，786 色
- **PASS** · github-social-preview-pixel.png：1280×640 RGB，体积 32.9KB，774 色
- **PASS** · github-social-preview-pixel@2x.png：2560×1280 RGB，体积 50.0KB，813 色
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

- **PASS** · 农场关键配色齐全：天空 / 屋顶 / 谷仓 / 羊皮纸 / 池塘 / 草地 / 暖窗 / 底部草甸 / 底部木边
- **PASS** · 采样核验：左上蓝天、简介牌暖羊皮纸、木边上方为草甸、最底 12px 为上亮 / 中棕 / 下暗的窄木边

### 像素小镇（1/1）

- **PASS** · village/village.gif 为不透明完整场景（黄昏天空 / 海面帆船 / 底部状态条）、循环播放的多帧像素动画且 <1MB

## 设计说明

- 标题与简介牌是 HTML/CSS 文本层，字体随仓库本地分发；背景农场为 320×100（社交预览 320×160）Canvas 逐像素原创绘制并铺满整张封面，最底部由 12px 无字木边收口。
- 标题与简介牌之间新增呼吸空隙：头图从 8px 放宽到 16px（社交预览从 12px 放宽到 20px）；松林、风车、筒仓、谷仓、大树、农舍、信箱与装饰风车、菜园、稻草人、机器人、家禽、池塘和细节小景统一包裹在同一 `ROW_DROP` 平移组内整体下沉 2 个像素格（1280 宽头图中为 8px），天空、云鸟、远山与丘陵保持原位。
- 画面元素：暖阳、层叠远山、松林、农舍与烟囱、苹果树、长凳与橘猫、母鸡、邮箱、彩色风车、盆景、谷仓、筒仓、荷兰风车、菜园（向日葵、玉米、圆白菜、胡萝卜、南瓜、草莓、西瓜）、稻草人与蓝鸟、浇水的小机器人、池塘、荷叶、芦苇与小鸭、蝴蝶与小花。
- 社交预览加长天空另加热气球、风筝、飞鸟与云朵；封面已移除底部 HUD 横条（GitHub / 签名 / View Projects 按钮），仅在底边保留一条 12px 高、无任何文字的棕色窄木边（2px 暖棕高光上沿 + 8px 木色主体 + 2px 深褐暗线，`div.trim` 空元素且 `aria-hidden`），其余农场草甸自然延伸到木边上方；HTML 保留响应式缩放。
- 「最近在做的项目」改为像素任务板：`projects.html` 复用农场封面色板与两款本地像素字体，导出深木挂牌标题、三张可点击的羊皮纸任务卡（SalesPilot / self-evolving-agent / reimburseguard-agent，各配原创 16×16 图标：增长柱状图 / 头顶嫩芽的机器人 / 带对勾的盾牌）与金色「更多项目 → 我的仓库列表」按钮；透明 RGBA、0 圆角、全硬偏移阴影。
- 主页最底部嵌入 `village/village.gif`：由 `raynbowy23/git-village` v0.1.0 按公开 GitHub 提交生成的不透明完整场景循环像素小镇（当前原图 768×512、288 帧，historic 历史设定 + `--background scene` 完整场景：黄昏天空、海面帆船、复古状态条）；README 通过 `width="100%"` 铺满正文宽度显示（GitHub 移动端 `max-width:100%` 自动适配），工作流仍每日 00:20 UTC（北京 08:20）更新原始 GIF。
- 签名保留「人生何处不青山」（去掉句号）；签名与像素小镇下方的十二行题注诗均为正常正文段落（14px，GitHub README 在不改用标题/粗体、不引入图片的前提下支持的原生最大常规字号）；题注诗为：穿过雾气昭昭的田野 / 分不清哪里是蓝 / 哪里是绿 / 现在是凌晨的四点四十四分 / 我在每个不动声色的早晨醒来 / “干涸的喉咙会要了我的命” / 越快驶离这钢铁古城 / 越感觉到工业化的痕迹在层层剥离出我的心 / 激进的不知疲倦的将在前方停下 / “一轮弯月在云雾中垂望” / 又见赤色的轮廓从天边升起 / 于 哈尔滨到北京的火车 羊圈子镇；不再显示旧宣传句与 git-village 来源链接。
- 全部图像保留在 `dist/`，来源脚本为 `index.html`、`scene.js`、`content.js` 与 `render.sh`。
