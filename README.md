<p align="center">
  <img src="assets/cover.jpg" alt="Exam Prep Studio — Course slides to distraction-free study suites" width="100%">
</p>

<h1 align="center">Exam Prep Studio</h1>

<p align="center">
  <strong>把大学课程课件变成克制、离线、可闭环刷题的期末备考套件</strong><br>
  跨工具 AI Agent Skill · 兼容 <strong>Antigravity</strong> / <strong>Claude Code</strong> / <strong>Codex</strong>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-111111?style=flat-square" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/HTML-100%25_Offline-111111?style=flat-square" alt="100% Offline HTML">
  <img src="https://img.shields.io/badge/Dependencies-Python_Stdlib-111111?style=flat-square" alt="Python Stdlib">
  <img src="https://img.shields.io/badge/QA-Headless_Chrome-15803d?style=flat-square" alt="Headless Chrome QA">
</p>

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

## 仓库结构

```text
exam-prep-studio/
├── SKILL.md                      # 标准 Skill 入口（Agent 自动发现与读取）
├── README.md                     # 本说明文档
├── assets/
│   └── cover.jpg                 # 仓库封面图
├── references/
│   ├── intake-interview.md       # 阶段一：按需选题访谈清单 + 学科题型建议
│   ├── authoring-rules.md        # 阶段二：命题硬红线与 JSON Schema
│   └── design-system.md          # 极简黑白灰 UI 与交互规范
├── scripts/
│   ├── extract_materials.py      # PPTX / DOCX / PDF / MD 分页提取脚本
│   ├── validate_suite.py         # 构建前内容质量与红线体检脚本
│   ├── build_study_suite.py      # 统一离线 HTML 生成器（知识单元 / 刷题卷）
│   └── verify_suite.js           # 无头 Chrome 端到端自动化 QA 脚本
└── examples/
    └── demo_course/              # 2 章脱敏示例 JSON 与可直接打开的成品 HTML
```

---

## 快速开始

### 1. 安装为本地 Skill

将本仓库克隆到对应 Agent 的全局 Skills 目录即可自动启用：

```bash
# Antigravity
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git ~/.gemini/config/skills/exam-prep-studio

# Claude Code
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git ~/.claude/skills/exam-prep-studio

# Codex
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git ~/.codex/skills/exam-prep-studio
```

安装后直接在对话里把课程目录发给 Agent 即可：

> 「用 exam-prep-studio 帮我准备 `/path/to/我的课程目录` 的期末复习」

### 2. 本地试跑示例套件

```bash
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git
cd exam-prep-studio

# 1) 校验示例 JSON 质量红线
python3 scripts/validate_suite.py examples/demo_course/suite.json

# 2) 构建离线 HTML（知识单元 + 模拟卷）
python3 scripts/build_study_suite.py examples/demo_course/suite.json --out examples/demo_course/dist

# 3) 运行无头 Chrome 端到端自动化 QA（需本机安装 Chrome / Chromium）
node scripts/verify_suite.js examples/demo_course/dist
```

用浏览器直接双击打开 `examples/demo_course/dist/knowledge_units.html` 或 `quiz_set1.html` 即可离线体验。

### 3. 提取你自己的课件

```bash
# PPTX / DOCX / MD / TXT 零额外依赖；PDF 需安装 pymupdf 或 pypdf
pip install pymupdf
python3 scripts/extract_materials.py "/path/to/course_slides" --out ".work/extracted"
```

---

## 致谢与灵感

- 分层提取、知识骨架、认知层级与基于真实误解的干扰项设计借鉴了 [WUBING2023/ExamPass-Assistant](https://github.com/WUBING2023/ExamPass-Assistant)。
- 极简黑白灰与冯·雷斯托夫色彩克制设计受 [gaurimenon.com](https://www.gaurimenon.com/#design/this-portfolio) 启发。

## License

[MIT](LICENSE)
