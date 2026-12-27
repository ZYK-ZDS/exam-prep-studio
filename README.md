<p align="center">
  <img src="assets/cover.jpg" alt="Exam Prep Studio — Course slides to distraction-free study suites" width="100%">
</p>

<h1 align="center">Exam Prep Studio</h1>

<p align="center">
  <strong>把大学课程课件变成克制、离线、可闭环刷题的期末备考套件</strong><br>
  跨工具 AI Agent Skill · 兼容 <strong>Antigravity</strong> / <strong>Claude Code</strong> / <strong>Codex</strong>
</p>

<p align="center">
  <strong>中文</strong> · <a href="README_EN.md">English</a>
</p>

<p align="center">
  <a href="https://github.com/ZYK-ZDS/exam-prep-studio/actions/workflows/ci.yml"><img src="https://github.com/ZYK-ZDS/exam-prep-studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://zyk-zds.github.io/exam-prep-studio/"><img src="https://img.shields.io/badge/Live_Demo-Try_Online-15803d?style=flat-square" alt="Live Demo"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-111111?style=flat-square" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/HTML-100%25_Offline-111111?style=flat-square" alt="100% Offline HTML">
</p>

---

## 在线体验（Live Demo）

无需克隆仓库，直接点开即可在浏览器里试刷离线示例套件：

