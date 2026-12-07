import pandas as pd

def test_mixed_iso_timestamp_formats_parse():
    values = pd.Series(["2026-12-03T10:30", "2026-12-03T10:30:45"])
    parsed = pd.to_datetime(values, format="mixed", errors="coerce")
    assert parsed.notna().all()
    assert parsed.iloc[0].minute == 30
    assert parsed.iloc[1].second == 45
