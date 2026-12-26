<p align="center">
  <img src="dist/github-cover-editorial@2x.png" alt="Lanny Wang — AI Agent、开源工具与前端实验。人生何处不青山。" width="100%">
</p>

## 你好，我是 Lanny Wang

构建 AI Agent 与开源工具，也做一些前端实验。这里是我的 GitHub 主页，也是我用开源方式整理作品与思考的入口。

### 最近在做的项目

| 项目 | 简介 |
|---|---|
| [SalesPilot](https://github.com/zhishi7u7/SalesPilot) | 智能销售助手 Agent：本地知识库 RAG、确定性报价、输出护栏、Reflection 与 Trace 评测 |
| [self-evolving-agent](https://github.com/zhishi7u7/self-evolving-agent) | 自我进化 Agent：通过评测门控与 LLM 变异迭代优化 system prompt 与工具描述 |
| [reimburseguard-agent](https://github.com/zhishi7u7/reimburseguard-agent) | 智票风控 Agent：政策可配置、风险拦截、可解释评分、评测台与受控 Agent |
| [awesome-dsh-plugin](https://github.com/zhishi7u7/awesome-dsh-plugin) | DeepSeek Harness（DSH）社区插件精选列表，持续更新 |
| [frontend-system](https://github.com/zhishi7u7/frontend-system) | 前端演示页面集：像素字母贪吃蛇与若干前端系统实验 |

更多项目可以直接在 [我的仓库列表](https://github.com/zhishi7u7?tab=repositories) 查看。

### 关于这张主页封面

这张封面用 [StyleKit](https://www.stylekit.top/) 的「编辑杂志风」（editorial）重做：暖米纸 `#f9f8f6`、墨黑 `#1c1c1c`、衬线大标题、发丝线与大量留白，陈玫色 `#816d70` 只留给 Pull Quote 的引号。

仓库里同时保留了可复现的源文件与验收：

- `index.html`：可交互、可响应式的封面源文件，全部设计令牌集中声明
- `content.js`：封面文案配置（署名、方向、简介、引文、账号）
- `render.sh`：用本机无头 Chrome 导出 1280×400 主页头图与 1280×640 仓库分享封面，各含 1x / 2x
- `audit.py`：源码 / 运行时 DOM / 成图三层自动验收，当前 **84 / 84** 项通过
- [STYLEKIT-验收报告.md](STYLEKIT-验收报告.md)：规范逐项对照、实测数据与未验证边界
- `dist/`：可直接上传 GitHub 的 PNG 成图

```bash
# 修改 content.js 后重新导出
bash render.sh

# 复核尺寸、色彩、字体、交互状态与响应式
python3 audit.py
```

<p align="center"><sub>人生何处不青山。</sub></p>
