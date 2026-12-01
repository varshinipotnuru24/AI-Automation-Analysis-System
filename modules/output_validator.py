
import re


def extract_section(text, keyword):
    """
    Extract a report section using its heading.
    Stop when the next Markdown heading is encountered.
    """

    lines = text.splitlines()
    section_lines = []
    section_found = False

    for line in lines:
        stripped_line = line.strip()

        if stripped_line.startswith("#"):
            heading = stripped_line.lstrip("#").strip()

            # Match the keyword as a complete word.
            if re.search(
                rf"\b{re.escape(keyword)}\b",
                heading,
                re.IGNORECASE
            ):
                section_found = True
                continue

            elif section_found:
                break

        elif section_found:
            section_lines.append(line)

    return "\n".join(section_lines)
 

def get_numbered_items(section):
    """
    Extract the numbers of items that begin with a bold title.
    """

    pattern = r"^\s*(\d+)[\.\)]\s+\*\*"
    matches = re.findall(pattern, section, re.MULTILINE)

    return [int(number) for number in matches]


def validate_five_items(text, section_name):
    """
    Validate whether a section contains exactly five
    consecutively numbered items from 1 to 5.
    """

    section = extract_section(text, section_name)

    if not section:
        return False, f"{section_name} section not found."

    numbers = get_numbered_items(section)

    expected_numbers = [1, 2, 3, 4, 5]

    if numbers == expected_numbers:
        return True, (
            f"{section_name}: Exactly 5 correctly numbered items found."
        )

    return False, (
        f"{section_name}: Expected numbering 1-5, "
        f"but found {numbers}."
    )


def validate_task1(text):
    results = [
        validate_five_items(text, "Advantages"),
        validate_five_items(text, "Disadvantages"),
    ]

    return results


def validate_task2(text):
    """
    Validate medical report.
    """

    results = [
        validate_five_items(text, "Advantages"),
        validate_five_items(text, "Disadvantages"),
    ]

    return results


def validate_task3(text):
    """
    Validate AI vs Quantum Computing comparison table.
    """

    section = extract_section(text, "Quantum Computing Comparison")

    if not section:
        return False, "Comparison section not found."

    table_rows = [
        line for line in section.splitlines()
        if line.strip().startswith("|")
        and not re.match(r"^\s*\|[\s:\-|]+\|\s*$", line)
    ]

    # First table row contains column headings.
    comparison_count = max(0, len(table_rows) - 1)

    if comparison_count == 5:
        return True, "Comparison table: Exactly 5 dimensions found."

    return False, (
        f"Comparison table: Expected 5 dimensions, "
        f"but found {comparison_count}."
    )



def display_validation_results(results):
    """
    Display validation results in the terminal.
    Accepts either a single tuple or a list of tuples.
    """

    print("\nOUTPUT VALIDATION RESULTS")
    print("=" * 50)

    # Convert a single validation tuple into a list.
    if isinstance(results, tuple):
        results = [results]

    all_valid = True

    for is_valid, message in results:

        status = "PASS" if is_valid else "FAIL"

        print(f"[{status}] {message}")

        if not is_valid:
            all_valid = False

    print("=" * 50)

    if all_valid:
        print("All output validation checks passed.")
    else:
        print("Some output validation checks failed.")

    return all_valid
