# Intake Interview Guide

Before generating any notes or questions, confirm the user's exact needs in one
concise turn. Never generate unrequested modules or guess exam question types.

## 4 Questions to Confirm

1. **Scope & Materials**
   - Confirm the folder/files discovered by `extract_materials.py` (mention if
     any PDF has `low_text_pages` that may need visual/OCR review).
   - Ask if any chapters are excluded from the exam or if there is a teacher
     syllabus / past paper to mirror.

2. **Exam & Explanation Language** (`lang` in `suite.json`)
   - `zh`: Chinese questions + Chinese explanations (judge renders `正确 / 错误`).
   - `en-zh` *(common for bilingual/EMI courses)*: English question stems &
     options + Chinese explanations & pitfall notes (judge renders `True / False`).
   - `en`: Full English questions and explanations.

3. **Modules & Question Types to Build** *(user picks any subset)*
   - **Knowledge Units (`knowledge`)**: Per-chapter high-yield units (core
     conclusion, mechanism/workflow, comparison tables, pitfalls, collapsible
     self-check Q&A).
   - **Interactive Quiz Sets (`quiz`)**: Specify how many sets (e.g., 1–4 sets)
     and which question types appear on the real exam:
     - Single Choice (`single`)
     - Multiple Choice (`multi`)
     - True / False (`judge`)
     - Short Text / Fill-in (`terms`, optional)
     - Short Answer / Practical Case / Calculation (`short`, self-graded with
       revealable reference rubric + 2-round mistake tracking)
   - Ask if math formula rendering (`"math": true`) is needed for STEM/finance
     courses.

4. **Output Directory**
   - Default: `<course_dir>/study_suite/` (never overwrite raw lecture files).

---

## Subject-Aware Question Suggestions

Use this guide when proposing a default question mix (always let the user
override it):

| Subject Category | Suggested Question Mix | Notes |
|------------------|------------------------|-------|
| **Math / Stats / Physics / Accounting** | Single + Judge + Calculation (`short`) | Enable `"math": true`; verify every calculation step-by-step |
| **CS / Algorithms / Databases / Systems** | Single + Multi + Code Reading / Trace (`single`/`short`) | Use fenced ```` ```code``` ```` blocks; test edge cases & complexity |
| **Economics / Finance / International Trade** | Single + Multi + Judge + Case/Short Answer (`short`) | Emphasize mechanism comparisons, rule boundaries, and scenarios |
| **Law / History / Humanities / Management** | Single + Multi + Judge + Case/Essay Rubric (`short`) | Focus on principle application, element checklists, and pitfalls |

---

## Mirroring a Past Paper or Syllabus

If the user supplies a past exam paper or official syllabus:
1. Match its exact **section order, question types, counts, and point weights**
   (e.g., `20 × 1pt single + 10 × 2pt multi + 10 × 1pt judge + 4 × 5pt short`).
2. Keep the exact same cognitive difficulty and domain tone while authoring
   **fresh, non-plagiarized variations** grounded in the user's course slides.

## Defaults When User Says "You Decide"

If the user asks you to pick sensible defaults after inspecting their slides:
- Build **1 Knowledge Units page** + **2 Interactive Quiz Sets** matching the
  subject's natural question mix from the table above.
