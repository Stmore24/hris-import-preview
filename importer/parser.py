import csv
import io
from dataclasses import dataclass


REQUIRED_HEADERS = {
    "employee_id",
    "employee_name",
    "email",
    "manager_id",
    "manager_email",
    "department",
}


@dataclass
class Employee:
    employee_id: str
    employee_name: str
    email: str
    manager_id: str | None
    manager_email: str | None
    department: str
    source_row: int


def normalize_value(value: str | None) -> str:
    """Trim surrounding whitespace and return an empty string for missing values."""
    if value is None:
        return ""

    return value.strip()


def normalize_email(value: str | None) -> str:
    """Trim surrounding whitespace and lowercase an email address."""
    return normalize_value(value).lower()


def parse_csv(file_content: bytes) -> list[Employee]:
    """
    Parse an HRIS CSV into Employee objects.

    Supports UTF-8 files with or without a BOM.
    """

    if not file_content.strip():
        raise ValueError("The uploaded CSV file is empty.")

    try:
        text = file_content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(
            "The uploaded file is not a valid UTF-8 CSV."
        ) from exc

    reader = csv.DictReader(io.StringIO(text))

    if reader.fieldnames is None:
        raise ValueError(
            "The uploaded CSV does not contain a header row."
        )

    headers = {
        header.strip()
        for header in reader.fieldnames
        if header is not None
    }

    missing_headers = REQUIRED_HEADERS - headers

    if missing_headers:
        missing = ", ".join(sorted(missing_headers))

        raise ValueError(
            f"The CSV is missing required column(s): {missing}"
        )

    # Detect duplicate column names after trimming.
    normalized_headers = [
        header.strip()
        for header in reader.fieldnames
        if header is not None
    ]

    duplicates = {
        header
        for header in normalized_headers
        if normalized_headers.count(header) > 1
    }

    if duplicates:
        duplicate_headers = ", ".join(sorted(duplicates))

        raise ValueError(
            f"The CSV contains duplicate column(s): "
            f"{duplicate_headers}"
        )

    employees = []

    for source_row, row in enumerate(reader, start=2):

        # csv.DictReader stores extra values under the None key.
        if None in row:
            raise ValueError(
                f"Malformed CSV at source row {source_row}: "
                "the row contains more values than the header."
            )

        # Missing values caused by too few columns appear as None.
        missing_values = [
            header
            for header in REQUIRED_HEADERS
            if header not in row
        ]

        if missing_values:
            missing = ", ".join(sorted(missing_values))

            raise ValueError(
                f"Malformed CSV at source row {source_row}: "
                f"missing column value(s): {missing}"
            )

        employee = Employee(
            employee_id=normalize_value(
                row.get("employee_id")
            ),
            employee_name=normalize_value(
                row.get("employee_name")
            ),
            email=normalize_email(
                row.get("email")
            ),
            manager_id=normalize_value(
                row.get("manager_id")
            ) or None,
            manager_email=normalize_email(
                row.get("manager_email")
            ) or None,
            department=normalize_value(
                row.get("department")
            ),
            source_row=source_row,
        )

        employees.append(employee)

    return employees