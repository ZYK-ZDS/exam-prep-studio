# Minimalist Study Design System

Inspired by editorial restraint and cognitive ergonomics (specifically the
monochrome-first + von Restorff philosophy popularized in modern design
portfolios like `gaurimenon.com/#design/this-portfolio`).

## Visual Tokens

- **Ground**: `#f4f4f3` (light) / `#121212` (dark)
- **Card surface**: `#ffffff` (light) / `#1b1b1b` (dark) with `1px solid`
  hairlines (`#e8e8e6` / `#292928`)
- **Ink**: `#111111` primary, `#444444` body, `#8c8c8a` metadata
- **Semantic color only (von Restorff effect)**:
  - Correct: `#15803d` on `#f2fbf5`
  - Wrong: `#c9372c` on `#fef4f3`
  - Mistake / Priority marker: `#e2552c` (tiny dot or subtle pill only)
  - Never use decorative blue/purple gradients, loud badges, or multi-hue chrome.

## Layout & Interaction Rules

1. **Balanced Two-Column Rhythm**: `720px` reading column + `44px` gutter +
   `220px` borderless sticky right-margin navigator (`>= 980px`). Collapses
   cleanly into a single centered column on tablets and phones.
2. **Rounded Floating Topbar**: Crisp white pill-bottom header linking every
   generated module in the suite, showing subtle cross-set mistake counts,
   Practice/Key switcher, and a tactile `Light / Dark` toggle.
3. **2px Top Progress Track**: Fixed hairline progress bar along the top edge
   of the viewport.
4. **Post-Check Locking**: Once a learner checks a question or grades the
   paper, all inputs inside that card disable immediately (`已检查`) and
   「收起反馈」 does not unlock them. Unlocking happens only on page reload,
   explicit 「清空重做」, mode switch, or 「开始下一轮 →」.
5. **2-Round Spaced Mistake Review**:
   - Wrong checked answers auto-enter `localStorage` mistakes (`correctRounds: 0`).
   - Manual `+ 错题` / `移出` supported on every card.
   - In mistake mode, each item can earn at most one pass per round; passing
     across 2 separate rounds graduates it out; any miss resets it to `0/2`.
6. **Numbered Multi-Point Explanations**: Explanations with multiple clauses
   automatically render as `1.`, `2.`, `3.` hanging-indent lines.
7. **Clean A4 Print**: `@media print` strips navigation chrome and outputs crisp
   black-on-white exam sheets or answer keys.
