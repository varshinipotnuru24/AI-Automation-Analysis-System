import re


def _heading_level(line: str) -> int | None:
    """Return Markdown heading level (1-6) if line is a heading, else None."""

    match = re.match(r"^(#{1,6})\s+\S", line.strip())
    return len(match.group(1)) if match else None


def extract_section(text: str, keyword: str) -> str:
    """Extract a Markdown section using its heading."""

    if not isinstance(text, str) or not text.strip():
        return ""

    lines = text.splitlines()
    section_lines: list[str] = []
    section_level: int | None = None

    for line in lines:
        level = _heading_level(line)

        if level is not None:
            heading = re.sub(r"^#{1,6}\s+", "", line.strip())
            heading = re.sub(r"\s+#+$", "", heading).strip()

            if section_level is None and re.search(
                rf"\b{re.escape(keyword)}\b",
                heading,
                re.IGNORECASE,
            ):
                section_level = level
                continue

            if section_level is not None and level <= section_level:
                break

            if section_level is not None:
                section_lines.append(line)

        elif section_level is not None:
            section_lines.append(line)

    return "\n".join(section_lines)


def get_numbered_items(section: str) -> list[int]:
    """Extract numbered items with non-empty bold titles."""

    if not isinstance(section, str):
        return []

    pattern = r"^\s*(\d+)[\.\)]\s+\*\*([^*]+)\*\*"
    matches = re.findall(pattern, section, re.MULTILINE)

    return [
        int(number)
        for number, title in matches
        if title.strip()
    ]


def validate_five_items(
    text: str,
    section_name: str,
) -> tuple[bool, str]:
    """Validate exactly five sequentially numbered items."""

    if not isinstance(text, str) or not text.strip():
        return False, "Invalid or empty report content."

    section = extract_section(text, section_name)

    if not section.strip():
        return False, f"{section_name} section not found or empty."

    numbers = get_numbered_items(section)
    expected_numbers = [1, 2, 3, 4, 5]

    if numbers == expected_numbers:
        return True, (
            f"{section_name}: Exactly five numbered items "
            "with non-empty titles found."
        )

    return False, (
        f"{section_name}: Expected numbering 1-5, "
        f"but found {numbers}."
    )


def validate_task1(text: str) -> list[tuple[bool, str]]:
    """Validate the e-commerce automation report."""

    return [
        validate_five_items(text, "Advantages"),
        validate_five_items(text, "Disadvantages"),
    ]


def validate_task2(text: str) -> list[tuple[bool, str]]:
    """Validate the medical automation report."""

    return [
        validate_five_items(text, "Advantages"),
        validate_five_items(text, "Disadvantages"),
    ]


def validate_task3(text: str) -> tuple[bool, str]:
    """Validate exactly five comparison dimensions."""

    if not isinstance(text, str) or not text.strip():
        return False, "Invalid or empty report content."

    section = extract_section(
        text,
        "Quantum Computing Comparison",
    )

    if not section.strip():
        return False, "Comparison section not found or empty."

    table_rows: list[list[str]] = []

    for line in section.splitlines():
        stripped_line = line.strip()

        if not stripped_line.startswith("|"):
            continue

        # Ignore Markdown separator rows.
        if re.fullmatch(r"\|[\s:\-|]+\|", stripped_line):
            continue

        cells = [
            cell.strip()
            for cell in stripped_line.strip("|").split("|")
        ]

        table_rows.append(cells)

    # One header row and exactly five data rows.
    if len(table_rows) != 6:
        return False, (
            "Comparison table: Expected one header "
            f"and five data rows, but found {len(table_rows)} rows."
        )

    header = table_rows[0]
    data_rows = table_rows[1:]

    if len(header) < 2 or any(not cell for cell in header):
        return False, "Comparison table contains an invalid header."

    for index, row in enumerate(data_rows, start=1):
        if len(row) != len(header):
            return False, (
                f"Comparison dimension {index} has an "
                "incorrect number of columns."
            )

        if any(not cell for cell in row):
            return False, (
                f"Comparison dimension {index} "
                "contains an empty cell."
            )

    return True, (
        "Comparison table: Exactly five complete "
        "comparison dimensions found."
    )


def display_validation_results(
    results: list[tuple[bool, str]] | tuple[bool, str],
) -> bool:
    """Display validation results and return overall status."""

    print("\nOUTPUT VALIDATION RESULTS")
    print("=" * 50)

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