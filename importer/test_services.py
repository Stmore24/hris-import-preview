from pathlib import Path

from importer.services import analyze_hris_csv


def test_analyze_sample_csv():
    csv_path = Path("sample_data/hris_sample.csv")

    result = analyze_hris_csv(csv_path.read_bytes())

    assert result.total_source_rows == 25

    assert len(result.accepted_employees) == 25

    assert len(result.identity_errors) == 0

    assert len(result.manager_errors) == 2

    assert len(result.roots) == 1
    assert result.roots[0].employee_id == "DIV-1001"

    assert {
        employee.employee_id
        for employee in result.cycle_members
    } == {
        "DIV-1701",
        "DIV-1702",
        "DIV-1703",
    }

def test_analyze_sample_csv_finds_manager_errors():
    csv_path = Path("sample_data/hris_sample.csv")

    result = analyze_hris_csv(csv_path.read_bytes())

    error_messages = [
        error.message
        for error in result.manager_errors
    ]

    assert any("DIV-9999" in message for message in error_messages)

    assert any(
        "different employees" in message
        for message in error_messages
    )

def test_manager_summaries_are_built():
    csv_path = Path("sample_data/hris_sample.csv")

    result = analyze_hris_csv(csv_path.read_bytes())

    manager_counts = {
        manager.employee.employee_id: manager.direct_report_count
        for manager in result.managers
    }

    assert manager_counts["DIV-1001"] == 4
    assert manager_counts["DIV-1110"] == 3
    assert manager_counts["DIV-1400"] == 3