from dataclasses import dataclass

from .parser import Employee
from .validation import ValidationError
from collections import defaultdict

@dataclass
class ManagerResolution:
    employee: Employee
    manager: Employee | None
    error: ValidationError | None

def resolve_manager(
    employee: Employee,
    employees_by_id: dict[str, Employee],
    employees_by_email: dict[str, Employee],
) -> ManagerResolution:

    manager_id = employee.manager_id
    manager_email = employee.manager_email

    # No manager information means this employee is a root.
    if not manager_id and not manager_email:
        return ManagerResolution(
            employee=employee,
            manager=None,
            error=None,
        )

    manager_by_id = None
    manager_by_email = None

    # Look up manager by employee ID if supplied.
    if manager_id:
        manager_by_id = employees_by_id.get(manager_id)

        if manager_by_id is None:
            return ManagerResolution(
                employee=employee,
                manager=None,
                error=ValidationError(
                    source_row=employee.source_row,
                    employee_id=employee.employee_id,
                    message=f"Manager ID '{manager_id}' could not be found.",
                ),
            )

    # Look up manager by email if supplied.
    if manager_email:
        manager_by_email = employees_by_email.get(manager_email)

        if manager_by_email is None:
            return ManagerResolution(
                employee=employee,
                manager=None,
                error=ValidationError(
                    source_row=employee.source_row,
                    employee_id=employee.employee_id,
                    message=f"Manager email '{manager_email}' could not be found.",
                ),
            )

    # Both references were supplied.
    if manager_by_id and manager_by_email:
        if manager_by_id.employee_id != manager_by_email.employee_id:
            return ManagerResolution(
                employee=employee,
                manager=None,
                error=ValidationError(
                    source_row=employee.source_row,
                    employee_id=employee.employee_id,
                    message=(
                        "Manager ID and manager email refer to "
                        "different employees."
                    ),
                ),
            )

    manager = manager_by_id or manager_by_email

    # An employee cannot manage themselves.
    if manager.employee_id == employee.employee_id:
        return ManagerResolution(
            employee=employee,
            manager=None,
            error=ValidationError(
                source_row=employee.source_row,
                employee_id=employee.employee_id,
                message="Employee cannot be their own manager.",
            ),
        )

    return ManagerResolution(
        employee=employee,
        manager=manager,
        error=None,
    )

@dataclass
class HierarchyResult:
    relationships: dict[str, str]
    roots: list[Employee]
    direct_reports: dict[str, list[Employee]]
    errors: list[ValidationError]

def build_hierarchy(
    employees: list[Employee],
    employees_by_id: dict[str, Employee],
    employees_by_email: dict[str, Employee],
) -> HierarchyResult:

    relationships: dict[str, str] = {}
    roots: list[Employee] = []
    direct_reports: dict[str, list[Employee]] = defaultdict(list)
    errors: list[ValidationError] = []

    for employee in employees:
        result = resolve_manager(
            employee,
            employees_by_id,
            employees_by_email,
        )

        if result.error:
            errors.append(result.error)
            continue

        if result.manager is None:
            roots.append(employee)
            continue

        relationships[employee.employee_id] = result.manager.employee_id

        direct_reports[result.manager.employee_id].append(employee)

    return HierarchyResult(
        relationships=relationships,
        roots=roots,
        direct_reports=dict(direct_reports),
        errors=errors,
    )

def find_cycles(
    relationships: dict[str, str],
) -> list[list[str]]:
    """
    Find reporting cycles and return each cycle as an ordered list.

    Example:

        A -> B
        B -> C
        C -> A

    returns:

        [["A", "B", "C"]]

    Employees that merely report into a cycle are not included.
    """

    cycles: list[list[str]] = []
    recorded_cycles: set[frozenset[str]] = set()

    for employee_id in relationships:
        current_path: list[str] = []
        positions: dict[str, int] = {}

        current = employee_id

        while current in relationships:

            if current in positions:
                cycle_start = positions[current]

                cycle = current_path[cycle_start:]

                cycle_key = frozenset(cycle)

                if cycle_key not in recorded_cycles:
                    cycles.append(cycle)
                    recorded_cycles.add(cycle_key)

                break

            positions[current] = len(current_path)
            current_path.append(current)

            current = relationships[current]

    return cycles


def find_cycle_members(
    relationships: dict[str, str],
) -> set[str]:
    """
    Return the employee IDs that participate in reporting cycles.

    This function is kept for compatibility with existing code/tests.
    """

    cycle_members: set[str] = set()

    for cycle in find_cycles(relationships):
        cycle_members.update(cycle)

    return cycle_members