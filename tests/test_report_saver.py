# tests/test_report_saver.py
import os
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from modules.report_saver import save_report


class ReportSaverTests(unittest.TestCase):

    def setUp(self):
        self._temp_dir = tempfile.TemporaryDirectory()
        self.project_directory = Path(self._temp_dir.name)
        self.fake_module_path = (
            self.project_directory / "modules" / "report_saver.py"
        )
        self.fake_module_path.parent.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        self._temp_dir.cleanup()

    def save_in_temporary_project(self, report, task_name):
        with patch(
            "modules.report_saver.__file__",
            str(self.fake_module_path),
        ):
            return save_report(report, task_name)

    def test_saves_utf8_report_and_creates_reports_directory(self):
        report = "Analysis complete: café ★"

        saved_path = self.save_in_temporary_project(
            report,
            "medical",
        )

        self.assertIsNotNone(saved_path)
        self.assertTrue(saved_path.is_file())
        self.assertEqual(
            saved_path.read_text(encoding="utf-8"),
            report,
        )
        self.assertEqual(
            saved_path.parent,
            self.project_directory / "reports",
        )

    def test_sanitizes_path_traversal_and_invalid_filename_characters(self):
        saved_path = self.save_in_temporary_project(
            "safe",
            "../private\\report:*?",
        )

        self.assertIsNotNone(saved_path)
        self.assertEqual(
            saved_path.parent,
            self.project_directory / "reports",
        )
        self.assertNotIn("..", saved_path.name)
        self.assertNotIn("\\", saved_path.name)
        self.assertNotIn(":", saved_path.name)

    def test_empty_or_invalid_task_name_uses_safe_default(self):
        saved_path = self.save_in_temporary_project(
            "safe",
            "!!!",
        )

        self.assertTrue(saved_path.name.startswith("report_"))

        saved_path = self.save_in_temporary_project(
            "safe",
            None,
        )

        self.assertTrue(saved_path.name.startswith("report_"))

    def test_different_reports_receive_unique_filenames(self):
        with patch("modules.report_saver.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 1, 1)

            first = self.save_in_temporary_project("first", "task")
            second = self.save_in_temporary_project("second", "task")

        self.assertNotEqual(first, second)

    def test_disk_or_permission_error_returns_none_without_crashing(self):
        with (
            patch(
                "modules.report_saver.__file__",
                str(self.fake_module_path),
            ),
            patch.object(
                Path,
                "mkdir",
                side_effect=OSError("disk full"),
            ),
        ):
            result = save_report("report", "task")

        self.assertIsNone(result)

    @unittest.skipIf(os.name == "nt", "Directory symlink creation may require Windows privileges.")
    def test_rejects_reports_directory_symlink_outside_project(self):
        outside_directory = self.project_directory / "outside"
        outside_directory.mkdir()
        (self.project_directory / "reports").symlink_to(
            outside_directory,
            target_is_directory=True,
        )

        saved_path = self.save_in_temporary_project("safe", "task")

        self.assertIsNone(saved_path)
        self.assertEqual(list(outside_directory.iterdir()), [])