- 📝 **[交互刷题卷 Demo（模拟卷 · 第 1 套）](https://zyk-zds.github.io/exam-prep-studio/quiz_set1.html)** — 体验查答案后自动锁定、两轮错题复盘、右侧题目导航与明暗主题切换
- 📖 **[核心知识单元精讲 Demo](https://zyk-zds.github.io/exam-prep-studio/knowledge_units.html)** — 体验按章节检索、重要度筛选、易混对比表与折叠自测

### 真实界面预览

<table>
  <tr>
    <td width="50%">
      <img src="assets/preview_quiz_light.png" alt="交互刷题页 — Light Mode" width="100%"><br>
      <sub><b>交互刷题页（Light）</b>：查答案即锁定 · 序号换行解析 · 考点回跳 · 右侧无框导航</sub>
    </td>
    <td width="50%">
      <img src="assets/preview_quiz_dark.png" alt="交互刷题页 — Dark Mode" width="100%"><br>
      <sub><b>交互刷题页（Dark）</b>：深色阅读低疲劳 · 仅语义处着色的冯·雷斯托夫克制设计</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2">
      <img src="assets/preview_knowledge.png" alt="核心知识单元精讲页" width="100%"><br>
      <sub><b>核心知识单元精讲页</b>：一句话结论 → 核心要点 → 易混提醒 → 折叠自测问答 → 实时全文搜索</sub>
    </td>
  </tr>
</table>

---

## 为什么做这个 Skill？

把一堆 PPT / PDF 丢给 AI 做期末复习时，常见有四个痛点：
1. **一口气吐出一堆你不需要的东西**，题型、语言和真实考卷对不上；
2. **题目充满“AI 味”**，动不动写「根据 PPT 第 3 章内容……」，干扰项一眼假；
3. **页面五颜六色、信息过载**，刷两题就视觉疲劳，而且看完答案还能随手改选；
4. **刷完错题没有闭环**，隔天又在同一道题上栽跟头。

**Exam Prep Studio** 把一套经过真实期末检验的备考工作流封装成标准 Skill：**先问你要什么，再严守课件事实出真实考卷风格的题，用极简黑白灰界面 + 两轮错题间隔复习 + 自动化浏览器 QA 交付。**

---

## 核心特性

- **先访谈、按需定制**：支持自主勾选考试语言（`zh` 纯中文 / `en-zh` 英题中解 / `en` 全英）、模块组合（知识单元 / 多套交互刷题卷）与真实考纲题型，也可按往年真题 1:1 复刻结构。
- **源于资料，但绝不出「资料元指代」题**：
  - 零额外依赖提取 `PPTX / DOCX / MD / TXT`（按段落保留完整句子与 DOCX 表格），支持 `PyMuPDF / pypdf` 提取 `PDF` 并自动标记扫描/低文字页；
  - 所有知识点与题目严格基于课件事实，**但题干、选项与解析完全自包含、贴近真实考卷，禁止出现「根据 PPT / 在课件中 / 原始资料提到」等字眼**（出处静默标注在 `source` 角标，并可点击「回看知识单元 →」直达对应考点）。
- **客观题 + 主观题全覆盖的两轮错题闭环**：
  - 客观题答错自动收录，简答/案例/计算题展开参考答案后可一键自评（`✓ 已掌握` / `× 未掌握，记入错题`），均支持手动 `+ 错题` / `移出`；
  - 每轮每题最多记对一次，**分两轮答对自动移出**，答错进度归零重新累计；复盘时提示「上次错答」，切换「答案」自动生成专属错题解析本；顶部导航实时同步各卷待复习错题数（纯浏览器 `localStorage` 离线保存）。
- **防自欺刷题体验**：检查答案后立刻**锁死选项与输入框**（「收起反馈」不解锁，仅刷新/清空/换模式/下一轮解锁）；多要点解析自动排成 `1.`、`2.`、`3.` 悬挂缩进；原生离线支持行内/多行代码块，并可选开启 KaTeX 数学公式渲染。
- **极简克制的视觉系统**：`#f4f4f3` 暖灰底 + `#ffffff` 白卡 + `#111111` 主墨色，仅在答对（绿）/ 答错（红）/ 错题标记（暖橙）处使用语义色；`720px` 主阅读栏 + `220px` 无框悬浮右侧题目导航 + `Light / Dark` 切换 + 干净 A4 打印。
- **双层自动化质量门禁**：
  - **构建前体检（`validate_suite.py`）**：硬拦截元指代泄漏、答案分布失衡、连续三题同字母、「以上都对」偷懒选项、英题混入中文标点、以及超页码伪造出处；
  - **构建后浏览器 QA（`verify_suite.js`）**：无头 Chrome 自动走一遍答题、检查锁定、主客观题两轮错题毕业、刷新持久化与视口溢出检查。

---

## 工作流一览

```text
课程课件 (PPTX / DOCX / PDF / MD)
   │
   ▼  Phase 0 · scripts/extract_materials.py
分页提取 JSON + 扫描页提醒 (manifest.json)
   │
   ▼  Phase 1 · references/intake-interview.md
一轮简洁访谈（范围 / 考试语言 / 知识单元或几套刷题卷 / 题型）
   │
   ▼  Phase 2 · references/authoring-rules.md + scripts/validate_suite.py
知识骨架对齐 → 生成内容 JSON → 脱稿自查 + 硬红线校验
   │
   ▼  Phase 3 · scripts/build_study_suite.py
生成 100% 离线单文件 HTML 套件（知识单元 + 多套交互刷题卷）
   │
   ▼  Phase 4 · scripts/verify_suite.js
无头 Chrome 端到端交互 QA → 交付使用
```

---

## 快速开始

### 1. 安装为本地 Skill

将本仓库克隆到对应 Agent 的全局 Skills 目录即可自动发现：

```bash
# Antigravity
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git ~/.gemini/config/skills/exam-prep-studio

# Claude Code
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git ~/.claude/skills/exam-prep-studio

# Codex
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git ~/.codex/skills/exam-prep-studio
```

### 2. 日常对话触发示例

安装后，直接把本地课程文件夹发给 Agent 即可，例如：

- **全套按需定制**：
  > 「用 exam-prep-studio 帮我准备 `/Users/me/课程/公司金融` 的期末复习，先看看课件有哪些章节，再问我要做什么。」
- **按往年真题 1:1 复刻刷题卷**：
  > 「用 exam-prep-studio 照着目录里的往年真题结构和分值，结合课件给我出 2 套英题中解的模拟卷，不需要知识单元。」
- **理工/编程课带公式与代码**：
  > 「用 exam-prep-studio 把 `/Users/me/课程/算法设计` 整理成 1 份核心知识单元 + 1 套含代码阅读和复杂度分析的中文刷题卷，开启公式渲染。」

### 3. 本地试跑 Demo 与测试

依赖要求：Python 3.10+（核心脚本零第三方依赖）；如需解析 PDF 课件，执行 `pip install -r requirements.txt`；如需运行浏览器 QA，需本机已安装 Node.js 与 Chrome / Chromium。

```bash
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git
cd exam-prep-studio

# 1) 运行 Python 单元测试
python3 -m unittest discover -s tests -v

# 2) 校验示例 JSON 质量红线
python3 scripts/validate_suite.py examples/demo_course/suite.json

# 3) 构建离线 HTML（知识单元 + 模拟卷）
python3 scripts/build_study_suite.py examples/demo_course/suite.json --out examples/demo_course/dist

# 4) 运行无头 Chrome 端到端自动化 QA
node scripts/verify_suite.js examples/demo_course/dist
```

---

## 仓库结构

```text
exam-prep-studio/
├── SKILL.md                      # 标准 Skill 入口（Agent 自动发现与读取）
├── README.md                     # 中文说明文档
├── README_EN.md                  # English documentation
├── requirements.txt              # 可选 PDF 提取依赖（核心流程零额外依赖）
├── assets/                       # 封面图与真实界面截图
├── references/
│   ├── intake-interview.md       # 阶段一：按需选题访谈清单 + 学科题型建议
│   ├── authoring-rules.md        # 阶段二：命题硬红线与 JSON Schema
│   └── design-system.md          # 极简黑白灰 UI 与交互规范
├── scripts/
│   ├── extract_materials.py      # PPTX / DOCX / PDF / MD 分页提取脚本
│   ├── validate_suite.py         # 构建前内容质量与红线体检脚本
│   ├── build_study_suite.py      # 统一离线 HTML 生成器（知识单元 / 刷题卷）
│   └── verify_suite.js           # 无头 Chrome 端到端自动化 QA 脚本
├── tests/
│   └── test_suite.py             # 提取器、红线校验器与构建器单元测试
└── examples/
    └── demo_course/              # 2 章脱敏示例 JSON 与成品 HTML
```

---

## 设计灵感

极简黑白灰与冯·雷斯托夫色彩克制设计受 [gaurimenon.com](https://www.gaurimenon.com/#design/this-portfolio) 启发。

## License

[MIT](LICENSE)
