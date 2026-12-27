#!/usr/bin/env python3
"""Unit tests for Exam Prep Studio scripts (zero external dependencies)."""

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_study_suite as builder
import extract_materials as extractor
import validate_suite as validator


def _make_minimal_pptx(path: Path) -> None:
    slide1 = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        "<p:cSld><p:spTree><p:sp><p:txBody>"
        "<a:p><a:r><a:t>Chapter 1 </a:t></a:r><a:r><a:t>Time Value of Money</a:t></a:r></a:p>"
        "<a:p><a:r><a:t>Compounding increases effective annual rate.</a:t></a:r></a:p>"
        "</p:txBody></p:sp></p:spTree></p:cSld></p:sld>"
    )
    slide2 = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        "<p:cSld><p:spTree></p:spTree></p:cSld></p:sld>"
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("ppt/slides/slide1.xml", slide1)
        zf.writestr("ppt/slides/slide2.xml", slide2)


def _make_minimal_docx(path: Path) -> None:
    doc = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>"
        "<w:p><w:r><w:t>Capital Budgeting Overview</w:t></w:r></w:p>"
        "<w:tbl><w:tr>"
        "<w:tc><w:p><w:r><w:t>Metric</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:p><w:r><w:t>Rule</w:t></w:r></w:p></w:tc>"
        "</w:tr><w:tr>"
        "<w:tc><w:p><w:r><w:t>NPV</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:p><w:r><w:t>Accept if positive</w:t></w:r></w:p></w:tc>"
        "</w:tr></w:tbl>"
        "</w:body></w:document>"
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("word/document.xml", doc)


class TestExtractMaterials(unittest.TestCase):
    def test_pptx_joins_runs_within_paragraph(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "Chapter 1 Demo.pptx"
            _make_minimal_pptx(p)
            pages = extractor.extract_pptx(p)
            self.assertEqual(len(pages), 2)
            self.assertEqual(
                pages[0]["text"],
                "Chapter 1 Time Value of Money\nCompounding increases effective annual rate.",
            )
            self.assertEqual(pages[1]["text"], "")
            self.assertEqual(extractor.detect_chapter_no(p), 1)

    def test_docx_preserves_tables_as_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "notes.docx"
            _make_minimal_docx(p)
            pages = extractor.extract_docx(p)
            self.assertEqual(len(pages), 1)
            self.assertIn("Capital Budgeting Overview", pages[0]["text"])
            self.assertIn("| Metric | Rule |", pages[0]["text"])
            self.assertIn("| NPV | Accept if positive |", pages[0]["text"])


class TestValidateSuite(unittest.TestCase):
    def test_demo_suite_passes_cleanly(self) -> None:
        errors, warnings = validator.validate_suite(ROOT / "examples/demo_course/suite.json")
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_validator_catches_redline_violations(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            (td_path / "suite.json").write_text(
                json.dumps(
                    {
                        "course_title": "Test",
                        "lang": "en-zh",
                        "modules": [
                            {
                                "key": "s1",
                                "kind": "quiz",
                                "file": "s1.html",
                                "short": "S1",
                                "title": "S1",
                                "storage_key": "k1",
                                "data_file": "s1.json",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            (td_path / "s1.json").write_text(
                json.dumps(
                    {
                        "questions": [
                            {
                                "id": "q1",
                                "chapter_no": 1,
                                "type": "single",
                                "stem": "According to the lecture slides, what is X?",
                                "options": ["Opt1", "Opt2", "Opt3", "All of the above"],
                                "answer": "A",
                                "explain": "根据PPT可知答案。",
                                "source": "第1章第99页",
                            },
                            {
                                "id": "q2",
                                "chapter_no": 1,
                                "type": "single",
                                "stem": "What is Y？（中文括号）",
                                "options": ["O1", "O2", "O3", "O4"],
                                "answer": "A",
                                "explain": "Ok.",
                                "source": "第1章第2页",
                            },
                            {
                                "id": "q3",
                                "chapter_no": 1,
                                "type": "single",
                                "stem": "What is Z?",
                                "options": ["O1", "O2", "O3", "O4"],
                                "answer": "A",
                                "explain": "Ok.",
                                "source": "第1章第2页",
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )
            ext = td_path / "ext"
            ext.mkdir()
            (ext / "manifest.json").write_text(
                json.dumps({"files": [{"detected_chapter": 1, "page_count": 20}]}),
                encoding="utf-8",
            )
            errors, _ = validator.validate_suite(td_path / "suite.json", ext)
            self.assertTrue(any("meta-reference" in e and "stem" in e for e in errors))
            self.assertTrue(any("meta-reference" in e and "explain" in e for e in errors))
            self.assertTrue(any("lazy option" in e for e in errors))
            self.assertTrue(any("out of range" in e for e in errors))
            self.assertTrue(any("CJK" in e for e in errors))
            self.assertTrue(any("3 consecutive" in e for e in errors))


class TestBuildStudySuite(unittest.TestCase):
    def test_safe_json_escapes_closing_script_tag(self) -> None:
        raw = builder.safe_json({"code": "</script><script>alert(1)</script>"})
        self.assertNotIn("</script>", raw)
        self.assertIn("<\\/script>", raw)

    def test_zh_mode_and_optional_math_tags(self) -> None:
        suite = {
            "course_title": "数据结构",
            "lang": "zh",
            "math": True,
            "chapters": ["排序"],
            "modules": [
                {
                    "key": "s1",
                    "kind": "quiz",
                    "file": "s1.html",
                    "short": "第 1 套",
                    "title": "模拟卷",
                    "storage_key": "ds-s1",
                    "data_file": "s1.json",
                }
            ],
        }
        data = {
            "questions": [
                {
                    "id": "q1",
                    "chapter_no": 1,
                    "type": "judge",
                    "stem": "快速排序的平均时间复杂度为 `O(n log n)`。",
                    "answer": "T",
                    "explain": "每次划分大致均分数组时，递归树深度为 $\\log n$。",
                    "source": "第1章第5页",
                }
            ]
        }
        out = builder.build_quiz_html(suite, suite["modules"][0], data)
        self.assertIn('const EXAM_LANG = "zh";', out)
        self.assertIn("katex.min.css", out)
        self.assertIn("formatRichText", out)


if __name__ == "__main__":
    unittest.main()
