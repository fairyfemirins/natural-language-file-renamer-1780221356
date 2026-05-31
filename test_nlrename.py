#!/usr/bin/env python3
"""
Tests for Natural Language File Renamer (nlrename).
"""

import os
import tempfile
import unittest
from datetime import datetime
from nlrename import parse_pattern, rename_files


class TestNaturalLanguageFileRenamer(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.test_files = [
            "test_file.txt",
            "DRAFT_report.pdf",
            "UPPERCASE.TXT",
            "mixedCase.log"
        ]
        for filename in self.test_files:
            with open(os.path.join(self.temp_dir, filename), 'w') as f:
                f.write("")

    def tearDown(self):
        for filename in os.listdir(self.temp_dir):
            os.remove(os.path.join(self.temp_dir, filename))
        os.rmdir(self.temp_dir)

    def test_todays_date_pattern(self):
        transform, _ = parse_pattern("today's date + original name")
        today = datetime.now().strftime("%Y-%m-%d")
        self.assertEqual(transform("test", ".txt"), f"{today}_test")

    def test_lowercase_pattern(self):
        transform, _ = parse_pattern("lowercase")
        self.assertEqual(transform("UPPERCASE", ".TXT"), "uppercase.txt")

    def test_uppercase_pattern(self):
        transform, _ = parse_pattern("uppercase")
        self.assertEqual(transform("lowercase", ".txt"), "LOWERCASE.TXT")

    def test_replace_pattern(self):
        # Test exact match
        transform, _ = parse_pattern("replace DRAFT with final")
        result = transform("DRAFT_report", ".pdf")
        print(f"DEBUG: result='{result}', expected='final_report.pdf'")
        self.assertEqual(result, "final_report.pdf")
        
        # Test case insensitivity
        transform, _ = parse_pattern("replace draft with final")
        self.assertEqual(transform("draft_report", ".pdf"), "final_report.pdf")
        
        # Test partial match
        transform, _ = parse_pattern("replace report with summary")
        self.assertEqual(transform("DRAFT_report", ".pdf"), "DRAFT_summary.pdf")

    def test_prepend_pattern(self):
        transform, _ = parse_pattern("prepend project_")
        self.assertEqual(transform("file", ".txt"), "project_file")

    def test_append_pattern(self):
        transform, _ = parse_pattern("append _backup")
        self.assertEqual(transform("file", ".txt"), "file_backup")

    def test_dry_run(self):
        renamed = rename_files(self.temp_dir, "lowercase", dry_run=True)
        self.assertEqual(len(renamed), 4)
        for old, new in renamed:
            name, ext = os.path.splitext(new)
            self.assertEqual(name.lower(), name)  # Check if name is lowercase
            # Do not check extension case (preserve original)


if __name__ == "__main__":
    unittest.main()