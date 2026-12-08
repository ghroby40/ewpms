from app.seed_projects import load_seed_projects

def test_seed_register_contains_25_executive_followups():
    records = load_seed_projects()
    assert len(records) == 25
    assert records[0]["name"] == "محطة معالجة كحك"
    assert records[-1]["name"] == "شبكة قصر الباسل"

def test_seed_records_preserve_notes_without_inventing_progress():
    records = load_seed_projects()
    assert all(record["name"].strip() for record in records)
    assert all("نسبة التنفيذ غير واردة في سجل المتابعة التنفيذي" in record["notes"] for record in records)
    assert all(record["actual_percent"] == 0 for record in records)

def test_seed_deadlines_are_iso_dates_or_blank():
    import re
    records = load_seed_projects()
    for record in records:
        date_value = record["target_date"]
        assert not date_value or re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_value)
