from importer.parser import Employee
from importer.validation import build_employee_lookups
from .hierarchy import (
    build_hierarchy,
    find_cycle_members,
    find_cycles,
    resolve_manager,
)

def make_employee(
    employee_id,
    name,
    email,
    manager_id=None,
    manager_email=None,
    row=2,
):
    return Employee(
        employee_id=employee_id,
        employee_name=name,
        email=email,
        manager_id=manager_id,
        manager_email=manager_email,
        department="Engineering",
        source_row=row,
    )


def get_lookups(employees):
    return build_employee_lookups(employees)


def test_manager_can_be_resolved_by_id():
    manager = make_employee(
        "E001",
        "Alice",
        "alice@example.com",
    )

    employee = make_employee(
        "E002",
        "Bob",
        "bob@example.com",
        manager_id="E001",
        row=3,
    )

    employees_by_id, employees_by_email = get_lookups(
        [manager, employee]
    )

    result = resolve_manager(
        employee,
        employees_by_id,
        employees_by_email,
    )

    assert result.manager.employee_id == "E001"
    assert result.error is None


def test_manager_can_be_resolved_by_email():
    manager = make_employee(
        "E001",
        "Alice",
        "alice@example.com",
    )

    employee = make_employee(
        "E002",
        "Bob",
        "bob@example.com",
        manager_email="alice@example.com",
        row=3,
    )

    employees_by_id, employees_by_email = get_lookups(
        [manager, employee]
    )

    result = resolve_manager(
        employee,
        employees_by_id,
        employees_by_email,
    )

    assert result.manager.employee_id == "E001"
    assert result.error is None


def test_employee_with_no_manager_is_root():
    employee = make_employee(
        "E001",
        "Alice",
        "alice@example.com",
    )

    employees_by_id, employees_by_email = get_lookups(
        [employee]
    )

    result = resolve_manager(
        employee,
        employees_by_id,
        employees_by_email,
    )

    assert result.manager is None
    assert result.error is None


def test_missing_manager_creates_error():
    employee = make_employee(
        "E001",
        "Alice",
        "alice@example.com",
        manager_id="DOES-NOT-EXIST",
    )

    employees_by_id, employees_by_email = get_lookups(
        [employee]
    )

    result = resolve_manager(
        employee,
        employees_by_id,
        employees_by_email,
    )

    assert result.manager is None
    assert result.error is not None
    assert "could not be found" in result.error.message


def test_conflicting_manager_references_create_error():
    manager_one = make_employee(
        "E001",
        "Alice",
        "alice@example.com",
    )

    manager_two = make_employee(
        "E002",
        "Bob",
        "bob@example.com",
    )

    employee = make_employee(
        "E003",
        "Charlie",
        "charlie@example.com",
        manager_id="E001",
        manager_email="bob@example.com",
        row=4,
    )

    employees_by_id, employees_by_email = get_lookups(
        [manager_one, manager_two, employee]
    )

    result = resolve_manager(
        employee,
        employees_by_id,
        employees_by_email,
    )

    assert result.manager is None
    assert result.error is not None
    assert "different employees" in result.error.message


def test_employee_cannot_manage_themselves():
    employee = make_employee(
        "E001",
        "Alice",
        "alice@example.com",
        manager_id="E001",
    )

    employees_by_id, employees_by_email = get_lookups(
        [employee]
    )

    result = resolve_manager(
        employee,
        employees_by_id,
        employees_by_email,
    )

    assert result.manager is None
    assert result.error is not None
    assert "own manager" in result.error.message

def test_hierarchy_builds_relationships_and_direct_reports():
    alice = make_employee(
        "E001",
        "Alice",
        "alice@example.com",
    )

    bob = make_employee(
        "E002",
        "Bob",
        "bob@example.com",
        manager_id="E001",
        row=3,
    )

    charlie = make_employee(
        "E003",
        "Charlie",
        "charlie@example.com",
        manager_id="E001",
        row=4,
    )

    employees = [alice, bob, charlie]

    employees_by_id, employees_by_email = get_lookups(employees)

    result = build_hierarchy(
        employees,
        employees_by_id,
        employees_by_email,
    )

    assert result.errors == []

    assert len(result.roots) == 1
    assert result.roots[0].employee_id == "E001"

    assert result.relationships == {
        "E002": "E001",
        "E003": "E001",
    }

    assert len(result.direct_reports["E001"]) == 2

def test_find_cycle_members():
    relationships = {
        "A": "B",
        "B": "C",
        "C": "B",
    }

    cycle_members = find_cycle_members(relationships)

    assert cycle_members == {"B", "C"}

def test_employee_reporting_into_cycle_is_not_cyclic():
    relationships = {
        "A": "B",
        "B": "C",
        "C": "B",
    }

    cycle_members = find_cycle_members(relationships)

    assert "A" not in cycle_members
    assert "B" in cycle_members
    assert "C" in cycle_members

def test_no_cycle():
    relationships = {
        "A": "B",
        "B": "C",
    }

    cycle_members = find_cycle_members(relationships)

    assert cycle_members == set()

def test_find_cycles_returns_ordered_cycle():
    relationships = {
        "A": "B",
        "B": "C",
        "C": "A",
    }

    cycles = find_cycles(relationships)

    assert cycles == [["A", "B", "C"]]