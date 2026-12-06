# tests/test_report_saver.py
import os
import subprocess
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
        self._outside_temp_dir = tempfile.TemporaryDirectory()
        self.outside_directory = Path(self._outside_temp_dir.name) / "outside"
        self.outside_directory.mkdir()
        self.fake_module_path = (
            self.project_directory / "modules" / "report_saver.py"
        )
        self.fake_module_path.parent.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        self._temp_dir.cleanup()
        self._outside_temp_dir.cleanup()

    def create_windows_junction(self, junction_path, target_path):
        try:
            result = subprocess.run(
                [
                    "cmd.exe",
                    "/c",
                    "mklink",
                    "/J",
                    str(junction_path),
                    str(target_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
        except (FileNotFoundError, PermissionError) as error:
            self.skipTest(f"Windows junction creation is unavailable: {error}")

        if result.returncode != 0:
            output = f"{result.stdout}\n{result.stderr}".lower()
            unavailable_markers = (
                "access is denied",
                "sufficient privilege",
                "request is not supported",
                "not supported",
            )
            if any(marker in output for marker in unavailable_markers):
                self.skipTest(
                    "The environment does not permit Windows junction creation: "
                    f"{result.stdout or result.stderr}"
                )
            self.fail(
                "Windows junction creation failed: "
                f"{result.stdout or result.stderr}"
            )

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

    def test_existing_report_file_is_not_overwritten(self):
        reports_directory = self.project_directory / "reports"
        reports_directory.mkdir()
        existing_report = reports_directory / "task_20260101_000000_000000.txt"
        existing_report.write_text("original content", encoding="utf-8")

        with patch("modules.report_saver.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 1, 1)
            saved_path = self.save_in_temporary_project("new content", "task")

        self.assertIsNotNone(saved_path)
        self.assertNotEqual(saved_path, existing_report)
        self.assertEqual(
            existing_report.read_text(encoding="utf-8"),
            "original content",
        )
        self.assertEqual(saved_path.read_text(encoding="utf-8"), "new content")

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

    def test_unencodable_report_returns_none_and_removes_partial_file(self):
        result = self.save_in_temporary_project(
            "Report content before invalid character: \ud800",
            "task",
        )

        self.assertIsNone(result)
        reports_directory = self.project_directory / "reports"
        self.assertTrue(reports_directory.is_dir())
        self.assertEqual(list(reports_directory.iterdir()), [])

    def test_write_failure_removes_partial_file(self):
        original_open = Path.open

        def partial_write_then_fail(path, mode="r", *args, **kwargs):
            report_file = original_open(path, mode, *args, **kwargs)
            if mode != "x":
                return report_file

            class PartialWriter:
                def __enter__(self):
                    return self

                def __exit__(self, exception_type, exception, traceback):
                    report_file.close()

                def write(self, report):
                    report_file.write(report[:5])
                    raise OSError("disk full")

            return PartialWriter()

        with (
            patch(
                "modules.report_saver.__file__",
                str(self.fake_module_path),
            ),
            patch.object(Path, "open", new=partial_write_then_fail),
        ):
            result = save_report("A report that fails partway through.", "task")

        self.assertIsNone(result)
        reports_directory = self.project_directory / "reports"
        self.assertTrue(reports_directory.is_dir())
        self.assertEqual(list(reports_directory.iterdir()), [])

    def test_failed_write_does_not_remove_existing_report(self):
        reports_directory = self.project_directory / "reports"
        reports_directory.mkdir()
        existing_report = reports_directory / "task_20260101_000000_000000.txt"
        existing_report.write_text("existing report", encoding="utf-8")

        with patch("modules.report_saver.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 1, 1)
            result = self.save_in_temporary_project(
                "Report content before invalid character: \ud800",
                "task",
            )

        self.assertIsNone(result)
        self.assertEqual(
            existing_report.read_text(encoding="utf-8"),
            "existing report",
        )
        self.assertEqual(list(reports_directory.iterdir()), [existing_report])

    @unittest.skipIf(os.name == "nt", "Directory symlink creation may require Windows privileges.")
    def test_rejects_reports_directory_symlink_outside_project(self):
        (self.project_directory / "reports").symlink_to(
            self.outside_directory,
            target_is_directory=True,
        )

        saved_path = self.save_in_temporary_project("safe", "task")

        self.assertIsNone(saved_path)
        self.assertEqual(list(self.outside_directory.iterdir()), [])

    @unittest.skipIf(os.name == "nt", "Use junction coverage on Windows.")
    def test_rejects_reports_directory_symlink_to_project_sibling(self):
        sibling_directory = self.project_directory / "private"
        sibling_directory.mkdir()
        (self.project_directory / "reports").symlink_to(
            sibling_directory,
            target_is_directory=True,
        )

        saved_path = self.save_in_temporary_project("safe", "task")

        self.assertIsNone(saved_path)
        self.assertEqual(list(sibling_directory.iterdir()), [])

    @unittest.skipUnless(os.name == "nt", "Windows junction-specific coverage.")
    def test_rejects_reports_directory_junction_outside_project(self):
        junction_path = self.project_directory / "reports"
        self.create_windows_junction(junction_path, self.outside_directory)

        try:
            saved_path = self.save_in_temporary_project("safe", "task")
            self.assertIsNone(saved_path)
            self.assertEqual(list(self.outside_directory.iterdir()), [])
        finally:
            junction_path.rmdir()

    @unittest.skipUnless(os.name == "nt", "Windows junction-specific coverage.")
    def test_rejects_reports_directory_junction_to_project_sibling(self):
        sibling_directory = self.project_directory / "private"
        sibling_directory.mkdir()
        junction_path = self.project_directory / "reports"
        self.create_windows_junction(junction_path, sibling_directory)

        try:
            saved_path = self.save_in_temporary_project("safe", "task")
            self.assertIsNone(saved_path)
            self.assertEqual(list(sibling_directory.iterdir()), [])
        finally:
            junction_path.rmdir()

    def test_regular_file_named_reports_is_preserved_and_rejected(self):
        reports_path = self.project_directory / "reports"
        reports_path.write_text("keep this file", encoding="utf-8")

        saved_path = self.save_in_temporary_project("safe", "task")

        self.assertIsNone(saved_path)
        self.assertTrue(reports_path.is_file())
        self.assertEqual(
            reports_path.read_text(encoding="utf-8"),
            "keep this file",
        )