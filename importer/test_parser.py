from pathlib import Path
from importer.parser import parse_csv
import pytest


def test_parse_sample_csv():
    csv_path = Path("sample_data/hris_sample.csv")
    file_content = csv_path.read_bytes()
    employees = parse_csv(file_content)
    assert len(employees) == 25


def test_values_are_normalized():
    csv_path = Path("sample_data/hris_sample.csv")
    file_content = csv_path.read_bytes()
    employees = parse_csv(file_content)
    hana = next(
        employee
        for employee in employees
        if employee.employee_id == "DIV-1113"
    )

    assert hana.employee_id == "DIV-1113"
    assert hana.email == "demo.hana.patel@diversio.com"
    assert hana.manager_id == "DIV-1110"
    assert hana.manager_email == "demo.sofia.chen@diversio.com"


def test_quoted_name_is_parsed_correctly():
    csv_path = Path("sample_data/hris_sample.csv")
    file_content = csv_path.read_bytes()
    employees = parse_csv(file_content)
    renee = next(
        employee
        for employee in employees
        if employee.employee_id == "DIV-1412"
    )
    assert renee.employee_name == "Alvarez, Renée"

def test_empty_csv_is_rejected():
    with pytest.raises(ValueError, match="file is empty"):
        parse_csv(b"")


def test_missing_required_header_is_rejected():
    csv_content = (
        b"employee_id,employee_name,email\n"
        b"E001,Alice,alice@example.com\n"
    )

    with pytest.raises(
        ValueError,
        match="missing required column",
    ):
        parse_csv(csv_content)


def test_invalid_utf8_is_rejected():
    invalid_utf8 = b"\xff\xfe\x00\x00"
    with pytest.raises(
        ValueError,
        match="valid UTF-8 CSV",
    ):
        parse_csv(invalid_utf8)


def test_extra_csv_values_are_rejected():
    csv_content = (
        b"employee_id,employee_name,email,manager_id,"
        b"manager_email,department\n"
        b"E001,Alice,alice@example.com,,,Engineering,EXTRA\n"
    )

    with pytest.raises(
        ValueError,
        match="more values than the header",
    ):
        parse_csv(csv_content)