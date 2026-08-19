from dataclasses import dataclass

from .hierarchy import build_hierarchy, find_cycles
from .parser import Employee, parse_csv
from .validation import (
    ValidationError,
    build_employee_lookups,
    validate_identity,
)


@dataclass
class ManagerSummary:
    employee: Employee
    direct_reports: list[Employee]

    @property
    def direct_report_count(self) -> int:
        return len(self.direct_reports)


@dataclass
class ReportingCycle:
    employees: list[Employee]


@dataclass
class EmployeeNode:
    """
    A recursive representation of an employee and their
    direct reports.

    Used by the frontend to render the organizational hierarchy.
    """

    employee: Employee
    direct_reports: list["EmployeeNode"]

    @property
    def direct_report_count(self) -> int:
        return len(self.direct_reports)


@dataclass
class AnalysisResult:
    total_source_rows: int
    accepted_employees: list[Employee]
    identity_errors: list[ValidationError]
    manager_errors: list[ValidationError]
    roots: list[Employee]
    managers: list[ManagerSummary]
    cycles: list[ReportingCycle]
    hierarchy_tree: list[EmployeeNode]
    total_errors: int

    @property
    def cycle_members(self) -> list[Employee]:
        return [
            employee
            for cycle in self.cycles
            for employee in cycle.employees
        ]


def build_employee_tree(
    employee: Employee,
    direct_reports: dict[str, list[Employee]],
    cycle_members: set[str],
) -> EmployeeNode:
    """
    Recursively build an EmployeeNode tree.

    Employees that participate in reporting cycles are excluded
    from the normal organizational hierarchy. This prevents a
    cycle from causing infinite recursion.
    """

    children = []

    for child in direct_reports.get(employee.employee_id, []):
        if child.employee_id in cycle_members:
            continue

        children.append(
            build_employee_tree(
                child,
                direct_reports,
                cycle_members,
            )
        )

    return EmployeeNode(
        employee=employee,
        direct_reports=children,
    )


def analyze_hris_csv(file_content: bytes) -> AnalysisResult:
    """
    Parse and analyze an HRIS CSV.

    No employee or relationship data is written to a database.
    """

    employees = parse_csv(file_content)

    valid_employees, identity_errors = validate_identity(
        employees
    )

    employees_by_id, employees_by_email = build_employee_lookups(
        valid_employees
    )

    hierarchy = build_hierarchy(
        valid_employees,
        employees_by_id,
        employees_by_email,
    )

    cycle_id_groups = find_cycles(
        hierarchy.relationships
    )

    # IDs of employees that actually participate in cycles.
    cycle_member_ids = {
        employee_id
        for cycle_ids in cycle_id_groups
        for employee_id in cycle_ids
    }

    managers = [
        ManagerSummary(
            employee=employees_by_id[manager_id],
            direct_reports=reports,
        )
        for manager_id, reports in hierarchy.direct_reports.items()
    ]

    cycles = [
        ReportingCycle(
            employees=[
                employees_by_id[employee_id]
                for employee_id in cycle_ids
            ]
        )
        for cycle_ids in cycle_id_groups
    ]

    # Build a recursive tree starting from every root.
    #
    # Cycle members are excluded from this tree because they
    # cannot form part of a valid tree hierarchy.
    hierarchy_tree = [
        build_employee_tree(
            root,
            hierarchy.direct_reports,
            cycle_member_ids,
        )
        for root in hierarchy.roots
    ]

    return AnalysisResult(
        total_source_rows=len(employees),
        accepted_employees=valid_employees,
        identity_errors=identity_errors,
        manager_errors=hierarchy.errors,
        roots=hierarchy.roots,
        managers=managers,
        cycles=cycles,
        hierarchy_tree=hierarchy_tree,
        total_errors=(
            len(identity_errors)
            + len(hierarchy.errors)
        ),
    )