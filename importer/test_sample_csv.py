from pathlib import Path

from importer.hierarchy import build_hierarchy
from importer.parser import parse_csv
from importer.validation import (
    build_employee_lookups,
    validate_identity,
)


def test_sample_csv_hierarchy():
    csv_path = Path("sample_data/hris_sample.csv")

    employees = parse_csv(csv_path.read_bytes())

    valid_employees, identity_errors = validate_identity(employees)

    employees_by_id, employees_by_email = build_employee_lookups(
        valid_employees
    )

    hierarchy = build_hierarchy(
        valid_employees,
        employees_by_id,
        employees_by_email,
    )

    print("\n--- SAMPLE CSV ANALYSIS ---")
    print("Source rows:", len(employees))
    print("Accepted employees:", len(valid_employees))
    print("Identity errors:", len(identity_errors))
    print("Manager errors:", len(hierarchy.errors))

    print("\nRoots:")
    for employee in hierarchy.roots:
        print(f"  {employee.employee_name} ({employee.employee_id})")

    print("\nManager direct reports:")
    for manager_id, reports in hierarchy.direct_reports.items():
        manager = employees_by_id[manager_id]
        print(
            f"  {manager.employee_name}: "
            f"{len(reports)} direct reports"
        )

    print("\nManager errors:")
    for error in hierarchy.errors:
        print(
            f"  Row {error.source_row}: "
            f"{error.employee_id} - {error.message}"
        )

    assert len(employees) == 25
    assert len(valid_employees) == 25
    assert len(identity_errors) == 0
    assert len(hierarchy.errors) == 2
    assert len(hierarchy.roots) == 1