#!/usr/bin/env python3
"""
Build a cohesive, offline-ready HTML study suite from a suite.json manifest.

Supports three modular page kinds (any subset chosen by the user):
  - knowledge : Chapter-grouped Knowledge Units (TL;DR, points, tables, pitfalls,
                collapsible self-check Q&A, live search, right-margin TOC)
  - quiz      : Interactive practice paper (any subset of single / multi / judge /
                terms / short; post-check locking; 2-round spaced mistake review;
                auto-numbered multi-point explanations; right-margin navigator)
  - terms     : Consolidated all-chapter terminology drill (2-round mistake review,
                post-check locking, chapter & exam-only filters)

Zero external dependencies (Python 3 stdlib only).

Usage:
  python3 scripts/build_study_suite.py <path/to/suite.json> --out <output_dir>
"""

import argparse
import html as html_lib
import json
from pathlib import Path

SHARED_CSS = r"""
:root {
  --bg: #f4f4f3;
  --surface: #ffffff;
  --fg: #111111;
  --fg-soft: #444444;
  --muted: #8c8c8a;
  --faint: #f3f3f2;
  --line: #e8e8e6;
  --line-2: #d6d6d3;
  --shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
  --shadow-hover: 0 2px 6px rgba(0, 0, 0, 0.05);
  --radius: 18px;
  --radius-sm: 10px;
  --ease: cubic-bezier(0.22, 1, 0.36, 1);

  --marker: #e2552c;
  --marker-soft: rgba(226, 85, 44, 0.09);
  --ok: #15803d;
  --ok-soft: #f2fbf5;
  --ok-line: #bbf0cd;
  --bad: #c9372c;
  --bad-soft: #fef4f3;
  --bad-line: #f5c6c2;

  --sans: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  --mono: "SF Mono", ui-monospace, "Menlo", monospace;
}

[data-theme="dark"] {
  --bg: #121212;
  --surface: #1b1b1b;
  --fg: #f3f3f2;
  --fg-soft: #b8b8b5;
  --muted: #787875;
  --faint: #232322;
  --line: #292928;
  --line-2: #3a3a38;
  --shadow: 0 1px 2px rgba(0, 0, 0, 0.25);
  --shadow-hover: 0 2px 8px rgba(0, 0, 0, 0.35);

  --marker: #f06d46;
  --marker-soft: rgba(240, 109, 70, 0.14);
  --ok: #4ade80;
  --ok-soft: rgba(74, 222, 128, 0.1);
  --ok-line: rgba(74, 222, 128, 0.28);
  --bad: #f87171;
  --bad-soft: rgba(248, 113, 113, 0.1);
  --bad-line: rgba(248, 113, 113, 0.3);
}

*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 84px; overflow-x: clip; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--fg);
  font-family: var(--sans);
  font-size: 15.5px;
  line-height: 1.7;
  overflow-x: clip;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  transition: background-color 0.2s var(--ease), color 0.2s var(--ease);
}
button, input, select, textarea { font: inherit; color: inherit; }
button { cursor: pointer; }
[hidden] { display: none !important; }
.sr-only {
  position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
  overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0;
}
:focus-visible { outline: 2px solid var(--fg); outline-offset: 2px; }

/* Progress hairline at top edge */
.progress-track {
  position: fixed; top: 0; left: 0; right: 0; z-index: 40;
  height: 2px; background: transparent; pointer-events: none;
}
.progress-fill { height: 100%; width: 0%; background: var(--fg); transition: width 0.28s var(--ease); }

/* Rounded floating topbar */
.topbar-wrap { position: sticky; top: 0; z-index: 30; padding: 0 16px; }
.topbar {
  max-width: 1120px; margin: 0 auto;
  background: color-mix(in srgb, var(--surface) 94%, transparent);
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--line); border-top: 0;
  border-radius: 0 0 22px 22px; box-shadow: var(--shadow); overflow: hidden;
}
.topbar-inner {
  padding: 0 24px; min-height: 58px;
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
}
.brand { font-size: 14.5px; font-weight: 650; letter-spacing: -0.01em; color: var(--fg); white-space: nowrap; flex: 0 0 auto; }
.suite-nav { display: flex; align-items: center; gap: 22px; overflow-x: auto; scrollbar-width: none; padding: 4px 0; }
.suite-nav::-webkit-scrollbar { display: none; }
.suite-link {
  position: relative; display: inline-flex; align-items: center; gap: 5px;
  text-decoration: none; color: var(--muted); font-size: 13.5px; font-weight: 500;
  padding: 6px 0; white-space: nowrap; transition: color 0.15s ease;
}
.suite-link:hover { color: var(--fg); }
.suite-link.current { color: var(--fg); font-weight: 600; }
.suite-link.current::after {
  content: ""; position: absolute; left: 0; right: 0; bottom: 0;
  height: 1.5px; background: var(--fg); border-radius: 2px;
}
.suite-dot { font-family: var(--mono); font-size: 10.5px; font-weight: 600; color: var(--marker); line-height: 1; }
.topbar-right { display: flex; align-items: center; gap: 14px; flex: 0 0 auto; }
.tabs { display: inline-flex; align-items: center; gap: 4px; background: var(--faint); padding: 3px; border-radius: 999px; }
.tabs button {
  border: 0; background: transparent; color: var(--muted);
  padding: 4px 13px; border-radius: 999px; font-size: 13px; font-weight: 560; transition: all 0.15s ease;
}
.tabs button:hover { color: var(--fg); }
.tabs button[aria-selected="true"] { background: var(--surface); color: var(--fg); box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06); }

.theme-switch {
  display: inline-flex; align-items: center; gap: 8px;
  border: 0; background: transparent; padding: 2px 0; font-size: 13px; color: var(--muted); transition: color 0.15s ease;
}
.theme-switch:hover { color: var(--fg); }
.switch-track { position: relative; width: 34px; height: 20px; border-radius: 999px; background: var(--line-2); }
.switch-thumb {
  position: absolute; top: 2px; left: 2px; width: 16px; height: 16px; border-radius: 999px;
  background: var(--surface); box-shadow: 0 1px 2px rgba(0, 0, 0, 0.15); transition: transform 0.2s var(--ease);
}
[data-theme="dark"] .switch-thumb { transform: translateX(14px); }

/* Balanced Two-Column Layout */
#shell { max-width: 1032px; margin: 0 auto; padding: 0 24px 80px; }
.page-grid {
  display: grid; grid-template-columns: minmax(0, 720px) 220px;
  gap: 44px; justify-content: center; align-items: start;
}
.page-main { min-width: 0; }

/* Quiet Right Margin Navigator */
.qnav { position: sticky; top: 84px; padding-top: 4px; min-width: 0; }
.qnav-head { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin: 0 0 14px; }
.qnav-title { font-size: 11.5px; font-weight: 650; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); }
.qnav-stat { font-family: var(--mono); font-size: 11.5px; color: var(--muted); font-variant-numeric: tabular-nums; }
.qnav-scroll {
  max-height: calc(100vh - 180px); overflow-y: auto;
  scrollbar-width: thin; scrollbar-color: var(--line-2) transparent; padding: 2px 4px 4px 0;
}
.qnav-group { margin-bottom: 14px; }
.qnav-group:last-child { margin-bottom: 0; }
.qnav-label { display: flex; align-items: center; justify-content: space-between; font-size: 11.5px; color: var(--muted); margin: 0 0 7px; }
.qnav-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; }
.qnav-grid.dense { grid-template-columns: repeat(6, 1fr); gap: 4px; }
.qnav-tile {
  position: relative; height: 28px; border-radius: 7px; border: 1px solid var(--line);
  background: var(--surface); color: var(--fg-soft); font-family: var(--mono); font-size: 11.5px; font-weight: 550;
  display: inline-grid; place-items: center; padding: 0; transition: all 0.14s ease;
}
.qnav-grid.dense .qnav-tile { height: 24px; border-radius: 6px; font-size: 10.5px; }
.qnav-tile:hover { border-color: var(--fg); color: var(--fg); }
.qnav-tile.answered { border-color: var(--fg); color: var(--fg); font-weight: 650; }
.qnav-tile.ok { background: var(--ok-soft); border-color: var(--ok-line); color: var(--ok); font-weight: 650; }
.qnav-tile.bad { background: var(--bad-soft); border-color: var(--bad-line); color: var(--bad); font-weight: 650; }
.qnav-tile.mistake::after {
  content: ""; position: absolute; top: -2px; right: -2px; width: 6px; height: 6px;
  border-radius: 999px; background: var(--marker); border: 1.5px solid var(--bg);
}
.qnav-list { display: flex; flex-direction: column; gap: 3px; }
.qnav-link {
  display: flex; align-items: baseline; gap: 6px; text-decoration: none;
  font-size: 12.5px; color: var(--fg-soft); padding: 4px 6px; border-radius: 6px;
  line-height: 1.4; transition: background-color 0.14s ease, color 0.14s ease;
}
.qnav-link:hover { background: var(--surface); color: var(--fg); }
.qnav-link .dot-must { width: 5px; height: 5px; border-radius: 99px; background: var(--marker); flex: 0 0 auto; align-self: center; }
.qnav-foot {
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  margin-top: 14px; padding-top: 12px; border-top: 1px solid var(--line);
}

/* Header & Control Bar */
.hero { padding: 46px 0 26px; }
.eyebrow { margin: 0 0 10px; font-size: 11.5px; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); }
.hero h1 { margin: 0 0 8px; font-size: clamp(28px, 4.2vw, 38px); line-height: 1.18; letter-spacing: -0.03em; font-weight: 700; color: var(--fg); }
.hero .sub { margin: 0; font-size: 15px; color: var(--muted); }

.control-bar {
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  padding: 0 0 18px; border-bottom: 1px solid var(--line); margin-bottom: 24px;
}
.mode-tabs { display: inline-flex; align-items: center; gap: 6px; }
.mode-btn {
  display: inline-flex; align-items: center; gap: 6px; height: 34px; padding: 0 14px;
  border-radius: 999px; border: 1px solid var(--line); background: var(--surface);
  color: var(--fg-soft); font-size: 13.5px; font-weight: 550; transition: all 0.16s var(--ease);
}
.mode-btn:hover { border-color: var(--line-2); color: var(--fg); }
.mode-btn[aria-pressed="true"] { background: var(--fg); border-color: var(--fg); color: var(--surface); }
.mode-count { font-family: var(--mono); font-size: 12px; opacity: 0.72; }
.mistake-dot { width: 6px; height: 6px; border-radius: 999px; background: var(--marker); display: inline-block; }

.filter-group { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.clean-select {
  appearance: none; -webkit-appearance: none; height: 34px; padding: 0 26px 0 11px;
  border-radius: 999px; border: 1px solid transparent;
  background: transparent url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%238c8c8a' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") no-repeat right 10px center;
  color: var(--fg-soft); font-size: 13px; font-weight: 520; cursor: pointer;
}
.clean-select:hover { background-color: var(--surface); color: var(--fg); }
.clean-search {
  height: 34px; width: 220px; max-width: 100%; padding: 0 13px;
  border-radius: 999px; border: 1px solid var(--line); background: var(--surface);
  color: var(--fg); font-size: 13.5px; transition: border-color 0.15s ease;
}
.clean-search::placeholder { color: var(--muted); }
.clean-search:focus { outline: none; border-color: var(--fg); }

.quiet-toggle {
  height: 34px; padding: 0 12px; border-radius: 999px; border: 1px solid transparent;
  background: transparent; color: var(--fg-soft); font-size: 13px; font-weight: 520; transition: all 0.15s ease;
}
.quiet-toggle:hover { background: var(--surface); color: var(--fg); }
.quiet-toggle[aria-pressed="true"] { background: var(--surface); border-color: var(--line-2); color: var(--fg); font-weight: 600; }

.storage-status {
  margin: 0 0 18px; padding: 10px 14px; border-radius: 12px;
  background: var(--bad-soft); border: 1px solid var(--bad-line); color: var(--bad); font-size: 13.5px;
}
.quickjump { display: flex; flex-wrap: wrap; gap: 6px 16px; margin: -8px 0 24px; }
.quickjump a { text-decoration: none; font-size: 13px; color: var(--muted); }
.quickjump a:hover { color: var(--fg); }

/* Banners & Empty States */
.round-banner {
  display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
  padding: 18px 22px; margin: 0 0 24px; box-shadow: var(--shadow);
}
.round-title { display: flex; align-items: center; gap: 8px; margin: 0 0 3px; font-size: 15px; font-weight: 650; color: var(--fg); }
.round-rule { margin: 0; font-size: 13px; color: var(--muted); }

.empty-state {
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
  padding: 48px 28px; text-align: center; margin: 8px 0 28px; box-shadow: var(--shadow);
}
.empty-state h3 { margin: 0 0 6px; font-size: 18px; font-weight: 650; color: var(--fg); }
.empty-state p { margin: 0 auto 20px; max-width: 380px; font-size: 14px; color: var(--muted); }

/* Sections & Cards */
.section { margin: 0 0 38px; scroll-margin-top: 84px; }
.section-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin: 0 0 14px; }
.section-head h2 { margin: 0; font-size: 12px; font-weight: 650; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); }
.section-head .note { margin: 0; font-size: 12.5px; color: var(--muted); }
.chapter-summary { margin: -6px 0 16px; font-size: 14px; color: var(--muted); }

.item, .term, .unit-card {
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
  padding: 24px 26px 20px; margin: 0 0 14px; box-shadow: var(--shadow);
  transition: border-color 0.18s var(--ease), box-shadow 0.18s var(--ease); scroll-margin-top: 86px;
}
.item:hover, .term:hover, .unit-card:hover { border-color: var(--line-2); box-shadow: var(--shadow-hover); }

.card-meta {
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  margin: 0 0 12px; font-size: 12px; color: var(--muted);
}
.card-meta-left { display: flex; align-items: center; gap: 8px; min-width: 0; }
.card-num { font-family: var(--mono); font-weight: 600; color: var(--fg-soft); }
.card-meta-right { display: flex; align-items: center; gap: 10px; flex: 0 0 auto; }

.mastery-text {
  font-family: var(--mono); font-size: 11.5px; font-weight: 600;
  color: var(--marker); background: var(--marker-soft); padding: 2px 8px; border-radius: 999px;
}
.mastery-text:empty { display: none; }
.mastery-text.graduated { color: var(--ok); background: var(--ok-soft); }
.priority-pill {
  font-size: 11.5px; font-weight: 600; padding: 1px 8px; border-radius: 999px;
  color: var(--muted); background: var(--faint);
}
.priority-pill.must { color: var(--marker); background: var(--marker-soft); }

.text-action {
  border: 0; background: transparent; padding: 2px 0;
  font-size: 12.5px; font-weight: 520; color: var(--muted); transition: color 0.14s ease;
}
.text-action:hover:not(:disabled) { color: var(--fg); }
.text-action:disabled { color: var(--marker); cursor: default; }
.text-action.remove-mistake:hover { color: var(--bad); }

/* Knowledge Unit Typography */
.unit-title { margin: 0 0 10px; font-size: 18px; font-weight: 660; line-height: 1.38; color: var(--fg); }
.unit-tldr {
  margin: 0 0 14px; padding: 10px 14px; border-radius: var(--radius-sm);
  background: var(--faint); font-size: 14.5px; font-weight: 560; color: var(--fg);
}
.unit-points { list-style: none; margin: 0 0 14px; padding: 0; display: flex; flex-direction: column; gap: 6px; }
.unit-points li { display: grid; grid-template-columns: 20px minmax(0, 1fr); gap: 4px; font-size: 14.5px; color: var(--fg-soft); }
.unit-table-wrap { overflow-x: auto; margin: 14px 0; border: 1px solid var(--line); border-radius: var(--radius-sm); }
.unit-table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
.unit-table th, .unit-table td { padding: 9px 12px; text-align: left; border-bottom: 1px solid var(--line); }
.unit-table tr:last-child td { border-bottom: 0; }
.unit-table th { background: var(--faint); font-weight: 620; color: var(--fg); }
.unit-table td { color: var(--fg-soft); }
.unit-pitfall {
  margin: 12px 0 0; padding: 10px 14px; border-radius: var(--radius-sm);
  background: var(--marker-soft); font-size: 13.8px; color: var(--fg-soft);
}
.unit-pitfall strong { color: var(--marker); }
.self-check {
  margin: 14px 0 0; padding: 12px 14px; border-radius: var(--radius-sm);
  border: 1px solid var(--line); background: var(--bg);
}
.self-check summary {
  cursor: pointer; font-size: 14px; font-weight: 600; color: var(--fg); list-style: none;
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
}
.self-check summary::-webkit-details-marker { display: none; }
.self-check summary::after { content: "展开答案"; font-size: 12px; font-weight: 500; color: var(--muted); flex: 0 0 auto; }
.self-check[open] summary::after { content: "收起"; }
.self-check-body { margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--line); font-size: 14px; color: var(--fg-soft); }

/* Quiz Stems, Options, Inputs & Locking */
.stem { margin: 0 0 16px; }
.stem .num { display: none; }
.stem-text { display: block; font-size: 16.5px; font-weight: 560; line-height: 1.62; color: var(--fg); }

.opts { display: flex; flex-direction: column; gap: 6px; }
.opt {
  position: relative; display: flex; align-items: flex-start; gap: 12px;
  padding: 10px 13px; border-radius: var(--radius-sm); border: 1px solid transparent;
  cursor: pointer; font-size: 15px; line-height: 1.58; color: var(--fg-soft); transition: all 0.14s ease;
}
.opt:hover { background: var(--faint); color: var(--fg); }
.opt input { position: absolute; opacity: 0; width: 1px; height: 1px; pointer-events: none; }
.opt .lt {
  flex: 0 0 22px; height: 22px; margin-top: 1px; display: inline-grid; place-items: center;
  border-radius: 999px; border: 1px solid var(--line-2); font-family: var(--mono);
  font-size: 11.5px; font-weight: 600; color: var(--muted); transition: all 0.14s ease;
}
.item[data-type="multi"] .opt .lt { border-radius: 5px; }
.opt .ot { flex: 1; }
.opt:has(input:checked), .opt.is-selected { background: var(--faint); border-color: var(--fg); color: var(--fg); }
.opt:has(input:checked) .lt, .opt.is-selected .lt { background: var(--fg); border-color: var(--fg); color: var(--surface); }
.opt.right, .opt.right:has(input:checked), .opt.right.is-selected { background: var(--ok-soft); border-color: var(--ok-line); color: var(--fg); }
.opt.right .lt, .opt.right:has(input:checked) .lt, .opt.right.is-selected .lt { background: var(--ok); border-color: var(--ok); color: #ffffff; }
[data-theme="dark"] .opt.right .lt, [data-theme="dark"] .opt.right:has(input:checked) .lt, [data-theme="dark"] .opt.right.is-selected .lt { color: #111111; }
.opt.wrong, .opt.wrong:has(input:checked), .opt.wrong.is-selected { background: var(--bad-soft); border-color: var(--bad-line); color: var(--fg); }
.opt.wrong .lt, .opt.wrong:has(input:checked) .lt, .opt.wrong.is-selected .lt { background: var(--bad); border-color: var(--bad); color: #ffffff; }
[data-theme="dark"] .opt.wrong .lt, [data-theme="dark"] .opt.wrong:has(input:checked) .lt, [data-theme="dark"] .opt.wrong.is-selected .lt { color: #111111; }

.judgebox { border: 0; margin: 0; padding: 0; display: inline-grid; grid-template-columns: repeat(2, 140px); gap: 8px; }
.judge-opt {
  position: relative; display: flex; align-items: center; justify-content: center; gap: 8px;
  height: 40px; border-radius: var(--radius-sm); border: 1px solid var(--line);
  cursor: pointer; font-size: 14.5px; font-weight: 550; color: var(--fg-soft); transition: all 0.14s ease;
}
.judge-opt:hover { background: var(--faint); color: var(--fg); }
.judge-opt input { position: absolute; opacity: 0; width: 1px; height: 1px; pointer-events: none; }
.judge-opt:has(input:checked), .judge-opt.is-selected { background: var(--fg); border-color: var(--fg); color: var(--surface); }
.judge-opt.right, .judge-opt.right:has(input:checked), .judge-opt.right.is-selected { background: var(--ok-soft); border-color: var(--ok-line); color: var(--ok); }
.judge-opt.wrong, .judge-opt.wrong:has(input:checked), .judge-opt.wrong.is-selected { background: var(--bad-soft); border-color: var(--bad-line); color: var(--bad); }

.short-area {
  width: 100%; min-height: 92px; padding: 11px 13px; border-radius: var(--radius-sm);
  border: 1px solid var(--line-2); background: var(--bg); color: var(--fg); font-size: 14.5px; resize: vertical;
}
.short-area:focus { outline: none; background: var(--surface); border-color: var(--fg); }
.short-area:disabled { opacity: 1; cursor: default; -webkit-text-fill-color: var(--fg); }

.term .row { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
.term .tq { margin: 0; flex: 1 1 260px; min-width: 0; font-size: 16.5px; font-weight: 580; line-height: 1.45; color: var(--fg); overflow-wrap: anywhere; }
.term .tq .num { display: none; }
.term-input-wrap { position: relative; flex: 1 1 220px; min-width: 180px; display: flex; align-items: center; }
.term input {
  width: 100%; height: 40px; border: 1px solid var(--line-2); border-radius: var(--radius-sm);
  padding: 6px 34px 6px 12px; font-size: 15px; background: var(--bg); color: var(--fg);
}
.term input::placeholder { color: var(--muted); }
.term input:focus { outline: none; background: var(--surface); border-color: var(--fg); }
.term input[data-result="correct"] { border-color: var(--ok-line); background: var(--ok-soft); }
.term input[data-result="incorrect"] { border-color: var(--bad-line); background: var(--bad-soft); }
.termstate { position: absolute; right: 11px; font-size: 14px; font-weight: 700; color: var(--muted); pointer-events: none; }
.termstate.okmark { color: var(--ok); }
.termstate.nomark { color: var(--bad); }
.print-line { display: none; }

.item.is-locked .opt, .item.is-locked .judge-opt { cursor: default; }
.item.is-locked .opt:not(.right):not(.wrong):hover,
.item.is-locked .judge-opt:not(.right):not(.wrong):hover { background: transparent; color: var(--fg-soft); }
.term.is-locked input:disabled { cursor: default; opacity: 1; -webkit-text-fill-color: var(--fg); }

/* Footer Buttons & Explanations */
.check-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-top: 14px; }
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  height: 36px; padding: 0 16px; border-radius: 999px; border: 1px solid var(--line-2);
  background: var(--surface); color: var(--fg); font-size: 13.5px; font-weight: 560;
  white-space: nowrap; transition: all 0.15s var(--ease);
}
.btn:hover:not(:disabled) { border-color: var(--fg); background: var(--faint); }
.btn:disabled { opacity: 0.4; cursor: not-allowed; }
.btn.sm { height: 30px; padding: 0 12px; font-size: 12.5px; border-color: var(--line); color: var(--fg-soft); }
.btn.sm:hover:not(:disabled) { border-color: var(--line-2); color: var(--fg); }
.btn.primary { background: var(--fg); border-color: var(--fg); color: var(--surface); }
.btn.primary:hover:not(:disabled) { opacity: 0.86; background: var(--fg); border-color: var(--fg); color: var(--surface); }
.btn.ghost { border-color: transparent; background: transparent; color: var(--muted); }
.btn.ghost:hover:not(:disabled) { background: var(--surface); color: var(--fg); }

.answer, .terma, .terma-key {
  margin: 16px 0 0; padding: 14px 0 0; border-top: 1px solid var(--line); font-size: 14px; line-height: 1.75;
}
.afb-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 6px; }
.afb { font-size: 13px; font-weight: 650; color: var(--muted); }
.afb.ok { color: var(--ok); }
.afb.bad { color: var(--bad); }
.prev-wrong { font-size: 12px; font-weight: 550; color: var(--marker); }
.akey { font-weight: 650; color: var(--fg); margin-bottom: 4px; }
.acn { color: var(--fg-soft); font-size: 13.8px; margin-top: 4px; }
.explain-lead { color: var(--fg-soft); font-size: 13.8px; margin: 6px 0 4px; }
.explain-list {
  list-style: none; margin: 6px 0 0; padding: 0; display: flex; flex-direction: column; gap: 5px;
  color: var(--fg-soft); font-size: 13.8px; line-height: 1.68;
}
.explain-list li { display: grid; grid-template-columns: 20px minmax(0, 1fr); gap: 4px; align-items: baseline; }
.explain-idx { font-family: var(--mono); font-size: 12.5px; font-weight: 600; color: var(--muted); font-variant-numeric: tabular-nums; }
.asrc { display: block; margin-top: 8px; font-size: 12px; color: var(--muted); }

.action-bar {
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
  padding: 14px 20px; margin: 26px 0 0; box-shadow: var(--shadow);
}
.action-bar-btns { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.score { font-size: 13.5px; color: var(--muted); font-variant-numeric: tabular-nums; }
.score strong { color: var(--fg); font-weight: 650; }
.opt-small { font-size: 13.5px; color: var(--muted); margin: 0 0 8px; line-height: 1.65; }
.answerbook-note { margin: 0 0 24px; font-size: 14px; color: var(--muted); }
.foot {
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  margin: 48px 0 0; padding-top: 18px; border-top: 1px solid var(--line); font-size: 12.5px; color: var(--muted);
}

@media (min-width: 980px) { .quickjump { display: none !important; } }
@media (max-width: 979px) {
  #shell { max-width: 740px; }
  .page-grid { grid-template-columns: minmax(0, 1fr); gap: 0; }
  .qnav { display: none; }
}
@media (max-width: 720px) {
  .topbar-wrap { padding: 0; }
  .topbar { border-radius: 0; border-left: 0; border-right: 0; }
  .topbar-inner { padding: 8px 16px; flex-wrap: wrap; gap: 8px 14px; min-height: 52px; }
  .brand { display: none; }
  .suite-nav { order: 2; width: 100%; gap: 16px; border-top: 1px solid var(--line); padding-top: 8px; }
  .topbar-right { width: 100%; justify-content: space-between; }
  #shell { padding: 0 16px 64px; }
  .hero { padding: 28px 0 20px; }
  .hero h1 { font-size: 26px; }
  .item, .term, .unit-card { padding: 18px 16px 16px; border-radius: 14px; }
  .judgebox { grid-template-columns: 1fr 1fr; width: 100%; }
  .term .tq, .term-input-wrap { flex-basis: 100%; }
  .clean-search { width: 100%; }
}

@media print {
  @page { size: A4; margin: 16mm 14mm; }
  body { background: #fff !important; color: #111 !important; font-size: 10pt; line-height: 1.55; }
  .topbar-wrap, .progress-track, .control-bar, .round-banner, .quickjump, .qnav,
  .check-row, .card-meta-right, .action-bar, .storage-status, .empty-state, .foot, .sr-only { display: none !important; }
  #shell { max-width: none; padding: 0; }
  .page-grid { display: block; }
  .hero { padding: 0 0 6mm; border-bottom: 1pt solid #ccc; margin-bottom: 6mm; }
  .hero h1 { font-size: 18pt; }
  .item, .term, .unit-card {
    box-shadow: none; border: 0; border-bottom: 1px solid #e2e2e2; border-radius: 0;
    padding: 3mm 0; margin: 0; background: #fff !important; break-inside: avoid;
  }
  .opt { padding: 0.5mm 0; border: 0; background: none !important; font-size: 9.8pt; }
  .opt .lt { border: 0; width: auto; height: auto; color: #111 !important; background: none !important; }
  .opt .lt::after { content: "."; }
  .term-input-wrap { display: none; }
  #practice .print-line { display: block; flex: 1; border-bottom: 1px solid #999; min-height: 5mm; }
  #practice .answer, #practice .terma { display: none !important; }
  #review .answer, #review .terma-key { display: block !important; font-size: 9pt; }
  * { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
}
"""

