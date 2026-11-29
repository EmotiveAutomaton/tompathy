import pytest
from day_g14_coverage import joined_counts


def test_join_keeps_original_prefix_and_invalid_suffix_answers():
    original = {
        "firstOrdinal": 0,
        "nextOrdinal": 928,
        "valid": 928,
        "files": range(928),
    }
    suffix = {
        "firstOrdinal": 928,
        "nextOrdinal": 6600,
        "valid": 5600,
        "files": range(5672),
    }
    rec = {
        "job": "G14r",
        "rows": 6600,
        "prefixRows": 928,
        "suffixRows": 5672,
        "prefixValid": 928,
        "valid": 6528,
    }
    assert joined_counts(original, suffix, rec, rec) == rec
    with pytest.raises(ValueError, match="boundaries"):
        joined_counts(original, {**suffix, "firstOrdinal": 927}, rec, rec)
    with pytest.raises(ValueError, match="counts"):
        joined_counts(original, suffix, rec, {**rec, "valid": 6600})
