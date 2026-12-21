from pathlib import Path
import pytest
from p04_stream_claims import parse_validclaims


def test_parse_valid_claims_filters_correctly(tmp_path: Path):
    # 1. Arrange: create a temporary test file
    sample_file = tmp_path / "claims.txt"
    sample_file.write_text(
        "\n".join([
            "CLM-101,pending,250.00",
            "CLM-102,blocked,500.00",     # should be skipped (ignored status)
            "ERR-999,pending,100.00",     # should be skipped (ERR- prefix)
            "CLM-103,pending,INVALID",    # should be skipped (ValueError)
            "",                           # should be skipped (blank line)
            "CLM-104,approved,99.5",      # valid
        ]),
        encoding="utf-8",
    )

    # 2. Act: run your function
    result = parse_validclaims(sample_file, {"blocked", "inactive"})

    # 3. Assert: verify the exact output
    assert len(result) == 2
    assert result["CLM-101"]["amount"] == 250.0
    assert result["CLM-104"]["status"] == "approved"
    assert "CLM-102" not in result
    assert "ERR-999" not in result
    assert "CLM-103" not in result


def test_missing_file_raises_error(tmp_path: Path):
    missing_file = tmp_path / "does_not_exist.txt"

    with pytest.raises(FileNotFoundError):
        parse_validclaims(missing_file, {"blocked"})