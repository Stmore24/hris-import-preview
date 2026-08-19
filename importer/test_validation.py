from importer.parser import Employee
from importer.validation import (
    build_employee_lookups,
    validate_identity,
)


def test_duplicate_employee_id_invalidates_all_matching_rows():
    employees = [
        Employee(
            employee_id="E001",
            employee_name="Alice",
            email="alice@example.com",
            manager_id=None,
            manager_email=None,
            department="Engineering",
            source_row=2,
        ),
        Employee(
            employee_id="E001",
            employee_name="Bob",
            email="bob@example.com",
            manager_id=None,
            manager_email=None,
            department="Engineering",
            source_row=3,
        ),
        Employee(
            employee_id="E002",
            employee_name="Charlie",
            email="charlie@example.com",
            manager_id=None,
            manager_email=None,
            department="Product",
            source_row=4,
        ),
    ]

    valid_employees, errors = validate_identity(employees)

    assert len(valid_employees) == 1
    assert valid_employees[0].employee_id == "E002"

    assert len(errors) == 2
    assert {error.source_row for error in errors} == {2, 3}


def test_duplicate_email_invalidates_all_matching_rows():
    employees = [
        Employee(
            employee_id="E001",
            employee_name="Alice",
            email="same@example.com",
            manager_id=None,
            manager_email=None,
            department="Engineering",
            source_row=2,
        ),
        Employee(
            employee_id="E002",
            employee_name="Bob",
            email="same@example.com",
            manager_id=None,
            manager_email=None,
            department="Product",
            source_row=3,
        ),
    ]

    valid_employees, errors = validate_identity(employees)

    assert len(valid_employees) == 0
    assert len(errors) == 2


def test_missing_employee_id_and_email_are_invalid():
    employees = [
        Employee(
            employee_id="",
            employee_name="Alice",
            email="",
            manager_id=None,
            manager_email=None,
            department="Engineering",
            source_row=2,
        ),
    ]

    valid_employees, errors = validate_identity(employees)

    assert len(valid_employees) == 0
    assert len(errors) == 2

def test_employee_lookups_are_built():
    employees = [
        Employee(
            employee_id="E001",
            employee_name="Alice",
            email="alice@example.com",
            manager_id=None,
            manager_email=None,
            department="Engineering",
            source_row=2,
        ),
        Employee(
            employee_id="E002",
            employee_name="Bob",
            email="bob@example.com",
            manager_id="E001",
            manager_email=None,
            department="Engineering",
            source_row=3,
        ),
    ]

    valid_employees, errors = validate_identity(employees)

    employees_by_id, employees_by_email = build_employee_lookups(
        valid_employees
    )

    assert errors == []

    assert employees_by_id["E001"].employee_name == "Alice"
    assert employees_by_email["bob@example.com"].employee_id == "E002"