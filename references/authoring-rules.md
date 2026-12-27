# Authoring Rules & JSON Schemas

## 1. Content Quality Redlines

- **Ground every fact in extracted slides**: Every knowledge unit, question,
  and term must carry a real `source` referencing actual slide/page numbers
  from `extract_materials.py`. Never invent citations beyond the document's
  page count.
- **Balanced choice distributions**:
  - Single-choice options must have exactly 4 choices (`A`–`D`), roughly
    balanced across answer letters, with no 3+ consecutive identical letters.
  - Never use lazy options like `"All of the above"` or `"None of the above"`.
  - Distractors must reflect realistic misconceptions from the course.
- **Multiple-choice rigor**: Every `multi` question must have 2–3 correct
  answers and at least 1 plausible distractor; answers are sorted uppercase
  letters (e.g., `"ABD"`).
- **Language hygiene (`en-zh` / `en` exams)**: In English-exam mode, keep
  `stem` and `options` 100% English (zero stray CJK characters or full-width
  punctuation). Explanations (`explain`) and terminology `pitfall` may be in
  Chinese with key English terms noted in parentheses.
- **Multi-point explanation clarity**: Write explanations cleanly using `。` or
  `；` between distinct points (and a shared `：` lead-in when listing parallel
  items). The renderer automatically formats multi-point explanations into
  numbered lines (`1.`, `2.`, `3.`).

---

## 2. `suite.json` Manifest Schema

```json
{
  "course_title": "Course Name",
  "course_eyebrow": "COURSE CODE · FINAL REVIEW",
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
      "subtitle": "单选 · 多选 · 判断 · 术语 · 简答",
      "storage_key": "course-slug-set1-mistakes-v1",
      "data_file": "set1.json"
    },
    {
      "key": "terms",
      "kind": "terms",
      "file": "terminology.html",
      "short": "核心术语",
      "eyebrow": "TERMINOLOGY DRILL",
      "title": "全章节核心术语",
      "subtitle": "按章默写与两轮间隔错题复习",
      "storage_key": "course-slug-terms-mistakes-v1",
      "data_file": "terms.json"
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
    "terms": "Part IV · Terminology",
    "short": "Part V · Short Answer & Case"
  },
  "questions": [
    {
      "id": "s1q01",
      "chapter_no": 1,
      "type": "single",
      "points": 1,
      "stem": "Question stem text",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "A",
      "explain": "第一点解释。第二点区分干扰项。",
      "source": "第1章第8页"
    },
    {
      "id": "s1q02",
      "chapter_no": 1,
      "type": "multi",
      "points": 2,
      "stem": "Multi-select stem",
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
      "stem": "True or False statement",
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
  ],
  "terms": [
    {
      "id": "t1-01",
      "chapter_no": 1,
      "prompt": "negotiable instrument",
      "answer": "流通票据",
      "acceptable": ["可转让票据"],
      "pitfall": "区分流通票据与一般合同凭证。",
      "source": "第2章第3页"
    }
  ]
}
```

Any unused section (`single`, `multi`, `judge`, `terms`, `short`) may be empty
or omitted; the builder automatically hides unused parts and recalculates total
points dynamically.

---

## 5. Terminology Deck (`terms.json`) Schema

```json
[
  {
    "id": 1,
    "chapter": 1,
    "prompt": "correspondent bank",
    "answer": "代理行",
    "variants": ["代理银行"],
    "note": "可选易混提醒",
    "source": "第1章第21页",
    "sets": [1]
  }
]
```
