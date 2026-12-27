---
name: exam-prep-studio
description: >-
  Turn course slides and handouts (PPTX, DOCX, PDF, Markdown) into tailored,
  offline-ready final exam study suites. Starts with a quick user intake
  interview to select exam language, question types, and desired outputs
  (knowledge units and multi-set interactive quizzes with 2-round spaced
  mistake review), then extracts page-grounded source text, builds minimalist
  single-file HTML pages, and verifies them via automated browser QA.
---

# Exam Prep Studio

An on-demand final-exam preparation workflow. Instead of dumping a fixed bundle
of noisy pages, this skill **asks the user what they actually need first**,
extracts page-numbered ground truth from their course materials, and generates
only the selected study artifacts in a cohesive, distraction-free monochrome
design system.

## Core Principles

1. **User chooses first, agent builds to fit**: Never assume question types,
   exam language, or artifact count. Always run the brief intake interview
   before authoring content.
2. **Source-grounded, exam-native phrasing**:
   - Every definition, number, formula, comparison, and explanation must come
     from the extracted course materials with real slide/page citations in the
     `source` metadata field. Never fabricate facts outside the provided files.
   - **Never leak meta-references into questions**: Write every question stem
     and option like a real university exam paper — self-contained and
     domain-native. **Never** write "根据 PPT", "在课件/原始资料/讲义中",
     "第 X 章提到", or "According to the slides / PPT / lecture notes" inside
     `stem`, `options`, or `explain`. Keep source citations strictly in the
     `source` field.
3. **Active recall & anti-cheating ergonomics**:
   - Interactive quizzes **lock a question immediately after checking** so the
     learner cannot change choices after seeing the answer.
   - Wrong answers enter a **2-round spaced mistake deck** (`localStorage`):
     at most one pass per round, graduated after 2 separate rounds, reset to
     `0/2` on any new miss.
   - Multi-point explanations render automatically as clean numbered lines
     (`1.`, `2.`, `3.`).
4. **Visual restraint (Monochrome + von Restorff)**: Calm `#f4f4f3` canvas,
   `#ffffff` cards, `#111111` primary ink, `720px` main column + `220px`
   borderless right-margin navigator. Color appears **only** when it carries
   semantic meaning (green = correct, red = wrong, warm marker = mistake).

## Workflow Overview

### Phase 0 · Source Extraction

Scan the user's course directory and extract page-numbered text without
modifying original files:

```bash
python3 scripts/extract_materials.py "<course_dir>" --out "<work_dir>/extracted"
```

Outputs:
- `manifest.json` — discovered files, chapter guesses, page/slide counts, and
  `low_text_pages` (flagging scanned or diagram-heavy pages that need visual
  inspection or OCR).
- `chapters/<slug>.json` — paragraph-preserving per-slide / per-page text
  blocks (with DOCX tables formatted as Markdown) and exact 1-based page
  numbers for citations.

### Phase 1 · Intake Interview (User Selection)

Read `references/intake-interview.md` and ask the user **only once** (concise
multiple-choice or short checklist) to confirm:
1. **Course & Scope**: Which chapters/files to include (or all).
2. **Exam Language**: Chinese / Full English / English stems + Chinese explanations.
3. **Desired Modules** (pick any combination):
   - **Knowledge Units (`knowledge`)**: High-yield concepts, mechanisms,
     comparison tables, pitfalls, and collapsible self-check Q&A per chapter.
   - **Interactive Quiz Sets (`quiz`)**: 1 to N practice papers with chosen
     question types (Single Choice, Multiple Choice, True/False, Fill-in /
     Translation, Short Answer / Case Study).
4. **Reference Past Paper / Syllabus** (optional): If provided, mirror its
   exact section structure, point weights, and question style.

### Phase 2 · Authoring Content JSON & Blind Self-Check

Read `references/authoring-rules.md` for exact JSON schemas and quality
redlines:
- Build a lightweight `skeleton.json` first (chapters → key knowledge units
  with `id`, importance, prerequisite order, and real page ranges) so all
  chosen modules stay aligned. Link quiz questions back to units via optional
  `unit_id` so learners can jump from a missed question straight to the
  corresponding knowledge unit.
- Write only the JSON files corresponding to the user's chosen modules:
  - `knowledge_units.json` (if Knowledge Units selected)
  - `set1.json`, `set2.json`, ... (if Quiz Sets selected)
  - `suite.json` (manifest with `lang`, optional `math`, and chosen modules)
- **Quick blind self-check**: Before building, re-read your generated stems
  without looking at the slides to verify (1) zero ambiguity, (2) answers
  cannot be guessed by option length/grammar, and (3) every calculation step
  is arithmetically verified.
- Run automated pre-build validation:

```bash
python3 scripts/validate_suite.py "<work_dir>/suite.json" --extracted "<work_dir>/extracted"
```

### Phase 3 · Build Self-Contained HTML Suite

Generate the offline-ready HTML files (runs `validate_suite.py` automatically
before building):

```bash
python3 scripts/build_study_suite.py "<work_dir>/suite.json" --out "<output_dir>" --extracted "<work_dir>/extracted"
```

All generated HTML files are **100% self-contained** (zero server dependency;
inline & fenced code blocks work offline; optional `"math": true` enables
KaTeX with clean offline fallback), cross-link each other in the top
navigation bar, share light/dark theme preference, and print cleanly to A4 PDF.

### Phase 4 · Automated Browser QA (Recommended)

Verify the generated HTML suite in headless Chrome before delivering to the
user:

```bash
node scripts/verify_suite.js "<output_dir>"
```

This checks:
- Zero runtime JS errors, zero missing DOM bindings, and zero leaked
  meta-references (`PPT` / `课件` / `原始资料` / `according to the slides`) in
  question stems or options.
- Full-score grading accuracy and JSON-to-DOM integrity.
- Post-check option/input locking (clicking another option cannot overwrite a
  checked answer; hiding feedback does not unlock it).
- Full 2-round mistake-review lifecycle (auto-add on wrong, skip unanswered,
  same-round repeat guard, graduate on Round 2, reset on miss, persistence
  across page reload).
- Answer-key sync with filters/mistakes and clean viewport layout (no
  horizontal overflow).

## References

- [Intake Interview Checklist](references/intake-interview.md)
- [Authoring Rules & JSON Schemas](references/authoring-rules.md)
- [Minimalist Design System](references/design-system.md)