SHARED_EXPLAIN_JS = r"""
function formatExplainHTML(text) {
  const raw = String(text || '').trim();
  if (!raw) return '';
  let lead = '';
  let body = raw;
  const leadMatch = raw.match(/^([^。；]{4,36}：)(.+)$/);
  if (leadMatch && leadMatch[2].includes('；') && !leadMatch[2].split('；')[0].includes('。')) {
    if (/(演变|视角|方面|区分|包括|如下|特征|特点|优势|原则|步骤|要点)/.test(leadMatch[1])) {
      lead = leadMatch[1];
      body = leadMatch[2].trim();
    }
  }
  const parts = [];
  let buf = '', depth = 0, inQuote = false;
  for (const ch of body) {
    if (ch === '（' || ch === '(') depth++;
    else if (ch === '）' || ch === ')') depth = Math.max(0, depth - 1);
    else if (ch === '“') inQuote = true;
    else if (ch === '”') inQuote = false;
    else if (ch === '"') inQuote = !inQuote;
    buf += ch;
    if (depth === 0 && !inQuote && (ch === '。' || ch === '；')) {
      const seg = buf.trim();
      if (seg) parts.push(seg);
      buf = '';
    }
  }
  if (buf.trim()) parts.push(buf.trim());
  const parallelSemi = (body.match(/；/g) || []).length >= 2;
  const merged = [];
  for (const p of parts) {
    const clean = p.replace(/[。；]+$/, '');
    const isShort = merged.length > 0 && !parallelSemi && (
      clean.length <= 6 || (/^(故|且|但|不过|而是|不是|并非|两类)/.test(clean) && clean.length <= 12)
    );
    if (isShort) merged[merged.length - 1] += p;
    else merged.push(p);
  }
  const finalPts = merged.map(p => p.endsWith('；') ? p.slice(0, -1) + '。' : p);
  if (finalPts.length <= 1) return `<div class="acn">${esc(raw)}</div>`;
  const leadHTML = lead ? `<div class="explain-lead">${esc(lead)}</div>` : '';
  const itemsHTML = finalPts
    .map((pt, i) => `<li><span class="explain-idx">${i + 1}.</span><span>${esc(pt)}</span></li>`)
    .join('');
  return `${leadHTML}<ol class="explain-list">${itemsHTML}</ol>`;
}
"""


