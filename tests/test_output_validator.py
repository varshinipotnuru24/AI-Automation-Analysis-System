import unittest
from io import StringIO
from unittest.mock import patch

from modules.output_validator import (
    display_validation_results,
    validate_task1,
    validate_task2,
    validate_task3,
)


def numbered_section(name):
    return "\n".join(
        f"{number}. **{name} item {number}** Explanation."
        for number in range(1, 6)
    )


VALID_BUSINESS_REPORT = f"""# Advantages
{numbered_section('Advantage')}
# Disadvantages
{numbered_section('Disadvantage')}
"""


VALID_QUANTUM_REPORT = """# Quantum Computing Comparison
| Dimension | AI | Quantum Computing |
| --- | --- | --- |
| Principle | Learns patterns | Uses quantum states |
| Processing | Classical computation | Quantum algorithms |
| Maturity | Widely deployed | Experimental hardware |
| Applications | Recommendations | Specific research problems |
| Limitations | Bias and data quality | Noise and error correction |
"""


class OutputValidatorTests(unittest.TestCase):
    def test_valid_ecommerce_output_passes(self):
        self.assertTrue(all(result[0] for result in validate_task1(VALID_BUSINESS_REPORT)))

    def test_valid_medical_output_passes(self):
        self.assertTrue(all(result[0] for result in validate_task2(VALID_BUSINESS_REPORT)))

    def test_valid_quantum_comparison_output_passes(self):
        self.assertTrue(validate_task3(VALID_QUANTUM_REPORT)[0])

    def test_missing_required_section_is_detected(self):
        results = validate_task1("# Advantages\n" + numbered_section("Advantage"))

        self.assertTrue(results[0][0])
        self.assertFalse(results[1][0])
        self.assertIn("Disadvantages section not found", results[1][1])

    def test_fewer_than_five_items_are_rejected(self):
        report = VALID_BUSINESS_REPORT.replace(
            "5. **Advantage item 5** Explanation.\n", ""
        )

        self.assertFalse(validate_task1(report)[0][0])

    def test_more_than_five_items_are_rejected(self):
        report = VALID_BUSINESS_REPORT.replace(
            "# Disadvantages",
            "6. **Advantage item 6** Explanation.\n# Disadvantages",
        )

        self.assertFalse(validate_task1(report)[0][0])

    def test_empty_numbered_item_is_rejected(self):
        report = VALID_BUSINESS_REPORT.replace(
            "3. **Advantage item 3** Explanation.", "3. **** Explanation."
        )

        self.assertFalse(validate_task1(report)[0][0])

    def test_quantum_table_with_incorrect_column_count_is_rejected(self):
        report = VALID_QUANTUM_REPORT.replace(
            "| Applications | Recommendations | Specific research problems |",
            "| Applications | Recommendations |",
        )

        valid, message = validate_task3(report)
        self.assertFalse(valid)
        self.assertIn("incorrect number of columns", message)

    def test_quantum_table_with_missing_cell_is_rejected(self):
        report = VALID_QUANTUM_REPORT.replace(
            "| Maturity | Widely deployed | Experimental hardware |",
            "| Maturity |  | Experimental hardware |",
        )

        valid, message = validate_task3(report)
        self.assertFalse(valid)
        self.assertIn("empty cell", message)

    def test_display_validation_results_returns_and_prints_overall_status(self):
        with patch("sys.stdout", new_callable=StringIO) as output:
            overall_status = display_validation_results([(True, "First"), (False, "Second")])

        self.assertFalse(overall_status)
        self.assertIn("[PASS] First", output.getvalue())
        self.assertIn("[FAIL] Second", output.getvalue())
        self.assertIn("Some output validation checks failed.", output.getvalue())
