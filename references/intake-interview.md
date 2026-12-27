# Intake Interview Guide

Before generating any notes or questions, confirm the user's exact needs in one
concise turn. Never generate unrequested modules or guess exam question types.

## 4 Questions to Confirm

1. **Scope & Materials**
   - Confirm the folder/files discovered by `extract_materials.py`.
   - Ask if any chapters are excluded from the exam or if there is a teacher
     syllabus / past paper to mirror.

2. **Exam & Explanation Language**
   - `zh`: Chinese questions + Chinese explanations.
   - `en-zh` *(common for bilingual/EMI courses)*: English question stems &
     options + Chinese explanations & pitfall notes.
   - `en`: Full English questions and explanations.

3. **Modules to Build** *(user picks any subset)*
   - **Knowledge Units (`knowledge`)**: Per-chapter high-yield units (core
     definition, mechanism/workflow, comparison tables, pitfalls, collapsible
     self-check Q&A).
   - **Interactive Quiz Sets (`quiz`)**: Specify how many sets (e.g., 1–4 sets)
     and which question types appear on the real exam:
     - Single Choice (`single`)
     - Multiple Choice (`multi`)
     - True / False (`judge`)
     - Terminology Translation / Recall (`terms`)
     - Short Answer / Practical Case (`short`, self-graded with revealable
       reference rubric)
   - **All-Chapter Terminology Drill (`terms`)**: Consolidated key-term recall
     deck across all chapters (especially valuable for bilingual/law/finance/med
     courses).

4. **Output Directory**
   - Default: `<course_dir>/study_suite/` (never overwrite raw lecture files).

## Defaults When User Says "You Decide"

If the user asks you to pick sensible defaults after inspecting their slides:
- Build **1 Knowledge Units page** + **2 Interactive Quiz Sets** (matching the
  subject's natural question mix).
- Include **Terminology Drill** only if the course contains substantial
  specialized bilingual vocabulary.