def render_suite_nav(modules: list[dict], current_key: str) -> str:
    links = []
    for m in modules:
        cls = "suite-link current" if m["key"] == current_key else "suite-link"
        aria = ' aria-current="page"' if m["key"] == current_key else ""
        sk = f' data-storage-key="{html_lib.escape(m["storage_key"])}"' if m.get("storage_key") else ""
        links.append(
            f'<a class="{cls}" href="{html_lib.escape(m["file"])}" data-suite-key="{html_lib.escape(m["key"])}"{sk}{aria}>'
            f'<span>{html_lib.escape(m["short"])}</span>'
            f'<span class="suite-dot" hidden></span></a>'
        )
    return "\n        ".join(links)


def theme_boot_js(theme_key: str) -> str:
    return (
        f"(function(){{try{{if(localStorage.getItem({json.dumps(theme_key)})==='dark')"
        f"document.documentElement.dataset.theme='dark';}}catch(e){{}}}})();"
    )


def build_knowledge_html(suite: dict, mod: dict, data: dict) -> str:
    theme_key = suite.get("theme_key", "exam-prep-theme-v1")
    nav_html = render_suite_nav(suite["modules"], mod["key"])
    data_json = json.dumps(data, ensure_ascii=False)
    return rf"""<!doctype html>
<html lang="zh-CN" data-page-kind="knowledge">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{html_lib.escape(suite["course_title"])} · {html_lib.escape(mod["title"])}</title>
<script>{theme_boot_js(theme_key)}</script>
<style>{SHARED_CSS}</style>
</head>
<body>
<div class="topbar-wrap">
  <nav class="topbar" aria-label="复习导航">
    <div class="topbar-inner">
      <span class="brand">{html_lib.escape(suite["course_title"])}</span>
      <div class="suite-nav">
        {nav_html}
      </div>
      <div class="topbar-right">
        <button type="button" class="theme-switch" id="theme-toggle" aria-label="切换明暗主题">
          <span id="theme-label">Light</span>
          <span class="switch-track" aria-hidden="true"><span class="switch-thumb"></span></span>
        </button>
      </div>
    </div>
  </nav>
</div>

<div id="shell">
  <div class="page-grid">
    <div class="page-main">
      <header class="hero">
        <p class="eyebrow" lang="en">{html_lib.escape(mod.get("eyebrow", "KNOWLEDGE UNITS"))}</p>
        <h1>{html_lib.escape(mod["title"])}</h1>
        <p class="sub">{html_lib.escape(mod.get("subtitle", ""))}</p>
      </header>

      <div class="control-bar" aria-label="筛选知识单元">
        <input type="search" class="clean-search" id="unit-search" placeholder="搜索知识点、概念或关键词…" aria-label="搜索知识单元">
        <div class="filter-group">
          <select class="clean-select" id="chapter-filter" aria-label="按章节筛选">
            <option value="all">全部章节</option>
          </select>
          <select class="clean-select" id="priority-filter" aria-label="按重要度筛选">
            <option value="all">全部重要度</option>
            <option value="must">仅必考</option>
            <option value="key">仅重点</option>
            <option value="freq">仅高频</option>
          </select>
          <button type="button" class="quiet-toggle" id="toggle-checks" aria-pressed="false">展开全部自测</button>
        </div>
      </div>

      <main id="main">
        <div class="empty-state" id="empty-state" hidden>
          <h3>没有匹配的知识单元</h3>
          <p>可以缩短关键词或重置章节与重要度筛选。</p>
          <button type="button" class="btn primary" id="reset-filter">重置筛选</button>
        </div>
        <div id="units-root"></div>
      </main>

      <footer class="foot">
        <span>{html_lib.escape(suite["course_title"])} · Knowledge Units</span>
        <button type="button" class="text-action" id="print-btn">打印 / 存为 PDF</button>
      </footer>
    </div>

    <aside class="qnav" aria-label="知识单元导航">
      <div class="qnav-head">
        <span class="qnav-title">知识导航</span>
        <span class="qnav-stat" id="qnav-stat">0 单元</span>
      </div>
      <div class="qnav-scroll" id="qnav-map"></div>
      <div class="qnav-foot">
        <span></span>
        <button type="button" class="text-action" id="qnav-top">回到顶部 ↑</button>
      </div>
    </aside>
  </div>
</div>

<script>
'use strict';
const DATA = {data_json};
const THEME_KEY = {json.dumps(theme_key)};
const esc = s => String(s || '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
{SHARED_EXPLAIN_JS}

const priorityLabel = {{ must: '必考', key: '重点', freq: '高频', info: '了解' }};
const root = document.getElementById('units-root');
const qnavMap = document.getElementById('qnav-map');
const chapSelect = document.getElementById('chapter-filter');
const prioSelect = document.getElementById('priority-filter');
const searchInput = document.getElementById('unit-search');

const unitRecords = [];

for (const ch of (DATA.chapters || [])) {{
  chapSelect.add(new Option(ch.title, String(ch.chapter_no)));
  const sec = document.createElement('section');
  sec.className = 'section';
  sec.dataset.chapter = String(ch.chapter_no);
  sec.innerHTML = `<div class="section-head"><h2>${{esc(ch.title)}}</h2><p class="note">${{(ch.units || []).length}} 单元</p></div>`
    + (ch.summary ? `<p class="chapter-summary">${{esc(ch.summary)}}</p>` : '');

  const navGroup = document.createElement('div');
  navGroup.className = 'qnav-group';
  navGroup.dataset.chapter = String(ch.chapter_no);
  navGroup.innerHTML = `<div class="qnav-label"><span>${{esc(ch.title)}}</span></div><div class="qnav-list"></div>`;
  const navList = navGroup.querySelector('.qnav-list');

  (ch.units || []).forEach((u, idx) => {{
    const card = document.createElement('article');
    card.className = 'unit-card';
    card.id = 'unit-' + u.id;
    const pKey = u.priority || 'key';
    const pText = priorityLabel[pKey] || '';
    const pointsHTML = (u.points && u.points.length)
      ? `<ul class="unit-points">${{u.points.map((pt, i) => `<li><span class="explain-idx">${{i + 1}}.</span><span>${{esc(pt)}}</span></li>`).join('')}}</ul>`
      : '';
    const tableHTML = (u.table && u.table.headers && u.table.rows)
      ? `<div class="unit-table-wrap"><table class="unit-table"><thead><tr>${{u.table.headers.map(h => `<th>${{esc(h)}}</th>`).join('')}}</tr></thead><tbody>${{u.table.rows.map(r => `<tr>${{r.map(c => `<td>${{esc(c)}}</td>`).join('')}}</tr>`).join('')}}</tbody></table></div>`
      : '';
    const pitfallHTML = u.pitfall
      ? `<div class="unit-pitfall"><strong>易混提醒：</strong>${{esc(u.pitfall)}}</div>`
      : '';
    const selfCheckHTML = (u.self_check && u.self_check.q)
      ? `<details class="self-check"><summary>${{esc(u.self_check.q)}}</summary><div class="self-check-body">${{formatExplainHTML(u.self_check.a)}}</div></details>`
      : '';
    const srcHTML = u.source ? `<span class="asrc">课件来源 · ${{esc(u.source)}}</span>` : '';

    card.innerHTML = `<div class="card-meta">`
      + `<div class="card-meta-left"><span class="card-num">${{String(idx + 1).padStart(2, '0')}}</span><span>${{esc(ch.title)}}</span></div>`
      + `<div class="card-meta-right">${{pText ? `<span class="priority-pill ${{pKey === 'must' ? 'must' : ''}}">${{pText}}</span>` : ''}}</div>`
      + `</div>`
      + `<h3 class="unit-title">${{esc(u.title)}}</h3>`
      + (u.tldr ? `<p class="unit-tldr">${{esc(u.tldr)}}</p>` : '')
      + pointsHTML + tableHTML + pitfallHTML + selfCheckHTML + srcHTML;
    sec.appendChild(card);

    const a = document.createElement('a');
    a.className = 'qnav-link';
    a.href = '#unit-' + u.id;
    a.innerHTML = `${{pKey === 'must' ? '<i class="dot-must"></i>' : ''}}<span>${{esc(u.title)}}</span>`;
    navList.appendChild(a);

    const searchBlob = [ch.title, u.title, u.tldr, ...(u.points || []), u.pitfall, u.self_check?.q, u.self_check?.a, u.source].join(' ').toLowerCase();
    unitRecords.push({{ chapter: String(ch.chapter_no), priority: pKey, searchBlob, card, link: a }});
  }});

  root.appendChild(sec);
  qnavMap.appendChild(navGroup);
}}

function applyFilters() {{
  const chap = chapSelect.value;
  const prio = prioSelect.value;
  const tokens = searchInput.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  let visible = 0;

  for (const rec of unitRecords) {{
    const ok = (chap === 'all' || rec.chapter === chap)
      && (prio === 'all' || rec.priority === prio)
      && (!tokens.length || tokens.every(t => rec.searchBlob.includes(t)));
    rec.card.hidden = !ok;
    rec.link.hidden = !ok;
    if (ok) visible++;
  }}

  root.querySelectorAll('.section').forEach(sec => {{
    const cnt = sec.querySelectorAll('.unit-card:not([hidden])').length;
    sec.hidden = cnt === 0;
  }});
  qnavMap.querySelectorAll('.qnav-group').forEach(g => {{
    const cnt = g.querySelectorAll('.qnav-link:not([hidden])').length;
    g.hidden = cnt === 0;
  }});
  document.getElementById('qnav-stat').textContent = `${{visible}} 单元`;
  document.getElementById('empty-state').hidden = visible > 0;
}}

chapSelect.addEventListener('change', applyFilters);
prioSelect.addEventListener('change', applyFilters);
searchInput.addEventListener('input', applyFilters);
document.getElementById('reset-filter').addEventListener('click', () => {{
  chapSelect.value = 'all'; prioSelect.value = 'all'; searchInput.value = '';
  applyFilters();
}});

let allOpen = false;
const toggleBtn = document.getElementById('toggle-checks');
toggleBtn.addEventListener('click', () => {{
  allOpen = !allOpen;
  toggleBtn.setAttribute('aria-pressed', String(allOpen));
  toggleBtn.textContent = allOpen ? '收起全部自测' : '展开全部自测';
  document.querySelectorAll('.self-check').forEach(d => {{ d.open = allOpen; }});
}});

document.getElementById('qnav-top').addEventListener('click', () => window.scrollTo({{ top: 0, behavior: 'smooth' }}));
document.getElementById('print-btn').addEventListener('click', () => window.print());

// Refresh cross-set mistake counts in topbar
document.querySelectorAll('.suite-link[data-storage-key]').forEach(link => {{
  const dot = link.querySelector('.suite-dot');
  try {{
    const raw = localStorage.getItem(link.dataset.storageKey);
    const parsed = raw ? JSON.parse(raw) : null;
    const count = parsed && parsed.mistakes ? Object.keys(parsed.mistakes).length : 0;
    dot.hidden = count === 0; dot.textContent = String(count);
  }} catch {{ dot.hidden = true; }}
}});

const themeLabel = document.getElementById('theme-label');
const syncTheme = () => {{ themeLabel.textContent = document.documentElement.dataset.theme === 'dark' ? 'Dark' : 'Light'; }};
syncTheme();
document.getElementById('theme-toggle').addEventListener('click', () => {{
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  if (next === 'dark') document.documentElement.dataset.theme = 'dark';
  else delete document.documentElement.dataset.theme;
  try {{ localStorage.setItem(THEME_KEY, next); }} catch {{}}
  syncTheme();
}});

applyFilters();
</script>
</body>
</html>
"""


