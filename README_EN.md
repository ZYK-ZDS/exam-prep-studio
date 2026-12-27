<p align="center">
  <img src="assets/cover.jpg" alt="Exam Prep Studio — Course slides to distraction-free study suites" width="100%">
</p>

<h1 align="center">Exam Prep Studio</h1>

<p align="center">
  <strong>Turn university course slides into calm, 100% offline, closed-loop final exam study suites.</strong><br>
  Cross-tool AI Agent Skill · Works with <strong>Antigravity</strong> / <strong>Claude Code</strong> / <strong>Codex</strong>
</p>

<p align="center">
  <a href="README.md">中文</a> · <strong>English</strong>
</p>

<p align="center">
  <a href="https://github.com/ZYK-ZDS/exam-prep-studio/actions/workflows/ci.yml"><img src="https://github.com/ZYK-ZDS/exam-prep-studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://zyk-zds.github.io/exam-prep-studio/"><img src="https://img.shields.io/badge/Live_Demo-Try_Online-15803d?style=flat-square" alt="Live Demo"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-111111?style=flat-square" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/HTML-100%25_Offline-111111?style=flat-square" alt="100% Offline HTML">
</p>

---

## Live Demo

Try the generated offline HTML study suite right in your browser (zero cloning required):

- 📝 **[Interactive Practice Paper Demo (Set 01)](https://zyk-zds.github.io/exam-prep-studio/quiz_set1.html)** — Test post-check answer locking, 2-round spaced mistake review, right-margin navigator, and Light/Dark switch.
- 📖 **[Knowledge Units Demo](https://zyk-zds.github.io/exam-prep-studio/knowledge_units.html)** — Try live full-text search, chapter/priority filters, comparison tables, and collapsible self-check Q&A.

### Real Interface Previews

<table>
  <tr>
    <td width="50%">
      <img src="assets/preview_quiz_light.png" alt="Interactive Quiz — Light Mode" width="100%"><br>
      <sub><b>Interactive Quiz (Light)</b>: Post-check locking · Numbered explanations · Unit backlink · Borderless right-margin navigator</sub>
    </td>
    <td width="50%">
      <img src="assets/preview_quiz_dark.png" alt="Interactive Quiz — Dark Mode" width="100%"><br>
      <sub><b>Interactive Quiz (Dark)</b>: Low-fatigue monochrome theme · Von Restorff semantic color only</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2">
      <img src="assets/preview_knowledge.png" alt="Knowledge Units Preview" width="100%"><br>
      <sub><b>Knowledge Units</b>: One-line TL;DR → Core mechanism points → Pitfall callout → Collapsible self-check → Live search</sub>
    </td>
  </tr>
</table>

---

## Why Exam Prep Studio?

When feeding lecture slides directly into an LLM for finals, four things usually go wrong:
1. **Unrequested bloat** — dumps fixed study bundles that don't match your real exam format or language.
2. **Meta-leaked "AI questions"** — writes awkward stems like *"According to the PPT in Chapter 3..."* with obvious throwaway distractors.
3. **Noisy UI & self-deception** — loud multi-color dashboards cause visual fatigue, and learners can change choices right after peeking at the answer.
4. **No mistake retention loop** — missed questions vanish once you close the tab.

**Exam Prep Studio** packages a real exam-tested workflow into a clean, reusable Agent Skill: **interview the learner first, author source-grounded exam-native questions, and ship distraction-free offline HTML pages backed by automated validation and headless Chrome QA.**

---

## Key Features

- **User-First Intake Interview**: Confirms course scope, exam language (`zh` / `en-zh` / `en`), desired modules (`Knowledge Units` and/or `1–N Interactive Quiz Sets`), question types, and optional 1:1 past-paper mirroring before authoring a single line.
- **Source-Grounded, Exam-Native Phrasing**:
  - Zero-dependency extraction for `PPTX / DOCX / MD / TXT` (preserving whole paragraphs and Markdown tables), plus `PyMuPDF / pypdf` support for `PDF` with automatic low-text/scanned page detection;
  - Strictly grounded in extracted slides while **forbidding meta-references to PPT/slides/materials inside stems, options, or explanations** (citations live quietly in `source` badges alongside a `回看知识单元 →` link).
- **2-Round Spaced Mistake Loop (Objective + Subjective)**:
  - Wrong objective answers auto-enter `localStorage` mistakes; short-answer / case / calculation prompts reveal a reference rubric with quiet self-grade buttons (`✓ Mastered` / `× Needs review`);
  - At most one pass per round; **graduated after 2 separate rounds**, reset to `0/2` on any miss; tracks previous wrong answers and generates a scoped Mistake Answer Book on the fly.
- **Anti-Cheating Ergonomics**: Checking any question immediately **locks its inputs** (hiding feedback never unlocks); multi-point explanations auto-format into hanging-indent `1.` / `2.` / `3.` lines; offline inline/fenced code blocks + optional KaTeX math (`"math": true`) with clean offline degradation.
- **Monochrome Editorial Design**: `#f4f4f3` paper ground, `#ffffff` cards, `#111111` primary ink, semantic color strictly reserved for correct/wrong/mistake signals, `720px` main column + `220px` sticky right-margin navigator, `Light / Dark` toggle, and crisp A4 print CSS.
- **Two-Layer Automated Quality Gates**:
  - **Pre-build JSON Linter (`scripts/validate_suite.py`)**: Catches leaked slide meta-references, lazy options (`All of the above`), 3+ consecutive identical letters, unbalanced A/B/C/D distributions, stray CJK in English stems, and out-of-range page citations;
  - **Post-build Headless Chrome QA (`scripts/verify_suite.js`)**: Simulates answering, input locking, objective + short-answer 2-round graduation, reload persistence, and viewport overflow checks.

---

## Workflow

```text
Course Materials (PPTX / DOCX / PDF / MD)
   │
   ▼  Phase 0 · scripts/extract_materials.py
Page-numbered JSON + scanned-page flags (manifest.json)
   │
   ▼  Phase 1 · references/intake-interview.md
Single concise intake turn (scope / language / modules / exam question types)
   │
   ▼  Phase 2 · references/authoring-rules.md + scripts/validate_suite.py
Knowledge skeleton → Content JSON → Blind self-check + hard-redline validation
   │
   ▼  Phase 3 · scripts/build_study_suite.py
Self-contained, 100% offline HTML study suite (Knowledge Units + Quiz Sets)
   │
   ▼  Phase 4 · scripts/verify_suite.js
Headless Chrome end-to-end interactive QA → Ready to study
```

---

## Quick Start

### 1. Install as a Local Skill

Clone into your Agent's global skills directory:

```bash
# Antigravity
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git ~/.gemini/config/skills/exam-prep-studio

# Claude Code
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git ~/.claude/skills/exam-prep-studio

# Codex
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git ~/.codex/skills/exam-prep-studio
```

### 2. Example Prompts

- **Tailored full prep**:
  > *"Use exam-prep-studio to prepare my final review for `/path/to/corporate-finance`. Inspect the slides first and ask what I need."*
- **Mirror a past exam paper**:
  > *"Use exam-prep-studio to build 2 practice sets matching the exact structure and point weights of the past paper in `/path/to/course`. English stems with Chinese explanations, skip knowledge units."*
- **STEM / CS course with code & formulas**:
  > *"Use exam-prep-studio on `/path/to/algorithms` to generate 1 Knowledge Units page + 1 practice quiz with code-tracing and complexity questions, math rendering enabled."*

### 3. Run the Demo & Tests Locally

Requirements: Python 3.10+ (zero external deps for core scripts; run `pip install -r requirements.txt` only if extracting PDFs), plus Node.js and Chrome/Chromium if running browser QA.

```bash
git clone https://github.com/ZYK-ZDS/exam-prep-studio.git
cd exam-prep-studio

# 1) Run Python unit tests
python3 -m unittest discover -s tests -v

# 2) Validate demo JSON against all quality redlines
python3 scripts/validate_suite.py examples/demo_course/suite.json

# 3) Build offline HTML suite
python3 scripts/build_study_suite.py examples/demo_course/suite.json --out examples/demo_course/dist

# 4) Run headless Chrome end-to-end QA
node scripts/verify_suite.js examples/demo_course/dist
```

---

## Design Inspiration

Minimalist monochrome hierarchy and von Restorff restraint inspired by [gaurimenon.com](https://www.gaurimenon.com/#design/this-portfolio).

## License

[MIT](LICENSE)
