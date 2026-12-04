import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from modules.report_saver import save_report


class ReportSaverTests(unittest.TestCase):

    def setUp(self):
        self.test_root = (
            Path(__file__).resolve().parent
            / ".test_report_workspace"
        )
        self.test_root.mkdir(exist_ok=True)

        with tempfile.NamedTemporaryFile(dir=self.test_root) as marker:
            self.project_directory = Path(marker.name)

        self.project_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.fake_module_path = (
            self.project_directory
            / "modules"
            / "report_saver.py"
        )

    def tearDown(self):
        reports_directory = self.project_directory / "reports"

        if reports_directory.exists():
            for report in reports_directory.glob("*"):
                report.unlink()

            reports_directory.rmdir()

        modules_directory = self.project_directory / "modules"

        if modules_directory.exists():
            modules_directory.rmdir()

        self.project_directory.rmdir()
        self.test_root.rmdir()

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