def build_quiz_html(suite: dict, mod: dict, data: dict) -> str:
    theme_key = suite.get("theme_key", "exam-prep-theme-v1")
    nav_html = render_suite_nav(suite["modules"], mod["key"])
    chapters_list = ["跨章综合", *suite.get("chapters", [])]
    data_json = json.dumps(data, ensure_ascii=False)
    chapters_json = json.dumps(chapters_list, ensure_ascii=False)
    storage_key_json = json.dumps(mod["storage_key"], ensure_ascii=False)

    return rf"""<!doctype html>
<html lang="zh-CN" data-page-kind="quiz">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{html_lib.escape(suite["course_title"])} · {html_lib.escape(mod["title"])}</title>
<script>{theme_boot_js(theme_key)}</script>
<style>{SHARED_CSS}</style>
</head>
<body>
<div class="progress-track" aria-hidden="true"><div class="progress-fill" id="progress-fill"></div></div>
<div class="topbar-wrap">
  <nav class="topbar" aria-label="复习导航">
    <div class="topbar-inner">
      <span class="brand">{html_lib.escape(suite["course_title"])}</span>
      <div class="suite-nav">
        {nav_html}
      </div>
      <div class="topbar-right">
        <div class="tabs" role="tablist" aria-label="视图模式">
          <button type="button" role="tab" id="tab-practice" aria-controls="practice" aria-selected="true">练习</button>
          <button type="button" role="tab" id="tab-review" aria-controls="review" aria-selected="false" tabindex="-1">答案</button>
        </div>
        <button type="button" class="theme-switch" id="theme-toggle" aria-label="切换明暗主题">
          <span id="theme-label">Light</span>
          <span class="switch-track" aria-hidden="true"><span class="switch-thumb"></span></span>
        </button>
      </div>
    </div>
  </nav>
</div>

<div id="shell">
  <div class="page-grid">
    <div class="page-main">
      <header class="hero">
        <p class="eyebrow" lang="en">{html_lib.escape(mod.get("eyebrow", "FINAL REVIEW"))}</p>
        <h1>{html_lib.escape(mod["title"])}</h1>
        <p class="sub">{html_lib.escape(mod.get("subtitle", ""))}</p>
      </header>

      <div class="control-bar" aria-label="筛选与范围">
        <div class="mode-tabs" role="group" aria-label="练习范围">
          <button type="button" class="mode-btn" data-mode="all" aria-pressed="true">
            全部题目 <span class="mode-count" id="badge-all">0</span>
          </button>
          <button type="button" class="mode-btn" data-mode="mistakes" aria-pressed="false">
            <span class="mistake-dot" id="mistake-dot" hidden></span>
            错题复习 <span class="mode-count" id="badge-mistakes">0</span>
          </button>
        </div>
        <div class="filter-group">
          <select class="clean-select" id="part-filter" aria-label="按题型筛选">
            <option value="all">全部题型</option>
          </select>
          <select class="clean-select" id="chapter-filter" aria-label="按章节筛选">
            <option value="all">全部章节</option>
          </select>
        </div>
      </div>

      <p class="storage-status" id="storage-status" role="status" hidden></p>

      <main id="main">
        <section id="practice" class="panel active" role="tabpanel" aria-labelledby="tab-practice">
          <div class="round-banner" id="round-help" hidden>
            <div>
              <p class="round-title">
                <span class="mistake-dot" aria-hidden="true"></span>
                <span id="round-status" role="status">正在进行第 1 轮错题复习</span>
              </p>
              <p class="round-rule">每轮每题最多记对一次 · 分两轮答对自动移出 · 答错重新累计</p>
            </div>
            <button type="button" class="btn primary" id="next-round">开始下一轮 →</button>
          </div>

          <nav class="quickjump" id="practice-jump" aria-label="题型跳转"></nav>

          <div class="empty-state" id="empty-state" hidden>
            <h3 id="empty-title">错题本还是空的</h3>
            <p id="empty-desc">答错的题目会自动收录到这里，也可以在任意题右上角点击「+ 错题」手动加入。</p>
            <button type="button" class="btn primary" id="empty-action">返回全部题目</button>
          </div>

          <div id="sections-root"></div>

          <div class="action-bar" id="action-bar">
            <div class="action-bar-btns">
              <button type="button" class="btn primary" id="grade">批改当前范围</button>
              <button type="button" class="btn" id="clear-feedback">收起反馈</button>
              <button type="button" class="btn ghost" id="reset">清空重做</button>
            </div>
            <span class="score" id="score" role="status" aria-live="polite">已答 0 / 0</span>
          </div>
        </section>

        <section id="review" class="panel" role="tabpanel" aria-labelledby="tab-review" hidden>
          <p class="answerbook-note" id="answerbook-heading">参考答案与解析</p>
          <div id="answerbook"></div>
          <div style="margin-top: 24px;">
            <button class="btn" id="to-practice" type="button">← 返回练习</button>
          </div>
        </section>
      </main>

      <footer class="foot">
        <span>{html_lib.escape(suite["course_title"])} · {html_lib.escape(mod.get("eyebrow", "QUIZ"))}</span>
        <button type="button" class="text-action" id="print-btn">打印 / 存为 PDF</button>
      </footer>
    </div>

    <aside class="qnav" aria-label="题目导航">
      <div class="qnav-head">
        <span class="qnav-title">题目导航</span>
        <span class="qnav-stat" id="qnav-stat">0 / 0</span>
      </div>
      <div class="qnav-scroll" id="qnav-map"></div>
      <div class="qnav-foot">
        <button type="button" class="text-action" id="qnav-grade">批改全部</button>
        <button type="button" class="text-action" id="qnav-top">回到顶部 ↑</button>
      </div>
    </aside>
  </div>
</div>

<script>
'use strict';
const DATA = {data_json};
const CHAPTERS = {chapters_json};
const STORAGE_KEY = {storage_key_json};
const THEME_KEY = {json.dumps(theme_key)};

const esc = s => String(s || '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
const canon = s => String(s || '').normalize('NFKC').trim().toLowerCase()
  .replace(/[\s\u3000，,。\.、；;：:（）()“”‘’'"·\-]/g, '').replace(/（.*?）/g, '');
{SHARED_EXPLAIN_JS}

function termAccept(t, s) {{
  const a = canon(s);
  if (!a) return false;
  const candidates = [t.answer, ...(t.acceptable || [])].map(canon);
  if (candidates.includes(a)) return true;
  const a2 = String(s).normalize('NFKC').trim().replace(/[（(].*?[)）]/g, '').replace(/\s/g, '').toLowerCase();
  return candidates.map(x => x.replace(/[（()）]/g, '')).includes(a2);
}}

function itemChapterKey(raw) {{
  if (raw.chapter === '跨章综合' || raw.chapter_no === 0) return '0';
  return String(raw.chapter_no || 0);
}}

function chapterLabel(key) {{
  const n = Number(key);
  if (!n || !CHAPTERS[n]) return CHAPTERS[0] || '综合';
  return `第${{n}}章 ${{CHAPTERS[n]}}`;
}}

function sourceLabel(item) {{
  const raw = item.source;
  const text = typeof raw === 'string' ? raw : raw?.pages_en || raw?.pages || '';
  return text ? `<span class="asrc">课件来源 · ${{esc(text)}}</span>` : '';
}}

const storageStatus = document.getElementById('storage-status');
function storageUnavailable() {{
  storageStatus.hidden = false;
  storageStatus.textContent = '浏览器无法访问本地存储。当前错题进度可能在刷新后丢失。';
}}

function loadProgress() {{
  try {{
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
    if (saved && Number.isSafeInteger(saved.round) && saved.round > 0 &&
        saved.mistakes && typeof saved.mistakes === 'object' && !Array.isArray(saved.mistakes)) {{
      return {{
        round: saved.round,
        mode: saved.mode === 'mistakes' ? 'mistakes' : 'all',
        part: typeof saved.part === 'string' ? saved.part : 'all',
        chapter: typeof saved.chapter === 'string' ? saved.chapter : 'all',
        mistakes: saved.mistakes,
      }};
    }}
  }} catch {{ storageUnavailable(); }}
  return {{ round: 1, mode: 'all', part: 'all', chapter: 'all', mistakes: {{}} }};
}}

const progress = loadProgress();
let hadMistakesThisSession = Object.keys(progress.mistakes).length > 0;
let gradedSnapshot = false;

function saveProgress() {{
  try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(progress)); storageStatus.hidden = true; }}
  catch {{ storageUnavailable(); }}
  refreshSuiteDots();
}}

function refreshSuiteDots() {{
  document.querySelectorAll('.suite-link[data-storage-key]').forEach(link => {{
    const dot = link.querySelector('.suite-dot');
    const key = link.dataset.storageKey;
    try {{
      let count = 0;
      if (key === STORAGE_KEY) count = Object.keys(progress.mistakes).length;
      else {{
        const raw = localStorage.getItem(key);
        const parsed = raw ? JSON.parse(raw) : null;
        if (parsed && parsed.mistakes) count = Object.keys(parsed.mistakes).length;
      }}
      dot.hidden = count === 0; dot.textContent = String(count);
    }} catch {{ dot.hidden = true; }}
  }});
}}

const PART_DEFAULTS = {{
  single: ['Single Choice', '单选题'],
  multi:  ['Multiple Choice', '多选题'],
  judge:  ['True or False', '判断题'],
  terms:  ['Terminology', '术语题'],
  short:  ['Short Answer & Case', '简答 / 案例'],
}};
const partOrder = ['single', 'multi', 'judge', 'terms', 'short'];
const customTitles = DATA.part_titles || {{}};

const rawQuestions = DATA.questions || [];
const rawTerms = DATA.terms || [];
const allItems = [];
for (const part of partOrder) {{
  if (part === 'terms') {{
    rawTerms.forEach((t, i) => allItems.push({{
      kind: 'term', id: t.id, part: 'terms', chapterKey: itemChapterKey(t),
      num: i + 1, pts: t.points || 1, data: t,
    }}));
  }} else {{
    const list = rawQuestions.filter(q => q.type === part);
    list.forEach((q, i) => allItems.push({{
      kind: part === 'short' ? 'short' : 'question',
      id: q.id, part, chapterKey: itemChapterKey(q),
      num: i + 1, pts: q.points || (part === 'multi' ? 2 : part === 'short' ? 5 : 1), data: q,
    }}));
  }}
}}

const activeParts = partOrder.filter(p => allItems.some(it => it.part === p));
const partSelect = document.getElementById('part-filter');
const chapSelect = document.getElementById('chapter-filter');
activeParts.forEach(p => partSelect.add(new Option(PART_DEFAULTS[p][1], p)));
const presentChapters = [...new Set(allItems.map(it => it.chapterKey))].sort((a, b) => (a === '0' ? 1 : b === '0' ? -1 : Number(a) - Number(b)));
presentChapters.forEach(ck => chapSelect.add(new Option(chapterLabel(ck), ck)));
document.getElementById('badge-all').textContent = String(allItems.length);

const cardRefs = new Map();
const reviewRefs = new Map();
const practiceSections = new Map();
const reviewSections = new Map();
let visibleItems = [...allItems];

function formatWrongAnswer(item, raw) {{
  if (!raw) return '';
  if (item.kind === 'term') return raw;
  if (item.data.type === 'judge') return raw === 'T' ? 'True' : raw === 'F' ? 'False' : raw;
  return raw.split('').join(', ');
}}

function updateMistakeUI(item, graduatedNow = false) {{
  const ref = cardRefs.get(item.id);
  const mistake = progress.mistakes[item.id];
  const inMistake = Boolean(mistake);
  ref.navTile.classList.toggle('mistake', inMistake);
  ref.addBtn.hidden = inMistake;
  ref.addBtn.disabled = inMistake;
  ref.removeBtn.hidden = !inMistake;
  if (graduatedNow) {{
    ref.masteryEl.className = 'mastery-text graduated';
    ref.masteryEl.textContent = '已分两轮答对，移出错题';
  }} else if (inMistake) {{
    ref.masteryEl.className = 'mastery-text';
    ref.masteryEl.textContent = `错题 ${{mistake.correctRounds}}/2`;
  }} else {{
    ref.masteryEl.className = 'mastery-text';
    ref.masteryEl.textContent = '';
  }}
}}

function refreshMistakeCounters() {{
  const total = Object.keys(progress.mistakes).length;
  if (total > 0) hadMistakesThisSession = true;
  document.getElementById('badge-mistakes').textContent = String(total);
  document.getElementById('mistake-dot').hidden = total === 0;
}}

function updateMistakes(item, rawAnswer, correct) {{
  const key = item.id;
  const mistake = progress.mistakes[key];
  if (!correct) {{
    progress.mistakes[key] = {{ lastWrong: rawAnswer, correctRounds: 0, lastCorrectRound: null }};
    updateMistakeUI(item, false); saveProgress(); refreshMistakeCounters();
    return;
  }}
  if (progress.mode === 'mistakes' && mistake && mistake.lastCorrectRound !== progress.round) {{
    if (mistake.correctRounds === 1) {{
      delete progress.mistakes[key];
      updateMistakeUI(item, true); saveProgress(); refreshMistakeCounters();
      return;
    }}
    mistake.correctRounds = 1;
    mistake.lastCorrectRound = progress.round;
    updateMistakeUI(item, false); saveProgress(); refreshMistakeCounters();
  }}
}}

function questionAnswerHTML(q) {{
  if (q.type === 'short') {{
    return `<div class="akey">参考答案</div>${{formatExplainHTML(q.answer)}}${{q.explain ? `<div class="explain-lead">采分与解析：</div>${{formatExplainHTML(q.explain)}}` : ''}}${{sourceLabel(q)}}`;
  }}
  let keytext = q.answer.split('').map(c => c === 'T' ? 'True' : c === 'F' ? 'False' : c).join(', ');
  if (q.type === 'single') keytext = q.answer + '. ' + q.options['ABCD'.indexOf(q.answer)];
  return `<div class="akey">Answer: ${{esc(keytext)}}</div>${{formatExplainHTML(q.explain)}}${{sourceLabel(q)}}`;
}}

function termAnswerHTML(t) {{
  const variants = (t.acceptable && t.acceptable.length) ? t.acceptable.join('、') : '同标准译名';
  const pitfallHTML = t.pitfall
    ? (t.pitfall.includes('；') ? `<div class="explain-lead">易混提醒：</div>${{formatExplainHTML(t.pitfall)}}` : `<div class="acn">易混提醒：${{esc(t.pitfall)}}</div>`)
    : '';
  return `<div class="akey">${{esc(t.answer)}}</div><div class="acn">可接受译法：${{esc(variants)}}</div>${{pitfallHTML}}${{sourceLabel(t)}}`;
}}

function makeCardHeader(item, interactive) {{
  const numStr = String(item.num).padStart(2, '0');
  const chText = chapterLabel(item.chapterKey);
  const typeNote = item.part === 'multi' ? ` · 多选 ${{item.pts}}分` : item.part === 'short' ? ` · 主观 ${{item.pts}}分` : '';
  const rightHTML = interactive
    ? `<span class="mastery-text" role="status"></span><button type="button" class="text-action add-mistake">+ 错题</button><button type="button" class="text-action remove-mistake" hidden>移出</button>`
    : '';
  return `<div class="card-meta"><div class="card-meta-left"><span class="card-num">${{numStr}}</span><span>${{esc(chText)}}${{typeNote}}</span></div><div class="card-meta-right">${{rightHTML}}</div></div>`;
}}

const sectionsRoot = document.getElementById('sections-root');
const answerbook = document.getElementById('answerbook');
const qnavMapEl = document.getElementById('qnav-map');

function jumpToItem(id) {{
  const inReview = !document.getElementById('review').hidden;
  const target = inReview ? reviewRefs.get(id) : cardRefs.get(id)?.el;
  if (target && !target.hidden) target.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
}}

for (const part of activeParts) {{
  const groupItems = allItems.filter(it => it.part === part);
  const title = customTitles[part] || PART_DEFAULTS[part][0];
  const shortTitle = PART_DEFAULTS[part][1];
  const partPts = groupItems.reduce((a, b) => a + b.pts, 0);

  const sec = document.createElement('section');
  sec.className = 'section'; sec.id = 'part-' + part; sec.dataset.part = part;
  sec.innerHTML = `<div class="section-head"><h2>${{esc(title)}}</h2><p class="note">${{groupItems.length}} 题 · ${{partPts}} 分</p></div>`;
  practiceSections.set(part, sec);

  const rSec = document.createElement('section');
  rSec.className = 'section'; rSec.dataset.part = part;
  rSec.innerHTML = `<div class="section-head"><h2>${{esc(title)}} · Answers</h2><p class="note">${{groupItems.length}} 题</p></div>`;
  reviewSections.set(part, rSec);

  const navGroup = document.createElement('div');
  navGroup.className = 'qnav-group'; navGroup.dataset.part = part;
  navGroup.innerHTML = `<div class="qnav-label"><span>${{esc(shortTitle)}}</span><span class="qnav-cnt"></span></div><div class="qnav-grid"></div>`;
  const navGrid = navGroup.querySelector('.qnav-grid');

  for (const item of groupItems) {{
    const tile = document.createElement('button');
    tile.type = 'button'; tile.className = 'qnav-tile';
    tile.textContent = String(item.num); tile.dataset.id = item.id;
    tile.addEventListener('click', () => jumpToItem(item.id));
    navGrid.appendChild(tile);

    const art = document.createElement('article');
    art.id = 'ask-' + item.id; art.dataset.id = item.id;
    const feedbackId = 'feedback-' + item.id;

    if (item.kind === 'term') {{
      const t = item.data;
      art.className = 'term';
      art.innerHTML = `${{makeCardHeader(item, true)}}<div class="row"><label class="tq" for="term-${{t.id}}"><span class="num">${{item.num}}.</span><span>${{esc(t.prompt)}}</span></label><div class="term-input-wrap"><input id="term-${{t.id}}" type="text" autocomplete="off" spellcheck="false" placeholder="输入答案，按 Enter 检查"><span class="termstate" aria-hidden="true"></span></div><span class="print-line" aria-hidden="true"></span></div><div class="check-row"><button type="button" class="btn sm check-btn" aria-controls="${{feedbackId}}">检查答案</button></div><div id="${{feedbackId}}" class="terma" role="status" hidden></div>`;
      sec.appendChild(art);

      const ref = {{
        el: art, checkBtn: art.querySelector('.check-btn'), input: art.querySelector('input'),
        stateEl: art.querySelector('.termstate'), answerEl: art.querySelector('.terma'),
        addBtn: art.querySelector('.add-mistake'), removeBtn: art.querySelector('.remove-mistake'),
        masteryEl: art.querySelector('.mastery-text'), navTile: tile, checkedState: null, locked: false,
      }};
      cardRefs.set(t.id, ref);
      ref.checkBtn.addEventListener('click', () => checkTerm(item));
      bindMistakeButtons(item, ref);
      ref.input.addEventListener('keydown', e => {{
        if (e.key === 'Enter' && !e.isComposing && e.keyCode !== 229) {{ e.preventDefault(); if (!ref.locked) checkTerm(item); }}
      }});
      ref.input.addEventListener('input', () => {{ if (ref.locked) return; clearSingleFeedback(item); updateProgressLine(); }});
      updateMistakeUI(item, false);

      const rArt = document.createElement('article');
      rArt.className = 'term'; rArt.dataset.id = t.id;
      rArt.innerHTML = `${{makeCardHeader(item, false)}}<div class="row"><div class="tq"><span class="num">${{item.num}}.</span>${{esc(t.prompt)}}</div></div><div class="terma-key">${{termAnswerHTML(t)}}</div>`;
      rSec.appendChild(rArt); reviewRefs.set(t.id, rArt);
    }} else {{
      const q = item.data;
      art.className = 'item'; art.dataset.type = q.type;
      let bodyHTML = `${{makeCardHeader(item, true)}}<p class="stem"><span class="num">${{item.num}}.</span><span class="stem-text">${{esc(q.stem)}}</span></p>`;
      if (q.type === 'judge') {{
        bodyHTML += `<fieldset class="judgebox"><legend class="sr-only">Choose True or False</legend><label class="judge-opt" data-val="T"><input type="radio" name="ans-${{q.id}}" value="T">True</label><label class="judge-opt" data-val="F"><input type="radio" name="ans-${{q.id}}" value="F">False</label></fieldset>`;
      }} else if (q.type === 'short') {{
        bodyHTML += `<textarea class="short-area" id="short-${{q.id}}" placeholder="先写下你的答题要点，再点击「查看参考答案」核对…"></textarea>`;
      }} else {{
        const optsHTML = q.options.map((t, i) => {{
          const lt = 'ABCD'[i];
          return `<label class="opt" data-letter="${{lt}}"><input type="${{q.type === 'single' ? 'radio' : 'checkbox'}}" name="ans-${{q.id}}" value="${{lt}}"><span class="lt">${{lt}}</span><span class="ot">${{esc(t)}}</span></label>`;
        }}).join('');
        bodyHTML += `<div class="opts" role="group">${{optsHTML}}</div>`;
      }}
      const btnText = q.type === 'short' ? '查看参考答案' : '检查答案';
      bodyHTML += `<div class="check-row"><button type="button" class="btn sm check-btn" aria-controls="${{feedbackId}}">${{btnText}}</button></div><div id="${{feedbackId}}" class="answer" data-for="${{q.id}}" role="status" hidden>${{questionAnswerHTML(q)}}</div>`;
      art.innerHTML = bodyHTML;
      sec.appendChild(art);

      const ref = {{
        el: art, checkBtn: art.querySelector('.check-btn'), answerEl: art.querySelector('.answer'),
        addBtn: art.querySelector('.add-mistake'), removeBtn: art.querySelector('.remove-mistake'),
        masteryEl: art.querySelector('.mastery-text'), navTile: tile, checkedState: null, locked: false,
      }};
      cardRefs.set(q.id, ref);
      ref.checkBtn.addEventListener('click', () => checkQuestion(item));
      bindMistakeButtons(item, ref);
      art.querySelectorAll('input, textarea').forEach(inp => {{
        inp.addEventListener(inp.tagName === 'TEXTAREA' ? 'input' : 'change', () => {{
          if (ref.locked) return;
          clearSingleFeedback(item); syncSelectionVisuals(item); updateProgressLine();
        }});
      }});
      updateMistakeUI(item, false);

      const rArt = document.createElement('article');
      rArt.className = 'item'; rArt.dataset.id = q.id;
      const opts = (q.type === 'single' || q.type === 'multi') ? `<p class="opt-small">${{q.options.map((v, i) => 'ABCD'[i] + '. ' + esc(v)).join('　')}}</p>` : '';
      rArt.innerHTML = `${{makeCardHeader(item, false)}}<p class="stem"><span class="num">${{item.num}}.</span><span class="stem-text">${{esc(q.stem)}}</span></p>${{opts}}<div class="answer">${{questionAnswerHTML(q)}}</div>`;
      rSec.appendChild(rArt); reviewRefs.set(q.id, rArt);
    }}
  }}
  sectionsRoot.appendChild(sec);
  answerbook.appendChild(rSec);
  qnavMapEl.appendChild(navGroup);
}}

function bindMistakeButtons(item, ref) {{
  ref.addBtn.addEventListener('click', () => {{
    if (progress.mistakes[item.id]) return;
    progress.mistakes[item.id] = {{ lastWrong: '', correctRounds: 0, lastCorrectRound: null }};
    updateMistakeUI(item, false); saveProgress(); refreshMistakeCounters();
  }});
  ref.removeBtn.addEventListener('click', () => {{
    if (!progress.mistakes[item.id]) return;
    delete progress.mistakes[item.id];
    updateMistakeUI(item, false); saveProgress(); refreshMistakeCounters();
    if (progress.mode === 'mistakes') updateView();
  }});
}}

function choose(q) {{ return [...document.querySelectorAll(`input[name="ans-${{q.id}}"]:checked`)].map(x => x.value).sort().join(''); }}
function getTermInput(t) {{ return document.getElementById('term-' + t.id).value.trim(); }}
function isItemAnswered(item) {{
  if (item.kind === 'term') return getTermInput(item.data) !== '';
  if (item.kind === 'short') return document.getElementById('short-' + item.id).value.trim() !== '';
  return choose(item.data) !== '';
}}

function syncSelectionVisuals(item) {{
  if (item.kind !== 'question') return;
  cardRefs.get(item.id).el.querySelectorAll('.opt, .judge-opt').forEach(lbl => lbl.classList.toggle('is-selected', lbl.querySelector('input').checked));
}}

function updateNavTile(item) {{
  const ref = cardRefs.get(item.id);
  ref.navTile.classList.toggle('ok', ref.checkedState === 'ok');
  ref.navTile.classList.toggle('bad', ref.checkedState === 'bad');
  ref.navTile.classList.toggle('answered', ref.checkedState === null && isItemAnswered(item));
}}

function clearSingleFeedback(item) {{
  const ref = cardRefs.get(item.id);
  ref.checkedState = null; ref.answerEl.hidden = true;
  if (item.kind === 'question') ref.el.querySelectorAll('.opt, .judge-opt').forEach(o => o.classList.remove('right', 'wrong'));
  else if (item.kind === 'term') {{ ref.stateEl.textContent = ''; ref.stateEl.className = 'termstate'; delete ref.input.dataset.result; }}
  updateNavTile(item); gradedSnapshot = false;
}}

function lockCard(ref) {{
  ref.locked = true; ref.el.classList.add('is-locked');
  ref.el.querySelectorAll('input, textarea').forEach(inp => {{ inp.disabled = true; }});
  ref.checkBtn.disabled = true; ref.checkBtn.textContent = '已检查';
}}
function unlockCard(item, ref) {{
  ref.locked = false; ref.el.classList.remove('is-locked');
  ref.el.querySelectorAll('input, textarea').forEach(inp => {{ inp.disabled = false; }});
  ref.checkBtn.disabled = false; ref.checkBtn.textContent = item.kind === 'short' ? '查看参考答案' : '检查答案';
}}

function updateProgressLine() {{
  const total = visibleItems.length;
  const answered = visibleItems.filter(isItemAnswered).length;
  const pct = total ? Math.round((answered / total) * 100) : 0;
  document.getElementById('progress-fill').style.width = `${{pct}}%`;
  document.getElementById('qnav-stat').textContent = `${{answered}} / ${{total}}`;
  if (!gradedSnapshot) document.getElementById('score').textContent = total ? `已答 ${{answered}} / ${{total}}` : '当前范围 0 题';
}}

function checkQuestion(item) {{
  const q = item.data; const ref = cardRefs.get(item.id);
  if (ref.locked) {{ ref.answerEl.hidden = false; return ref.checkedState === 'ok'; }}
  if (item.kind === 'short') {{
    ref.answerEl.hidden = false;
    ref.answerEl.innerHTML = questionAnswerHTML(q);
    lockCard(ref); updateProgressLine();
    return false;
  }}
  const got = choose(q); const ok = got === q.answer;
  syncSelectionVisuals(item);
  if (q.type === 'judge') {{
    ref.el.querySelectorAll('.judge-opt').forEach(lbl => {{
      const v = lbl.dataset.val;
      lbl.classList.toggle('right', v === q.answer);
      lbl.classList.toggle('wrong', got === v && v !== q.answer);
    }});
  }} else {{
    ref.el.querySelectorAll('.opt').forEach(opt => {{
      const lt = opt.dataset.letter;
      opt.classList.toggle('right', q.answer.includes(lt));
      opt.classList.toggle('wrong', got.includes(lt) && !q.answer.includes(lt));
    }});
  }}
  const prevLastWrong = progress.mistakes[item.id]?.lastWrong || '';
  if (got) updateMistakes(item, got, ok);
  ref.checkedState = ok ? 'ok' : got ? 'bad' : null;
  updateNavTile(item);
  const result = ok ? '✓ 回答正确' : got ? '✗ 回答错误' : '— 未作答';
  const missed = [...q.answer].filter(l => !got.includes(l)).join(', ');
  const extra = [...got].filter(l => !q.answer.includes(l)).join(', ');
  const details = q.type === 'multi' && got ? [missed && '漏选 ' + missed, extra && '多选 ' + extra].filter(Boolean).join(' · ') : '';
  const prevNote = progress.mode === 'mistakes' && prevLastWrong && prevLastWrong !== got ? `<span class="prev-wrong">上次错答：${{esc(formatWrongAnswer(item, prevLastWrong))}}</span>` : '';
  ref.answerEl.hidden = false;
  ref.answerEl.innerHTML = `<div class="afb-row"><span class="afb ${{ok ? 'ok' : got ? 'bad' : ''}}">${{result}}${{details ? ' · ' + details : ''}}</span>${{prevNote}}</div>${{questionAnswerHTML(q)}}`;
  lockCard(ref); updateProgressLine();
  return ok;
}}

function checkTerm(item) {{
  const t = item.data; const ref = cardRefs.get(item.id);
  if (ref.locked) {{ ref.answerEl.hidden = false; return ref.checkedState === 'ok'; }}
  const s = getTermInput(t); const ok = termAccept(t, s);
  ref.stateEl.textContent = ok ? '✓' : s ? '✗' : '—';
  ref.stateEl.className = 'termstate ' + (ok ? 'okmark' : s ? 'nomark' : '');
  ref.input.dataset.result = ok ? 'correct' : s ? 'incorrect' : '';
  const prevLastWrong = progress.mistakes[item.id]?.lastWrong || '';
  if (s) updateMistakes(item, s, ok);
  ref.checkedState = ok ? 'ok' : s ? 'bad' : null;
  updateNavTile(item);
  const result = ok ? '✓ 回答正确' : s ? '✗ 回答错误' : '— 未作答';
  const prevNote = progress.mode === 'mistakes' && prevLastWrong && prevLastWrong !== s ? `<span class="prev-wrong">上次错答：${{esc(prevLastWrong)}}</span>` : '';
  ref.answerEl.hidden = false;
  ref.answerEl.innerHTML = `<div class="afb-row"><span class="afb ${{ok ? 'ok' : s ? 'bad' : ''}}">${{result}}</span>${{prevNote}}</div>${{termAnswerHTML(t)}}`;
  lockCard(ref); updateProgressLine();
  return ok;
}}

function maxGradablePoints() {{
  return allItems.filter(it => it.kind !== 'short').reduce((a, b) => a + b.pts, 0);
}}

function gradeVisible() {{
  let maxPts = 0, earnedPts = 0, correctCount = 0, gradableCount = 0, unanswered = 0;
  for (const item of visibleItems) {{
    if (item.kind === 'short') {{ checkQuestion(item); continue; }}
    gradableCount++; maxPts += item.pts;
    if (!isItemAnswered(item)) unanswered++;
    const ok = item.kind === 'question' ? checkQuestion(item) : checkTerm(item);
    if (ok) {{ correctCount++; earnedPts += item.pts; }}
  }}
  gradedSnapshot = true;
  const scoreEl = document.getElementById('score');
  if (!gradableCount) scoreEl.textContent = '已展开主观题参考答案';
  else if (progress.mode === 'mistakes') scoreEl.innerHTML = `本轮答对 <strong>${{correctCount}} / ${{gradableCount}}</strong> · 未作答 ${{unanswered}}`;
  else scoreEl.innerHTML = `得分 <strong>${{earnedPts}} / ${{maxPts}}</strong> · 答对 ${{correctCount}}/${{gradableCount}}`;
  return {{ total: earnedPts, max: maxPts, correct: correctCount }};
}}

function hideAllFeedback() {{ for (const item of allItems) cardRefs.get(item.id).answerEl.hidden = true; }}

function resetPractice() {{
  document.querySelectorAll('#practice input[type=radio], #practice input[type=checkbox]').forEach(x => {{ x.checked = false; x.disabled = false; }});
  document.querySelectorAll('#practice .term input, #practice textarea').forEach(x => {{ x.value = ''; x.disabled = false; delete x.dataset.result; }});
  for (const item of allItems) {{
    const ref = cardRefs.get(item.id);
    unlockCard(item, ref); syncSelectionVisuals(item); clearSingleFeedback(item);
    ref.answerEl.innerHTML = item.kind === 'term' ? '' : questionAnswerHTML(item.data);
    updateMistakeUI(item, false);
  }}
  updateProgressLine();
}}

function syncAnswerbookScope() {{
  const mistakesOnly = progress.mode === 'mistakes';
  const keyItems = allItems.filter(it =>
    (progress.part === 'all' || it.part === progress.part) &&
    (progress.chapter === 'all' || it.chapterKey === progress.chapter) &&
    (!mistakesOnly || Object.hasOwn(progress.mistakes, it.id))
  );
  const keyIds = new Set(keyItems.map(it => it.id));
  for (const [part, sec] of reviewSections) {{
    let cnt = 0;
    for (const item of allItems.filter(it => it.part === part)) {{
      const show = keyIds.has(item.id);
      reviewRefs.get(item.id).hidden = !show;
      if (show) cnt++;
    }}
    sec.hidden = cnt === 0;
  }}
  document.getElementById('answerbook-heading').textContent = mistakesOnly
    ? `错题解析本 · 共 ${{keyItems.length}} 题` : `参考答案与解析 · 共 ${{keyItems.length}} 题`;
}}

function updateView() {{
  const mistakesOnly = progress.mode === 'mistakes';
  document.querySelectorAll('.mode-btn[data-mode]').forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.mode === progress.mode)));
  partSelect.value = progress.part; chapSelect.value = progress.chapter;

  visibleItems = allItems.filter(it =>
    (progress.part === 'all' || it.part === progress.part) &&
    (progress.chapter === 'all' || it.chapterKey === progress.chapter) &&
    (!mistakesOnly || Object.hasOwn(progress.mistakes, it.id))
  );
  const visibleIds = new Set(visibleItems.map(it => it.id));
  refreshMistakeCounters();

  document.getElementById('grade').disabled = !visibleItems.length;
  document.getElementById('grade').textContent = mistakesOnly ? '批改本轮错题' : '批改当前范围';
  document.getElementById('action-bar').hidden = !visibleItems.length;
  document.getElementById('round-help').hidden = !mistakesOnly;
  document.getElementById('round-status').textContent = `正在进行第 ${{progress.round}} 轮错题复习`;
  document.getElementById('next-round').disabled = !visibleItems.length;

  const emptyEl = document.getElementById('empty-state');
  const totalMistakes = Object.keys(progress.mistakes).length;
  if (!visibleItems.length) {{
    emptyEl.hidden = false;
    const title = document.getElementById('empty-title');
    const desc = document.getElementById('empty-desc');
    const act = document.getElementById('empty-action');
    if (mistakesOnly && totalMistakes === 0) {{
      title.textContent = hadMistakesThisSession ? '本轮错题已全部清零' : '错题本还是空的';
      desc.textContent = hadMistakesThisSession ? '这套卷子的错题都已通过两轮检验。' : '答错的题目会自动收录到这里，也可以点击右上角「+ 错题」手动加入。';
      act.textContent = '返回全部题目'; act.dataset.action = 'to-all';
    }} else {{
      title.textContent = mistakesOnly ? '当前筛选下没有待复习错题' : '当前筛选没有匹配题目';
      desc.textContent = mistakesOnly ? `其他筛选范围中共有 ${{totalMistakes}} 道错题待复习。` : '请重置题型或章节筛选。';
      act.textContent = mistakesOnly ? '查看全部错题' : '重置筛选'; act.dataset.action = 'clear-filters';
    }}
  }} else emptyEl.hidden = true;

  for (const item of allItems) cardRefs.get(item.id).el.hidden = !visibleIds.has(item.id);

  const jumpNav = document.getElementById('practice-jump');
  jumpNav.replaceChildren();
  for (const part of activeParts) {{
    const cnt = visibleItems.filter(it => it.part === part).length;
    const sec = practiceSections.get(part);
    sec.hidden = cnt === 0;
    if (cnt && progress.part === 'all') {{
      const a = document.createElement('a'); a.href = '#' + sec.id;
      a.textContent = `${{PART_DEFAULTS[part][1]}} (${{cnt}})`;
      jumpNav.append(a);
    }}
  }}
  jumpNav.hidden = jumpNav.childElementCount <= 1;

  qnavMapEl.querySelectorAll('.qnav-group').forEach(g => {{
    let cnt = 0;
    g.querySelectorAll('.qnav-tile').forEach(tile => {{
      const show = visibleIds.has(tile.dataset.id); tile.hidden = !show; if (show) cnt++;
    }});
    g.hidden = cnt === 0; g.querySelector('.qnav-cnt').textContent = String(cnt);
  }});
  document.getElementById('qnav-grade').disabled = !visibleItems.length;

  syncAnswerbookScope(); gradedSnapshot = false; updateProgressLine();
}}

function selectTab(which) {{
  if (which === 'review') syncAnswerbookScope();
  for (const id of ['practice', 'review']) {{
    const t = document.getElementById('tab-' + id); const p = document.getElementById(id);
    const on = id === which;
    t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; p.hidden = !on;
  }}
  window.scrollTo({{ top: 0, behavior: 'instant' }});
}}

document.getElementById('tab-practice').addEventListener('click', () => selectTab('practice'));
document.getElementById('tab-review').addEventListener('click', () => selectTab('review'));
document.getElementById('to-practice').addEventListener('click', () => selectTab('practice'));
function setMode(newMode) {{ if (progress.mode === newMode) return; progress.mode = newMode; saveProgress(); resetPractice(); updateView(); }}
document.querySelectorAll('.mode-btn[data-mode]').forEach(btn => btn.addEventListener('click', () => setMode(btn.dataset.mode)));
partSelect.addEventListener('change', e => {{ progress.part = e.target.value; saveProgress(); updateView(); }});
chapSelect.addEventListener('change', e => {{ progress.chapter = e.target.value; saveProgress(); updateView(); }});
document.getElementById('next-round').addEventListener('click', () => {{ progress.round++; saveProgress(); resetPractice(); updateView(); }});
document.getElementById('grade').addEventListener('click', gradeVisible);
document.getElementById('qnav-grade').addEventListener('click', () => {{ if (!document.getElementById('review').hidden) selectTab('practice'); gradeVisible(); document.getElementById('action-bar').scrollIntoView({{ behavior: 'smooth', block: 'center' }}); }});
document.getElementById('qnav-top').addEventListener('click', () => window.scrollTo({{ top: 0, behavior: 'smooth' }}));
document.getElementById('clear-feedback').addEventListener('click', hideAllFeedback);
document.getElementById('reset').addEventListener('click', resetPractice);
document.getElementById('print-btn').addEventListener('click', () => window.print());
document.getElementById('empty-action').addEventListener('click', e => {{
  if (e.currentTarget.dataset.action === 'to-all') {{ progress.mode = 'all'; progress.part = 'all'; progress.chapter = 'all'; saveProgress(); resetPractice(); }}
  else {{ progress.part = 'all'; progress.chapter = 'all'; saveProgress(); }}
  updateView();
}});

const themeLabel = document.getElementById('theme-label');
const syncTheme = () => {{ themeLabel.textContent = document.documentElement.dataset.theme === 'dark' ? 'Dark' : 'Light'; }};
syncTheme();
document.getElementById('theme-toggle').addEventListener('click', () => {{
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  if (next === 'dark') document.documentElement.dataset.theme = 'dark'; else delete document.documentElement.dataset.theme;
  try {{ localStorage.setItem(THEME_KEY, next); }} catch {{}}
  syncTheme();
}});

updateView();
refreshSuiteDots();

window.__examPrepSuite = {{ grade: gradeVisible, maxPoints: maxGradablePoints, data: DATA, tab: selectTab, reset: resetPractice, setMode, getProgress: () => progress }};
</script>
</body>
</html>
"""


