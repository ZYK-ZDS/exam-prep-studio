# Authoring Rules & JSON Schemas

## 1. Content Quality Redlines

- **Ground every fact in extracted materials — NEVER mention the materials in the question**:
  - Every knowledge unit and question must be strictly grounded in facts,
    rules, numbers, and formulas from `extract_materials.py`, with exact
    slide/page citations stored **only** in the structured `source` metadata
    field (never invent page numbers beyond the document's length).
  - **Self-contained, exam-native phrasing (Hard Redline)**: Write every
    question `stem` and `options` as if it came directly from a real
    university final exam paper. **Strictly forbid** meta-references such as
    `"根据PPT…"`, `"在PPT/课件/讲义/原始资料中…"`, `"教材第X章指出…"`,
    `"According to the slides/PPT/handout/lecture notes…"`, or
    `"As mentioned in Chapter 3…"`.
  - Keep `explain` domain-native too: explain the subject logic directly
    instead of writing `"PPT明确指出…"`; the UI already renders the `source`
    citation badge separately after checking.
  - **Bad**: `"根据PPT第2章内容，在互斥项目冲突时应优先依据哪项指标决策？"` /
    `"According to the lecture slides, which rule should be used when NPV and IRR conflict?"`
  - **Good**: `"在评估两个互斥投资项目且 NPV 与 IRR 排序冲突时，企业应优先依据哪项指标作出决策？"` /
    `"When evaluating two mutually exclusive projects whose NPV and IRR rankings conflict, which decision rule should a firm follow?"`
- **Cognitive diversity & misconception-based distractors** *(inspired by
  evidence-based item authoring)*:
  - Do not write 100% rote-recall questions. Mix **remember**, **understand**,
    **apply**, and **analyze** items; key core concepts should include at least
    one application or scenario/analysis question.
  - **Three-step distractor workflow**:
    1. Solve the question yourself first and verify every formula/number step
       by step.
    2. Identify 3 realistic student misconceptions on that concept (e.g.,
       concept confusion, omitted condition, reversed causality, skipped step,
       wrong scenario).
    3. Map each distractor to a real misconception — keep all options
       homogeneous, similar in length, and grammatically parallel (no length
       leakage, no absurd jokes).
- **Balanced choice distributions**:
  - Single-choice options must have exactly 4 choices (`A`–`D`), roughly
    balanced across answer letters (difference ≤ 1 across letters whenever
    count allows), with no 3+ consecutive identical letters.
  - Use positive stems whenever possible; if a negative stem is necessary,
    emphasize the negation clearly (e.g., `以下哪项**不属于**` / `EXCEPT` /
    `NOT`).
  - Never use lazy options like `"All of the above"` or `"None of the above"`.
- **Multiple-choice rigor**: Every `multi` question must have 2–3 correct
  answers and at least 1 plausible distractor; answers are sorted uppercase
  letters (e.g., `"ABD"`).
- **Knowledge Unit depth (no shallow bullet dumps)**:
  - Structure each knowledge unit as: **one-line conclusion (`tldr`) →
    mechanism / why & how (`points`) → comparison table (`table`, whenever two
    concepts are easily confused) → exam pitfall (`pitfall`) → collapsible
    self-check (`self_check`)**.
  - Never write vague one-liner definitions without explaining *how* the rule
    works or *where* students get tripped up.
- **Formatting code & formulas**:
  - Wrap inline identifiers/commands in backticks (`` `O(n log n)` ``) and
    multi-line snippets in fenced code blocks (```` ```python ... ``` ````) —
    both render cleanly 100% offline with zero dependencies.
  - For formula-heavy STEM/finance courses, write standard LaTeX (`$...$` /
    `$$...$$`) and set `"math": true` in `suite.json` (renders via KaTeX when
    online and degrades cleanly to readable plain text offline).
- **Language hygiene (`en-zh` / `en` exams)**: In English-exam mode, keep
  `stem` and `options` 100% English (zero stray CJK characters or full-width
  punctuation). Explanations (`explain`) and study notes may be in
  Chinese with key English terms noted in parentheses.
- **Multi-point explanation clarity**: Write explanations cleanly using `。` or
  `；` between distinct points (and a shared `：` lead-in when listing parallel
  items). The renderer automatically formats multi-point explanations into
  numbered lines (`1.`, `2.`, `3.`).
- **Pre-build automated validation**: Run `scripts/validate_suite.py` (also
  enforced automatically by `build_study_suite.py`) before delivering.

---

## 2. `suite.json` Manifest Schema

```json
{
  "course_title": "Course Name",
  "course_eyebrow": "COURSE CODE · FINAL REVIEW",
  "lang": "en-zh",
  "math": false,
  "theme_key": "exam-prep-theme-v1",
  "chapters": [
    "Chapter 1 Title",
    "Chapter 2 Title"
  ],
  "modules": [
    {
      "key": "knowledge",
      "kind": "knowledge",
      "file": "knowledge_units.html",
      "short": "知识单元",
      "eyebrow": "KNOWLEDGE UNITS",
      "title": "核心知识单元精讲",
      "subtitle": "按章节提炼核心概念、机制流程、易混辨析与折叠自测",
      "data_file": "knowledge_units.json"
    },
    {
      "key": "set1",
      "kind": "quiz",
      "file": "quiz_set1.html",
      "short": "第 1 套",
      "eyebrow": "FINAL REVIEW · SET 01",
      "title": "期末复习卷 · 第 1 套",
      "subtitle": "单选 · 多选 · 判断 · 简答",
      "storage_key": "course-slug-set1-mistakes-v1",
      "data_file": "set1.json"
    }
  ]
}
```

---

## 3. `knowledge_units.json` Schema

```json
{
  "chapters": [
    {
      "chapter_no": 1,
      "title": "第 1 章 · 章节名",
      "summary": "一句话概括本章主线与考法。",
      "units": [
        {
          "id": "u1-1",
          "title": "知识单元标题",
          "priority": "must",
          "tldr": "一句话核心结论。",
          "points": [
            "要点一：机制或定义说明。",
            "要点二：适用条件或例外规则。"
          ],
          "table": {
            "headers": ["维度", "概念 A", "概念 B"],
            "rows": [
              ["信用基础", "商业信用", "银行信用"]
            ]
          },
          "pitfall": "易混提醒：把 A 与 B 的关键边界写清。",
          "self_check": {
            "q": "自测问题：一句检验理解的问题？",
            "a": "参考答案：条理清晰的核心答法；多点可用分号隔开。"
          },
          "source": "第1章第12–15页"
        }
      ]
    }
  ]
}
```

`priority` accepts `"must"` (必考), `"key"` (重点), `"freq"` (高频), or
`"info"` (了解). `table`, `pitfall`, and `self_check` are optional.

---

## 4. Quiz Set (`setN.json`) Schema

```json
{
  "part_titles": {
    "single": "Part I · Single Choice",
    "multi": "Part II · Multiple Choice",
    "judge": "Part III · True or False",
    "short": "Part IV · Short Answer & Case"
  },
  "questions": [
    {
      "id": "s1q01",
      "chapter_no": 1,
      "unit_id": "u1-1",
      "type": "single",
      "points": 1,
      "stem": "Self-contained exam question stem (never mention PPT/slides)",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "A",
      "explain": "第一点解释。第二点区分干扰项对应的常见误解。",
      "source": "第1章第8页"
    },
    {
      "id": "s1q02",
      "chapter_no": 1,
      "type": "multi",
      "points": 2,
      "stem": "Self-contained multi-select stem",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "AC",
      "explain": "正确依据一；正确依据二；排除干扰项。",
      "source": "第1章第10页"
    },
    {
      "id": "s1q03",
      "chapter_no": 1,
      "type": "judge",
      "points": 1,
      "stem": "Self-contained True or False statement",
      "answer": "F",
      "explain": "前半句正确。后半句混淆了两个机制。",
      "source": "第1章第12页"
    },
    {
      "id": "s1q04",
      "chapter_no": 2,
      "type": "short",
      "points": 5,
      "stem": "Brief case or short-answer prompt",
      "answer": "Reference rubric point 1; Reference rubric point 2.",
      "explain": "采分点一。采分点二。",
      "source": "第2章第18页"
    }
  ]
}
```

Any unused section (`single`, `multi`, `judge`, `short`) may be empty or
omitted; the builder automatically hides unused parts and recalculates total
points dynamically. (If a course explicitly needs short fill-in questions inside
a quiz, an optional `"terms"` array with `{id, chapter_no, prompt, answer, acceptable, pitfall, source}` is also supported.)
