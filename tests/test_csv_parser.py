import pytest
from app.utils.csv_parser import parse_csv_content


def test_parse_valid_csv():
    csv = (
        "title,amount,category,description,date\n"
        "Lunch,150,Food,Office lunch,2024-03-01\n"
        "Bus,30,Transport,,2024-03-02\n"
    )
    records, errors = parse_csv_content(csv.encode())
    assert len(records) == 2
    assert len(errors) == 0
    assert records[0]["title"] == "Lunch"
    assert records[0]["amount"] == 150.0
    assert records[0]["category"] == "Food"


def test_parse_csv_missing_amount():
    csv = "title,amount\nTest,\n"
    records, errors = parse_csv_content(csv.encode())
    assert len(records) == 0
    assert len(errors) == 1


def test_parse_csv_negative_amount():
    csv = "title,amount\nTest,-100\n"
    records, errors = parse_csv_content(csv.encode())
    assert len(records) == 0
    assert len(errors) == 1


def test_parse_csv_missing_title():
    csv = "title,amount\n,200\n"
    records, errors = parse_csv_content(csv.encode())
    assert len(records) == 0
    assert len(errors) == 1


def test_parse_csv_invalid_category_defaults_to_other():
    csv = "title,amount,category\nTest,100,InvalidCat\n"
    records, errors = parse_csv_content(csv.encode())
    assert len(records) == 1
    assert records[0]["category"] == "Other"


def test_parse_csv_missing_headers():
    csv = "name,cost\nTest,100\n"
    records, errors = parse_csv_content(csv.encode())
    assert len(records) == 0
    assert len(errors) > 0


def test_parse_csv_empty_file():
    records, errors = parse_csv_content(b"")
    assert len(records) == 0


def test_parse_csv_mixed_valid_invalid():
    csv = (
        "title,amount,category\n"
        "Valid,100,Food\n"
        ",abc,Food\n"
        "Another,200,Transport\n"
    )
    records, errors = parse_csv_content(csv.encode())
    assert len(records) == 2
    assert len(errors) == 1


def test_parse_csv_date_formats():
    csv = (
        "title,amount,date\n"
        "Item1,100,2024-01-15\n"
        "Item2,200,15/01/2024\n"
        "Item3,300,01/15/2024\n"
    )
    records, errors = parse_csv_content(csv.encode())
    assert len(records) == 3
    assert len(errors) == 0