def build_terms_html(suite: dict, mod: dict, terms_list: list) -> str:
    theme_key = suite.get("theme_key", "exam-prep-theme-v1")
    nav_html = render_suite_nav(suite["modules"], mod["key"])
    chapters_json = json.dumps(suite.get("chapters", []), ensure_ascii=False)
    terms_json = json.dumps(terms_list, ensure_ascii=False)
    storage_key_json = json.dumps(mod["storage_key"], ensure_ascii=False)

    return rf"""<!doctype html>
<html lang="zh-CN" data-page-kind="terms">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{html_lib.escape(suite["course_title"])} · {html_lib.escape(mod["title"])}</title>
<script>{theme_boot_js(theme_key)}</script>
<style>{SHARED_CSS}</style>
</head>
<body>
<div class="progress-track" aria-hidden="true"><div class="progress-fill" id="progress-fill"></div></div>
<div class="topbar-wrap">
  <nav class="topbar" aria-label="复习导航">
    <div class="topbar-inner">
      <span class="brand">{html_lib.escape(suite["course_title"])}</span>
      <div class="suite-nav">
        {nav_html}
      </div>
      <div class="topbar-right">
        <div class="tabs" role="tablist" aria-label="视图模式">
          <button type="button" role="tab" id="tab-practice" aria-controls="practice" aria-selected="true">练习</button>
          <button type="button" role="tab" id="tab-review" aria-controls="review" aria-selected="false" tabindex="-1">答案</button>
        </div>
        <button type="button" class="theme-switch" id="theme-toggle" aria-label="切换明暗主题">
          <span id="theme-label">Light</span>
          <span class="switch-track" aria-hidden="true"><span class="switch-thumb"></span></span>
        </button>
      </div>
    </div>
  </nav>
</div>

<div id="shell">
  <div class="page-grid">
    <div class="page-main">
      <header class="hero">
        <p class="eyebrow" lang="en">{html_lib.escape(mod.get("eyebrow", "TERMINOLOGY"))}</p>
        <h1>{html_lib.escape(mod["title"])}</h1>
        <p class="sub">{html_lib.escape(mod.get("subtitle", ""))}</p>
      </header>

      <div class="control-bar" aria-label="筛选与范围">
        <div class="mode-tabs" role="group" aria-label="练习范围">
          <button type="button" class="mode-btn" data-mode="all" aria-pressed="true">
            全部题目 <span class="mode-count" id="badge-all">{len(terms_list)}</span>
          </button>
          <button type="button" class="mode-btn" data-mode="mistakes" aria-pressed="false">
            <span class="mistake-dot" id="mistake-dot" hidden></span>
            错题复习 <span class="mode-count" id="badge-mistakes">0</span>
          </button>
        </div>
        <div class="filter-group">
          <select class="clean-select" id="chapter" aria-label="按章节筛选">
            <option value="0">全部章节</option>
          </select>
          <button type="button" class="quiet-toggle" id="exam-only-toggle" aria-pressed="false" hidden>仅套卷原题</button>
        </div>
      </div>

      <p class="storage-status" id="storage-status" role="status" hidden></p>

      <main id="main">
        <section id="practice" class="panel active" role="tabpanel" aria-labelledby="tab-practice">
          <div class="round-banner" id="round-help" hidden>
            <div>
              <p class="round-title"><span class="mistake-dot" aria-hidden="true"></span><span id="round-status" role="status">正在进行第 1 轮错题复习</span></p>
              <p class="round-rule">每轮每题最多记对一次 · 分两轮答对自动移出 · 答错重新累计</p>
            </div>
            <button type="button" class="btn primary" id="next-round">开始下一轮 →</button>
          </div>
          <nav class="quickjump" aria-label="跳转到章节"></nav>
          <div class="empty-state" id="empty-state" hidden>
            <h3 id="empty-title">错题本还是空的</h3>
            <p id="empty-desc">答错的术语会自动收录到这里，也可以点击右上角「+ 错题」手动加入。</p>
            <button type="button" class="btn primary" id="empty-action">返回全部题目</button>
          </div>
          <div class="question-list"></div>
          <div class="action-bar" id="action-bar">
            <div class="action-bar-btns">
              <button type="button" class="btn primary" id="grade">批改当前题目</button>
              <button type="button" class="btn" id="clear-feedback">收起反馈</button>
              <button type="button" class="btn ghost" id="reset">清空重做</button>
            </div>
            <span class="score" id="score" role="status" aria-live="polite">已填 0 / {len(terms_list)}</span>
          </div>
        </section>

        <section id="review" class="panel" role="tabpanel" aria-labelledby="tab-review" hidden>
          <p class="answerbook-note" id="answerbook-heading">参考答案</p>
          <nav class="quickjump" aria-label="跳转到答案章节"></nav>
          <div class="question-list"></div>
          <div style="margin-top: 24px;"><button class="btn" id="to-practice" type="button">← 返回练习</button></div>
        </section>
      </main>

      <footer class="foot">
        <span>{html_lib.escape(suite["course_title"])} · {len(terms_list)} Terms</span>
        <button type="button" class="text-action" id="print-btn">打印 / 存为 PDF</button>
      </footer>
    </div>

    <aside class="qnav" aria-label="术语导航">
      <div class="qnav-head">
        <span class="qnav-title">题目导航</span>
        <span class="qnav-stat" id="qnav-stat">0 / {len(terms_list)}</span>
      </div>
      <div class="qnav-scroll" id="qnav-map"></div>
      <div class="qnav-foot">
        <button type="button" class="text-action" id="qnav-grade">批改全部</button>
        <button type="button" class="text-action" id="qnav-top">回到顶部 ↑</button>
      </div>
    </aside>
  </div>
</div>

<script>
'use strict';
const terms = {terms_json};
const chapters = {chapters_json};
const storageKey = {storage_key_json};
const THEME_KEY = {json.dumps(theme_key)};

const esc = value => String(value || '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
const normalize = value => String(value || '').normalize('NFKC').toLowerCase().replace(/[\p{{P}}\s]/gu, '');
{SHARED_EXPLAIN_JS}

const chapter = document.getElementById('chapter');
const score = document.getElementById('score');
const practice = document.getElementById('practice');
const review = document.getElementById('review');
const panels = [practice, review];
const tabs = panels.map(p => document.getElementById('tab-' + p.id));
const cards = new Map();
const reviewCards = new Map();
const qnavMapEl = document.getElementById('qnav-map');
const storageStatus = document.getElementById('storage-status');

const chapterTitle = n => chapters[n - 1] ? `第 ${{n}} 章 · ${{chapters[n - 1]}}` : `第 ${{n}} 章`;
function storageUnavailable() {{ storageStatus.hidden = false; storageStatus.textContent = '浏览器无法访问本地存储。当前错题进度可能在刷新后丢失。'; }}
function loadProgress() {{
  try {{
    const s = JSON.parse(localStorage.getItem(storageKey));
    if (s && Number.isSafeInteger(s.round) && s.round > 0 && s.mistakes && typeof s.mistakes === 'object' && !Array.isArray(s.mistakes)) return s;
  }} catch {{ storageUnavailable(); }}
  return {{ round: 1, mode: 'all', chapter: '0', mistakes: {{}} }};
}}

const progress = loadProgress();
let hadMistakesThisSession = Object.keys(progress.mistakes).length > 0;
let examOnly = false, gradedSnapshot = false, visibleTerms = terms;
if (terms.some(t => (t.sets || []).length > 0)) document.getElementById('exam-only-toggle').hidden = false;

function saveProgress() {{ try {{ localStorage.setItem(storageKey, JSON.stringify(progress)); storageStatus.hidden = true; }} catch {{ storageUnavailable(); }} refreshSuiteDots(); }}
function refreshSuiteDots() {{
  document.querySelectorAll('.suite-link[data-storage-key]').forEach(link => {{
    const dot = link.querySelector('.suite-dot');
    const key = link.dataset.storageKey;
    try {{
      let count = 0;
      if (key === storageKey) count = Object.keys(progress.mistakes).length;
      else {{ const raw = localStorage.getItem(key); const p = raw ? JSON.parse(raw) : null; if (p && p.mistakes) count = Object.keys(p.mistakes).length; }}
      dot.hidden = count === 0; dot.textContent = String(count);
    }} catch {{ dot.hidden = true; }}
  }});
}}
function refreshMistakeCounters() {{
  const total = Object.keys(progress.mistakes).length;
  if (total > 0) hadMistakesThisSession = true;
  document.getElementById('badge-mistakes').textContent = String(total);
  document.getElementById('mistake-dot').hidden = total === 0;
}}
function updateMistakeCard(term, graduatedNow = false) {{
  const card = cards.get(term.id); const m = progress.mistakes[term.prompt]; const inM = Boolean(m);
  card.navTile.classList.toggle('mistake', inM);
  card.add.hidden = inM; card.add.disabled = inM; card.remove.hidden = !inM;
  if (graduatedNow) {{ card.mastery.className = 'mastery-text graduated'; card.mastery.textContent = '已分两轮答对，移出错题'; }}
  else if (inM) {{ card.mastery.className = 'mastery-text'; card.mastery.textContent = `错题 ${{m.correctRounds}}/2`; }}
  else {{ card.mastery.className = 'mastery-text'; card.mastery.textContent = ''; }}
}}
function updateMistakes(term, value, correct) {{
  const key = term.prompt; const m = progress.mistakes[key];
  if (!correct) {{ progress.mistakes[key] = {{ lastWrong: value, correctRounds: 0, lastCorrectRound: null }}; updateMistakeCard(term, false); saveProgress(); refreshMistakeCounters(); return; }}
  if (progress.mode === 'mistakes' && m && m.lastCorrectRound !== progress.round) {{
    if (m.correctRounds === 1) {{ delete progress.mistakes[key]; updateMistakeCard(term, true); saveProgress(); refreshMistakeCounters(); return; }}
    m.correctRounds = 1; m.lastCorrectRound = progress.round; updateMistakeCard(term, false); saveProgress(); refreshMistakeCounters();
  }}
}}
function answerDetails(term) {{
  const variants = (term.variants && term.variants.length) ? `<div class="acn">可接受译法：${{esc(term.variants.join('、'))}}</div>` : '';
  const note = term.note ? (term.note.includes('；') ? `<div class="explain-lead">易混提醒：</div>${{formatExplainHTML(term.note)}}` : `<div class="acn">易混提醒：${{esc(term.note)}}</div>`) : '';
  const sets = (term.sets && term.sets.length) ? ` · 第 ${{term.sets.join('、')}} 套` : '';
  return `<div class="akey">${{esc(term.answer)}}</div>${{variants}}${{note}}${{term.source ? `<span class="asrc">课件来源 · ${{esc(term.source + sets)}}</span>` : ''}}`;
}}
function updateNavTile(term) {{
  const card = cards.get(term.id);
  card.navTile.classList.toggle('ok', card.checkedState === 'ok');
  card.navTile.classList.toggle('bad', card.checkedState === 'bad');
  card.navTile.classList.toggle('answered', card.checkedState === null && card.input.value.trim() !== '');
}}
function updateProgressLine() {{
  const total = visibleTerms.length;
  const answered = visibleTerms.filter(t => cards.get(t.id).input.value.trim() !== '').length;
  document.getElementById('progress-fill').style.width = `${{total ? Math.round((answered / total) * 100) : 0}}%`;
  document.getElementById('qnav-stat').textContent = `${{answered}} / ${{total}}`;
  if (!gradedSnapshot) score.textContent = total ? `已填 ${{answered}} / ${{total}}` : '当前范围 0 题';
}}
function lockTermCard(card) {{ card.locked = true; card.el.classList.add('is-locked'); card.input.disabled = true; card.checkBtn.disabled = true; card.checkBtn.textContent = '已检查'; }}
function unlockTermCard(card) {{ card.locked = false; card.el.classList.remove('is-locked'); card.input.disabled = false; card.checkBtn.disabled = false; card.checkBtn.textContent = '检查答案'; }}
function checkTerm(term) {{
  const card = cards.get(term.id);
  if (card.locked) {{ card.feedback.hidden = false; return card.checkedState === 'ok'; }}
  const raw = card.input.value.trim(); const val = normalize(raw);
  const ok = val !== '' && [term.answer, ...(term.variants || [])].some(a => normalize(a) === val);
  card.input.dataset.result = ok ? 'correct' : val ? 'incorrect' : '';
  card.state.textContent = ok ? '✓' : val ? '✗' : '—';
  card.state.className = 'termstate ' + (ok ? 'okmark' : val ? 'nomark' : '');
  const prev = progress.mistakes[term.prompt]?.lastWrong || '';
  if (val) updateMistakes(term, raw, ok);
  card.checkedState = ok ? 'ok' : val ? 'bad' : null;
  updateNavTile(term);
  const resText = ok ? '✓ 回答正确' : val ? '✗ 回答错误' : '— 未作答';
  const prevNote = progress.mode === 'mistakes' && prev && prev !== raw ? `<span class="prev-wrong">上次错答：${{esc(prev)}}</span>` : '';
  card.feedback.innerHTML = `<div class="afb-row"><span class="afb ${{ok ? 'ok' : val ? 'bad' : ''}}">${{resText}}</span>${{prevNote}}</div>${{answerDetails(term)}}`;
  card.feedback.hidden = false;
  lockTermCard(card); updateProgressLine();
  return ok;
}}
function hideFeedback(card, term) {{
  card.checkedState = null; card.feedback.hidden = true; card.feedback.textContent = '';
  card.state.textContent = ''; card.state.className = 'termstate'; delete card.input.dataset.result;
  if (term) updateNavTile(term); gradedSnapshot = false;
}}
function jumpToTerm(id) {{
  const inReview = !review.hidden;
  const target = inReview ? reviewCards.get(id) : cards.get(id)?.el;
  if (target && !target.hidden) {{
    target.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
    if (!inReview && !cards.get(id).locked) cards.get(id).input.focus({{ preventScroll: true }});
  }}
}}

const chapterNums = [...new Set(terms.map(t => t.chapter))].sort((a, b) => a - b);
chapterNums.forEach(num => {{
  const group = terms.filter(t => t.chapter === num);
  chapter.add(new Option(chapterTitle(num), String(num)));
  const navGroup = document.createElement('div');
  navGroup.className = 'qnav-group'; navGroup.dataset.chapter = String(num);
  navGroup.innerHTML = `<div class="qnav-label"><span>${{esc(chapterTitle(num))}}</span><span class="qnav-cnt"></span></div><div class="qnav-grid dense"></div>`;
  const navGrid = navGroup.querySelector('.qnav-grid');

  for (const panel of panels) {{
    const sec = document.createElement('section');
    sec.className = 'section'; sec.id = `${{panel.id}}-ch-${{num}}`; sec.dataset.chapter = String(num);
    sec.innerHTML = `<div class="section-head"><h2>${{esc(chapterTitle(num))}}</h2><p class="note">${{group.length}} 题</p></div>`;
    for (const term of group) {{
      const art = document.createElement('article');
      art.className = 'term'; art.dataset.term = String(term.id);
      const rightHTML = panel === practice ? `<span class="mastery-text" role="status"></span><button type="button" class="text-action add-mistake">+ 错题</button><button type="button" class="text-action remove-mistake" hidden>移出</button>` : '';
      const meta = `<div class="card-meta"><div class="card-meta-left"><span class="card-num">${{String(term.id).padStart(3, '0')}}</span><span>${{esc(term.source || '')}}</span></div><div class="card-meta-right">${{rightHTML}}</div></div>`;
      if (panel === review) {{
        art.innerHTML = `${{meta}}<div class="row"><p class="tq"><span class="num">${{term.id}}.</span>${{esc(term.prompt)}}</p></div><div class="terma-key">${{answerDetails(term)}}</div>`;
        reviewCards.set(term.id, art);
      }} else {{
        art.innerHTML = `${{meta}}<div class="row"><label class="tq" for="term-${{term.id}}"><span class="num">${{term.id}}.</span><span>${{esc(term.prompt)}}</span></label><div class="term-input-wrap"><input id="term-${{term.id}}" type="text" placeholder="输入译名，按 Enter 检查" autocomplete="off" spellcheck="false"><span class="termstate" aria-hidden="true"></span></div><span class="print-line" aria-hidden="true"></span></div><div class="check-row"><button type="button" class="btn sm check-btn">检查答案</button></div><div class="terma" role="status" hidden></div>`;
        const tile = document.createElement('button');
        tile.type = 'button'; tile.className = 'qnav-tile'; tile.textContent = String(term.id); tile.dataset.term = String(term.id);
        tile.addEventListener('click', () => jumpToTerm(term.id));
        navGrid.appendChild(tile);
        const card = {{ el: art, checkBtn: art.querySelector('.check-btn'), input: art.querySelector('input'), feedback: art.querySelector('.terma'), state: art.querySelector('.termstate'), add: art.querySelector('.add-mistake'), remove: art.querySelector('.remove-mistake'), mastery: art.querySelector('.mastery-text'), navTile: tile, checkedState: null, locked: false }};
        cards.set(term.id, card); updateMistakeCard(term, false);
        card.add.addEventListener('click', () => {{ if (progress.mistakes[term.prompt]) return; progress.mistakes[term.prompt] = {{ lastWrong: '', correctRounds: 0, lastCorrectRound: null }}; updateMistakeCard(term, false); saveProgress(); refreshMistakeCounters(); }});
        card.remove.addEventListener('click', () => {{ if (!progress.mistakes[term.prompt]) return; delete progress.mistakes[term.prompt]; updateMistakeCard(term, false); saveProgress(); refreshMistakeCounters(); if (progress.mode === 'mistakes') updateChapter(); }});
        card.checkBtn.addEventListener('click', () => checkTerm(term));
        card.input.addEventListener('keydown', e => {{ if (e.key === 'Enter' && !e.isComposing && e.keyCode !== 229) {{ e.preventDefault(); if (!card.locked) checkTerm(term); }} }});
        card.input.addEventListener('input', () => {{ if (card.locked) return; hideFeedback(card, term); updateProgressLine(); }});
      }}
      sec.appendChild(art);
    }}
    panel.querySelector('.question-list').appendChild(sec);
  }}
  qnavMapEl.appendChild(navGroup);
}});

function syncReviewTerms() {{
  const sel = Number(chapter.value); const mOnly = progress.mode === 'mistakes';
  const rev = terms.filter(t => (!sel || t.chapter === sel) && (!examOnly || (t.sets || []).length > 0) && (!mOnly || Object.hasOwn(progress.mistakes, t.prompt)));
  const ids = new Set(rev.map(t => t.id));
  review.querySelectorAll('[data-chapter]').forEach(sec => {{
    let c = 0; sec.querySelectorAll('[data-term]').forEach(a => {{ const s = ids.has(Number(a.dataset.term)); a.hidden = !s; if (s) c++; }});
    sec.hidden = c === 0; sec.querySelector('.note').textContent = `${{c}} 题`;
  }});
  document.getElementById('answerbook-heading').textContent = mOnly ? `错题术语答案 · 共 ${{rev.length}} 词` : `参考答案 · 共 ${{rev.length}} 词`;
}}

function updateChapter() {{
  const sel = Number(chapter.value); const mOnly = progress.mode === 'mistakes';
  document.querySelectorAll('.mode-btn[data-mode]').forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.mode === progress.mode)));
  visibleTerms = terms.filter(t => (!sel || t.chapter === sel) && (!examOnly || (t.sets || []).length > 0) && (!mOnly || Object.hasOwn(progress.mistakes, t.prompt)));
  const ids = new Set(visibleTerms.map(t => t.id));
  refreshMistakeCounters();
  document.getElementById('grade').disabled = !visibleTerms.length;
  document.getElementById('action-bar').hidden = !visibleTerms.length;
  document.getElementById('next-round').disabled = !visibleTerms.length;
  document.getElementById('round-help').hidden = !mOnly;
  document.getElementById('round-status').textContent = `正在进行第 ${{progress.round}} 轮错题复习`;
  document.getElementById('empty-state').hidden = visibleTerms.length > 0;
  practice.querySelectorAll('[data-chapter]').forEach(sec => {{
    let c = 0; sec.querySelectorAll('[data-term]').forEach(a => {{ const s = ids.has(Number(a.dataset.term)); a.hidden = !s; if (s) c++; }});
    sec.hidden = c === 0; sec.querySelector('.note').textContent = `${{c}} 题`;
  }});
  qnavMapEl.querySelectorAll('.qnav-group').forEach(g => {{
    let c = 0; g.querySelectorAll('.qnav-tile').forEach(t => {{ const s = ids.has(Number(t.dataset.term)); t.hidden = !s; if (s) c++; }});
    g.hidden = c === 0; g.querySelector('.qnav-cnt').textContent = String(c);
  }});
  syncReviewTerms(); gradedSnapshot = false; updateProgressLine();
}}

function clearPractice() {{
  for (const t of terms) {{ const c = cards.get(t.id); unlockTermCard(c); c.input.value = ''; hideFeedback(c, t); updateMistakeCard(t, false); }}
  updateProgressLine();
}}
function selectTab(idx) {{
  if (idx === 1) syncReviewTerms();
  tabs.forEach((tab, i) => {{ const on = i === idx; tab.setAttribute('aria-selected', String(on)); tab.tabIndex = on ? 0 : -1; panels[i].hidden = !on; }});
  window.scrollTo({{ top: 0, behavior: 'instant' }});
}}
tabs.forEach((t, i) => t.addEventListener('click', () => selectTab(i)));
document.getElementById('to-practice').addEventListener('click', () => selectTab(0));
document.querySelectorAll('.mode-btn[data-mode]').forEach(b => b.addEventListener('click', () => {{ if (progress.mode === b.dataset.mode) return; progress.mode = b.dataset.mode; saveProgress(); clearPractice(); updateChapter(); }}));
chapter.addEventListener('change', () => {{ progress.chapter = chapter.value; saveProgress(); updateChapter(); }});
const exBtn = document.getElementById('exam-only-toggle');
exBtn.addEventListener('click', () => {{ examOnly = !examOnly; exBtn.setAttribute('aria-pressed', String(examOnly)); updateChapter(); }});
document.getElementById('next-round').addEventListener('click', () => {{ progress.round++; saveProgress(); clearPractice(); updateChapter(); }});
document.getElementById('grade').addEventListener('click', () => {{
  const ok = visibleTerms.map(checkTerm).filter(Boolean).length;
  const un = visibleTerms.filter(t => !normalize(cards.get(t.id).input.value)).length;
  gradedSnapshot = true; score.innerHTML = `得分 <strong>${{ok}} / ${{visibleTerms.length}}</strong> · 未作答 ${{un}}`;
}});
document.getElementById('qnav-grade').addEventListener('click', () => {{ if (!review.hidden) selectTab(0); document.getElementById('grade').click(); document.getElementById('action-bar').scrollIntoView({{ behavior: 'smooth', block: 'center' }}); }});
document.getElementById('qnav-top').addEventListener('click', () => window.scrollTo({{ top: 0, behavior: 'smooth' }}));
document.getElementById('clear-feedback').addEventListener('click', () => terms.forEach(t => {{ cards.get(t.id).feedback.hidden = true; }}));
document.getElementById('reset').addEventListener('click', clearPractice);
document.getElementById('print-btn').addEventListener('click', () => window.print());
document.getElementById('empty-action').addEventListener('click', () => {{ progress.mode = 'all'; progress.chapter = '0'; chapter.value = '0'; examOnly = false; exBtn.setAttribute('aria-pressed', 'false'); saveProgress(); clearPractice(); updateChapter(); }});

const themeLabel = document.getElementById('theme-label');
const syncTheme = () => {{ themeLabel.textContent = document.documentElement.dataset.theme === 'dark' ? 'Dark' : 'Light'; }};
syncTheme();
document.getElementById('theme-toggle').addEventListener('click', () => {{
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  if (next === 'dark') document.documentElement.dataset.theme = 'dark'; else delete document.documentElement.dataset.theme;
  try {{ localStorage.setItem(THEME_KEY, next); }} catch {{}}
  syncTheme();
}});

if (/^\d+$/.test(progress.chapter)) chapter.value = progress.chapter;
updateChapter();
refreshSuiteDots();
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Build offline HTML study suite from suite.json.")
    ap.add_argument("suite_json", type=Path, help="Path to suite.json")
    ap.add_argument("--out", type=Path, required=True, help="Output directory for generated HTML files")
    args = ap.parse_args()

    suite_path = args.suite_json.resolve()
    base_dir = suite_path.parent
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    suite = json.loads(suite_path.read_text(encoding="utf-8"))
    for mod in suite["modules"]:
        data_path = base_dir / mod["data_file"]
        data = json.loads(data_path.read_text(encoding="utf-8"))
        kind = mod["kind"]
        if kind == "knowledge":
            html_out = build_knowledge_html(suite, mod, data)
        elif kind == "quiz":
            html_out = build_quiz_html(suite, mod, data)
        elif kind == "terms":
            html_out = build_terms_html(suite, mod, data)
        else:
            raise ValueError(f"Unsupported module kind: {kind}")

        dst = out_dir / mod["file"]
        dst.write_text(html_out, encoding="utf-8")
        print(f"Built ({kind}) {dst.name} ({len(html_out):,} bytes)")


if __name__ == "__main__":
    main()
