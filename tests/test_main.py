import unittest
from io import StringIO
from unittest.mock import patch

import main as cli


class MainCliTests(unittest.TestCase):
    def test_main_module_imports_successfully(self):
        self.assertTrue(callable(cli.main))

    def test_menu_is_displayed_and_exit_does_not_run_a_task(self):
        with (
            patch("builtins.input", return_value="4") as mock_input,
            patch("sys.stdout", new_callable=StringIO) as output,
            patch.object(cli, "run_ecommerce_task") as ecommerce_task,
            patch.object(cli, "run_medical_task") as medical_task,
            patch.object(cli, "run_quantum_task") as quantum_task,
        ):
            cli.main()

        self.assertEqual(mock_input.call_count, 1)
        self.assertIn("1. E-commerce AI Automation (Medium Criticality)", output.getvalue())
        self.assertIn("2. Medical AI Automation (High Criticality)", output.getvalue())
        self.assertIn("3. AI vs Quantum Computing Analysis", output.getvalue())
        self.assertIn("4. Exit", output.getvalue())
        self.assertIn("Thank you for using the application!", output.getvalue())
        self.assertIn("Exiting...", output.getvalue())
        ecommerce_task.assert_not_called()
        medical_task.assert_not_called()
        quantum_task.assert_not_called()

    def test_each_task_option_invokes_its_entry_point(self):
        task_options = (
            ("1", "run_ecommerce_task"),
            ("2", "run_medical_task"),
            ("3", "run_quantum_task"),
        )

        for choice, expected_task in task_options:
            with self.subTest(choice=choice):
                with (
                    patch("builtins.input", side_effect=[choice, "", "4"]),
                    patch("sys.stdout", new_callable=StringIO),
                    patch.object(cli, "run_ecommerce_task") as ecommerce_task,
                    patch.object(cli, "run_medical_task") as medical_task,
                    patch.object(cli, "run_quantum_task") as quantum_task,
                ):
                    cli.main()

                task_mocks = {
                    "run_ecommerce_task": ecommerce_task,
                    "run_medical_task": medical_task,
                    "run_quantum_task": quantum_task,
                }
                for task_name, task_mock in task_mocks.items():
                    if task_name == expected_task:
                        task_mock.assert_called_once_with()
                    else:
                        task_mock.assert_not_called()

    def test_invalid_input_displays_message_and_continues_to_exit(self):
        with (
            patch("builtins.input", side_effect=["invalid", "", "4"]),
            patch("sys.stdout", new_callable=StringIO) as output,
            patch.object(cli, "run_ecommerce_task") as ecommerce_task,
            patch.object(cli, "run_medical_task") as medical_task,
            patch.object(cli, "run_quantum_task") as quantum_task,
        ):
            cli.main()

        self.assertIn("Invalid choice!", output.getvalue())
        self.assertIn("Please enter a number between 1 and 4.", output.getvalue())
        self.assertIn("Thank you for using the application!", output.getvalue())
        ecommerce_task.assert_not_called()
        medical_task.assert_not_called()
        quantum_task.assert_not_called()
