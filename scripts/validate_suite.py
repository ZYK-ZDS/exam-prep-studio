#!/usr/bin/env python3
"""
Pre-build quality validator for an Exam Prep Studio suite.json and its data JSONs.

Enforces hard quality redlines before HTML generation:
  - Schema & unique IDs across knowledge units and quiz sets
  - Zero meta-references to PPT / slides / handouts / course materials in
    question stems, options, explanations, or self-check prompts
  - Option count, letter validity, multi-select sorting, T/F judge format
  - No lazy options ("All of the above", "以上都对", etc.)
  - Single-choice answer distribution balance & no 3+ consecutive identical answers
  - Language hygiene (no stray CJK / full-width punctuation in en / en-zh stems & options)
  - Optional cross-check of cited page numbers against extracted/manifest.json
  - Optional cross-check of quiz unit_id references against knowledge_units.json

Zero external dependencies (Python 3 stdlib only).

Usage:
  python3 scripts/validate_suite.py <path/to/suite.json> [--extracted <dir>]
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

LETTERS = "ABCDEFGH"
VALID_KINDS = {"knowledge", "quiz"}
VALID_LANGS = {"zh", "en-zh", "en"}
VALID_PRIORITIES = {"must", "key", "freq", "info"}
VALID_QTYPES = {"single", "multi", "judge", "short"}

META_REF_RE = re.compile(
    r"(根据|按照|依据|在).{0,6}(ppt|课件|讲义|原始资料|资料|幻灯片)"
    r"|(ppt|课件|讲义|原始资料|幻灯片)\s*(中|里|提到|指出|所述)"
    r"|\b(according\s+to|in|from|as\s+(?:mentioned|stated|shown|discussed)\s+in)"
    r"\s+(?:the\s+)?(?:(?:lecture|course|class|source)\s+)?"
    r"(?:ppt|slides?|handouts?|notes?|materials?|courseware)\b"
    r"|\bthe\s+courseware\b",
    re.I,
)

LAZY_OPT_RE = re.compile(
    r"^(?:all\s+of\s+the\s+above|none\s+of\s+the\s+above|"
    r"both\s+[a-d]\s+and\s+[a-d]|"
    r"以上(都|均|全)(对|错|正确|不正确|是|不是|选项均正确|选项均不正确)|"
    r"全(都)?(对|错|选))$",
    re.I,
)

CJK_OR_FULLWIDTH_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff01-\uff5e]")


def _norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip()).lower()


def _check_source_pages(source: str, chapter_no: int | None, ch_max_pages: dict[int, int]) -> str | None:
    if not ch_max_pages or not source:
        return None
    target_ch = chapter_no
    m_ch = re.search(r"(?:第\s*0*(\d+)\s*章|chapter\s*0*(\d+)|ch\s*0*(\d+))", source, re.I)
    if m_ch:
        target_ch = int(next(g for g in m_ch.groups() if g is not None))
    if not target_ch or target_ch not in ch_max_pages:
        return None
    max_p = ch_max_pages[target_ch]
    cited = []
    for m in re.finditer(r"(?:第\s*(\d+)(?:\s*[–\-~—]\s*(\d+))?\s*页|(?:p\.?|page|slide)\s*(\d+)(?:\s*[–\-~—]\s*(\d+))?)", source, re.I):
        for g in m.groups():
            if g is not None:
                cited.append(int(g))
    bad = [p for p in cited if p > max_p or p < 1]
    if bad:
        return f"cited page(s) {bad} out of range for chapter {target_ch} (max {max_p})"
    return None


def validate_suite(suite_path: Path, extracted_dir: Path | None = None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    suite_path = suite_path.resolve()
    base_dir = suite_path.parent
    suite = json.loads(suite_path.read_text(encoding="utf-8"))

    if not suite.get("course_title"):
        errors.append("suite.json: missing 'course_title'")
    lang = suite.get("lang", "en-zh")
    if lang not in VALID_LANGS:
        errors.append(f"suite.json: invalid lang '{lang}' (expected one of {sorted(VALID_LANGS)})")

    modules = suite.get("modules")
    if not isinstance(modules, list) or not modules:
        errors.append("suite.json: 'modules' must be a non-empty list")
        return errors, warnings

    ch_max_pages: dict[int, int] = {}
    if extracted_dir:
        manifest_file = extracted_dir / "manifest.json"
        if manifest_file.exists():
            manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
            for f in manifest.get("files", []):
                ch = f.get("detected_chapter")
                pc = f.get("page_count")
                if isinstance(ch, int) and isinstance(pc, int):
                    ch_max_pages[ch] = max(ch_max_pages.get(ch, 0), pc)

    seen_keys, seen_files, seen_storage = set(), set(), set()
    known_unit_ids: set[str] = set()
    loaded_modules: list[tuple[dict, dict]] = []

    for m in modules:
        k, f, kind = m.get("key"), m.get("file"), m.get("kind")
        if not k or k in seen_keys:
            errors.append(f"suite.json: missing or duplicate module key '{k}'")
        seen_keys.add(k)
        if not f or f in seen_files:
            errors.append(f"suite.json: missing or duplicate module file '{f}'")
        seen_files.add(f)
        if kind not in VALID_KINDS:
            errors.append(f"suite.json: unsupported module kind '{kind}' for '{k}'")
            continue
        if kind == "quiz":
            sk = m.get("storage_key")
            if not sk or sk in seen_storage:
                errors.append(f"suite.json: quiz '{k}' missing or duplicate 'storage_key'")
            seen_storage.add(sk)
        data_file = m.get("data_file")
        if not data_file or not (base_dir / data_file).exists():
            errors.append(f"suite.json: missing data_file '{data_file}' for module '{k}'")
            continue
        data = json.loads((base_dir / data_file).read_text(encoding="utf-8"))
        loaded_modules.append((m, data))

        if kind == "knowledge":
            for ch in data.get("chapters", []):
                for u in ch.get("units", []):
                    if u.get("id"):
                        known_unit_ids.add(u["id"])

    for m, data in loaded_modules:
        mod_label = f"{m['key']} ({m['data_file']})"
        if m["kind"] == "knowledge":
            chapters = data.get("chapters", [])
            if not chapters:
                errors.append(f"{mod_label}: no chapters found")
            seen_uids = set()
            for ch in chapters:
                ch_no = ch.get("chapter_no")
                for u in ch.get("units", []):
                    uid = u.get("id")
                    if not uid or uid in seen_uids:
                        errors.append(f"{mod_label}: missing or duplicate unit id '{uid}'")
                    seen_uids.add(uid)
                    if not u.get("title"):
                        errors.append(f"{mod_label} [{uid}]: missing 'title'")
                    if not u.get("tldr"):
                        warnings.append(f"{mod_label} [{uid}]: missing 'tldr' one-line conclusion")
                    prio = u.get("priority", "key")
                    if prio not in VALID_PRIORITIES:
                        errors.append(f"{mod_label} [{uid}]: invalid priority '{prio}'")
                    src = u.get("source", "")
                    if not src:
                        warnings.append(f"{mod_label} [{uid}]: missing 'source' citation")
                    else:
                        perr = _check_source_pages(src, ch_no, ch_max_pages)
                        if perr:
                            errors.append(f"{mod_label} [{uid}]: {perr}")
                    sc_q = (u.get("self_check") or {}).get("q", "")
                    if sc_q and META_REF_RE.search(sc_q):
                        errors.append(f"{mod_label} [{uid}]: meta-reference leaked in self_check.q")
        elif m["kind"] == "quiz":
            questions = data.get("questions", [])
            terms = data.get("terms", [])
            if not questions and not terms:
                errors.append(f"{mod_label}: quiz has zero questions")
            seen_ids = set()
            seen_stems: dict[str, str] = {}
            single_answers: list[tuple[str, str]] = []

            for q in questions:
                qid = q.get("id")
                if not qid or qid in seen_ids:
                    errors.append(f"{mod_label}: missing or duplicate question id '{qid}'")
                seen_ids.add(qid)

                qtype = q.get("type")
                if qtype not in VALID_QTYPES:
                    errors.append(f"{mod_label} [{qid}]: invalid question type '{qtype}'")
                    continue

                stem = (q.get("stem") or "").strip()
                if not stem:
                    errors.append(f"{mod_label} [{qid}]: empty stem")
                else:
                    norm = _norm_text(stem)
                    if norm in seen_stems:
                        warnings.append(f"{mod_label} [{qid}]: duplicate stem with '{seen_stems[norm]}'")
                    else:
                        seen_stems[norm] = qid
                    if META_REF_RE.search(stem):
                        errors.append(f"{mod_label} [{qid}]: meta-reference to PPT/slides/materials leaked in stem")
                    if lang in {"en", "en-zh"} and CJK_OR_FULLWIDTH_RE.search(stem):
                        errors.append(f"{mod_label} [{qid}]: CJK or full-width punctuation found in English stem")

                explain = (q.get("explain") or "").strip()
                if explain and META_REF_RE.search(explain):
                    errors.append(f"{mod_label} [{qid}]: meta-reference to PPT/slides/materials leaked in explain")

                src = (q.get("source") or "").strip()
                if not src:
                    warnings.append(f"{mod_label} [{qid}]: missing 'source' citation")
                else:
                    perr = _check_source_pages(src, q.get("chapter_no"), ch_max_pages)
                    if perr:
                        errors.append(f"{mod_label} [{qid}]: {perr}")

                uid_ref = q.get("unit_id")
                if uid_ref and known_unit_ids and uid_ref not in known_unit_ids:
                    warnings.append(f"{mod_label} [{qid}]: unit_id '{uid_ref}' not found in knowledge_units.json")

                ans = str(q.get("answer") or "").strip()
                if qtype in {"single", "multi"}:
                    opts = q.get("options")
                    if not isinstance(opts, list) or len(opts) < 2 or len(opts) > len(LETTERS):
                        errors.append(f"{mod_label} [{qid}]: options must be a list of 2..{len(LETTERS)} items")
                        continue
                    if qtype == "single" and len(opts) != 4:
                        warnings.append(f"{mod_label} [{qid}]: single-choice normally has 4 options (got {len(opts)})")
                    allowed = set(LETTERS[: len(opts)])
                    for i, opt in enumerate(opts):
                        otext = (opt or "").strip()
                        if not otext:
                            errors.append(f"{mod_label} [{qid}]: empty option {LETTERS[i]}")
                        if LAZY_OPT_RE.match(otext):
                            errors.append(f"{mod_label} [{qid}]: lazy option '{otext}' is forbidden")
                        if META_REF_RE.search(otext):
                            errors.append(f"{mod_label} [{qid}]: meta-reference leaked in option {LETTERS[i]}")
                        if lang in {"en", "en-zh"} and CJK_OR_FULLWIDTH_RE.search(otext):
                            errors.append(f"{mod_label} [{qid}]: CJK/full-width punctuation in English option {LETTERS[i]}")
                    if qtype == "single":
                        if len(ans) != 1 or ans not in allowed:
                            errors.append(f"{mod_label} [{qid}]: single-choice answer '{ans}' invalid for {len(opts)} options")
                        else:
                            single_answers.append((qid, ans))
                    else:
                        if (
                            len(ans) < 2
                            or len(ans) >= len(opts)
                            or ans != "".join(sorted(set(ans)))
                            or not set(ans).issubset(allowed)
                        ):
                            errors.append(
                                f"{mod_label} [{qid}]: multi-choice answer '{ans}' must be 2..{len(opts)-1} sorted unique letters"
                            )
                elif qtype == "judge":
                    if ans not in {"T", "F"}:
                        errors.append(f"{mod_label} [{qid}]: judge answer must be 'T' or 'F' (got '{ans}')")
                elif qtype == "short":
                    if not ans:
                        errors.append(f"{mod_label} [{qid}]: short-answer question missing reference 'answer'")

            # Check consecutive identical answers and overall distribution on single-choice
            for i in range(2, len(single_answers)):
                if single_answers[i][1] == single_answers[i - 1][1] == single_answers[i - 2][1]:
                    errors.append(
                        f"{mod_label}: 3 consecutive single-choice answers '{single_answers[i][1]}' "
                        f"ending at '{single_answers[i][0]}'"
                    )
            if len(single_answers) >= 8:
                counts = Counter(a for _, a in single_answers)
                vals = [counts.get(lt, 0) for lt in "ABCD"]
                if max(vals) - min(vals) > 2:
                    errors.append(
                        f"{mod_label}: unbalanced single-choice distribution A/B/C/D = {vals} (max-min > 2)"
                    )
                elif max(vals) - min(vals) > 1:
                    warnings.append(
                        f"{mod_label}: slightly uneven single-choice distribution A/B/C/D = {vals} (ideal diff <= 1)"
                    )

            for t in terms:
                tid = t.get("id")
                if not tid or tid in seen_ids:
                    errors.append(f"{mod_label}: missing or duplicate fill-in id '{tid}'")
                seen_ids.add(tid)
                prompt = (t.get("prompt") or "").strip()
                if not prompt or not (t.get("answer") or "").strip():
                    errors.append(f"{mod_label} [{tid}]: fill-in item missing prompt or answer")
                if prompt and META_REF_RE.search(prompt):
                    errors.append(f"{mod_label} [{tid}]: meta-reference leaked in prompt")

    return errors, warnings


def main() -> None:
    ap = argparse.ArgumentParser(description="Validate suite.json and all referenced study JSON files.")
    ap.add_argument("suite_json", type=Path, help="Path to suite.json")
    ap.add_argument("--extracted", type=Path, default=None, help="Optional extracted dir to verify slide/page bounds")
    args = ap.parse_args()

    errors, warnings = validate_suite(args.suite_json, args.extracted)
    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[FAIL] {e}", file=sys.stderr)

    if errors:
        print(f"\nValidation FAILED ({len(errors)} error(s), {len(warnings)} warning(s)).", file=sys.stderr)
        sys.exit(1)
    print(f"Validation PASSED (0 errors, {len(warnings)} warning(s)).")


if __name__ == "__main__":
    main()
