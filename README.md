# Exam Prep Studio

一个面向大学期末备考的 AI Agent Skill（兼容 **Antigravity / Claude Code / Codex**）。  
丢入课程课件（`PPTX / DOCX / PDF / Markdown`），**先按你的实际考纲和偏好勾选需求**，再严格基于课件原文生成**完全离线、单文件自包含、极简克制 UI** 的备考套件。

---

## 核心特色

- **按需访谈，不强行堆料**：先确认考试语言（中文 / 全英 / 英题中解）、真实考纲题型与需要的产物（知识单元 / 多套交互刷题卷），只生成你真正会刷的内容。
- **源于资料，但不出「资料元指代」题**：自带零额外依赖的 `PPTX / DOCX / MD`（及 `PyMuPDF / pypdf` 驱动的 `PDF`）分页提取脚本；出题基于真实课件内容，**但题干与选项完全自包含、贴近真实考卷，绝不出现「根据 PPT / 在课件中 / 原始资料提到」等表述**（出处仅静默标注在 `source` 元数据中）；干扰项围绕学生真实误解设计，覆盖记忆→理解→应用→分析多认知层级。
- **两轮间隔错题复习（Spaced Mistake Review）**：
  - 答错自动收录进错题本，支持手动 `+ 错题` / `移出`；
  - 每轮每题最多记对一次，**分两轮答对自动移出**，答错进度归零重新累计；
  - 复盘显示「上次错答」，切换「答案」自动生成专属错题解析本；顶部导航实时同步各套卷待复习错题数（纯浏览器 `localStorage` 离线保存）。
- **严格刷题防自欺**：检查答案后立刻**锁死该题选项与输入框**（「收起反馈」不解锁），避免看解析后顺手改选；多要点解析自动按 `1.`、`2.`、`3.` 独立换行排版。
- **极简克制的设计系统**：黑白灰为底 + 冯·雷斯托夫效应（仅在答对/答错/错题标记处出现颜色），`720px` 主阅读栏 + `220px` 无框悬浮右侧题目导航 + `Light / Dark` 拨动开关 + 干净 A4 打印。
- **自动化浏览器 QA**：通过无头 Chrome 自动模拟答题、锁定校验、两轮错题流转、刷新持久化与视口溢出检查，交付前先替你踩完交互 Bug。

---

## 仓库结构

```text
exam-prep-studio/
├── SKILL.md                      # 标准 Skill 入口（Agent 自动读取）
├── README.md                     # 本说明文档
├── references/
│   ├── intake-interview.md       # 阶段一：用户按需选题访谈清单
│   ├── authoring-rules.md        # 阶段二：命题质量红线与 JSON Schema
│   └── design-system.md          # 极简黑白灰 UI 与交互规范
├── scripts/
│   ├── extract_materials.py      # PPTX / DOCX / PDF / MD 分页提取脚本
│   ├── build_study_suite.py      # 统一离线 HTML 生成器（知识单元 / 刷题卷）
│   └── verify_suite.js           # 无头 Chrome 端到端自动化 QA 脚本
└── examples/
    └── demo_course/              # 2 章精简脱敏示例 JSON（可直接一键跑通）
```

---

## 快速安装与使用

### 1. 安装为本地 Skill

将本仓库克隆到你的 Agent Skill 目录即可自动发现：

```bash
# Antigravity 全局 Skill
git clone https://github.com/<your-username>/exam-prep-studio.git ~/.gemini/config/skills/exam-prep-studio

# 或 Claude Code 全局 Skill
git clone https://github.com/<your-username>/exam-prep-studio.git ~/.claude/skills/exam-prep-studio
```

然后直接在对话中把课程文件夹丢给 Agent，例如：
> 「用 exam-prep-studio 帮我准备 `/path/to/课程目录` 的期末复习」

### 2. 直接本地试跑 Demo

```bash
# 生成示例套件（知识单元 + 模拟卷）
python3 scripts/build_study_suite.py examples/demo_course/suite.json --out examples/demo_course/dist

# 运行无头 Chrome 端到端浏览器 QA（可选，需本机已安装 Chrome/Chromium）
node scripts/verify_suite.js examples/demo_course/dist
```

打开 `examples/demo_course/dist/knowledge_units.html` 或 `quiz_set1.html` 即可离线体验。

### 3. 提取你自己的课件

```bash
# PPTX / DOCX / MD / TXT 零第三方依赖；PDF 需安装 pymupdf 或 pypdf
pip install pymupdf
python3 scripts/extract_materials.py "/path/to/course_slides" --out ".work/extracted"
```

---

## 致谢与灵感

- 资料分层抽取与知识骨架思路借鉴了 [WUBING2023/ExamPass-Assistant](https://github.com/WUBING2023/ExamPass-Assistant)。
- 极简黑白灰与冯·雷斯托夫色彩克制设计受 [gaurimenon.com](https://www.gaurimenon.com/#design/this-portfolio) 启发。

## License

[MIT](LICENSE)
