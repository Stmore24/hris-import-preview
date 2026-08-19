from dataclasses import dataclass

from .parser import Employee


@dataclass
class ValidationError:
    source_row: int
    employee_id: str
    message: str


def validate_identity(
    employees: list[Employee],
) -> tuple[list[Employee], list[ValidationError]]:
    """
    Validate employee IDs and emails.

    A row is invalid if:
    - employee_id is blank
    - email is blank
    - employee_id is duplicated
    - email is duplicated

    Every row involved in a duplicate is considered invalid.
    """

    errors: list[ValidationError] = []

    employee_id_counts: dict[str, int] = {}
    email_counts: dict[str, int] = {}

    # First pass: count IDs and emails
    for employee in employees:
        if employee.employee_id:
            employee_id_counts[employee.employee_id] = (
                employee_id_counts.get(employee.employee_id, 0) + 1
            )

        if employee.email:
            email_counts[employee.email] = (
                email_counts.get(employee.email, 0) + 1
            )

    # Second pass: identify invalid rows
    invalid_rows: set[int] = set()

    for employee in employees:
        row_errors = []

        if not employee.employee_id:
            row_errors.append("Employee ID is required.")

        elif employee_id_counts[employee.employee_id] > 1:
            row_errors.append(
                f"Employee ID '{employee.employee_id}' is duplicated."
            )

        if not employee.email:
            row_errors.append("Email is required.")

        elif email_counts[employee.email] > 1:
            row_errors.append(
                f"Email '{employee.email}' is duplicated."
            )

        for message in row_errors:
            errors.append(
                ValidationError(
                    source_row=employee.source_row,
                    employee_id=employee.employee_id,
                    message=message,
                )
            )

        if row_errors:
            invalid_rows.add(employee.source_row)

    valid_employees = [
        employee
        for employee in employees
        if employee.source_row not in invalid_rows
    ]

    return valid_employees, errors

def build_employee_lookups(
    employees: list[Employee],
) -> tuple[dict[str, Employee], dict[str, Employee]]:
    """
    Build lookup dictionaries for valid employees.

    Returns:
        employees_by_id:
            Employee ID -> Employee

        employees_by_email:
            normalized email -> Employee
    """

    employees_by_id = {
        employee.employee_id: employee
        for employee in employees
    }

    employees_by_email = {
        employee.email: employee
        for employee in employees
    }

    return employees_by_id, employees_by_email