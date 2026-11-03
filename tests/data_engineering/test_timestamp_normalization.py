"""Unit tests for Timestamp Normalization module.

Verifies temporal parsing, precision classification, and timezone handling.
"""

from datetime import date, datetime, timezone
import pytest

from mind_dm.data_engineering.canonical_schemas import TimestampPrecision
from mind_dm.data_engineering.normalize_timestamps import TimestampNormalizer


class TestTimestampNormalizer:
    """Test suite for TimestampNormalizer."""

    @pytest.fixture
    def normalizer(self) -> TimestampNormalizer:
        return TimestampNormalizer(default_timezone="Asia/Shanghai")

    def test_native_datetime_minute_precision(self, normalizer: TimestampNormalizer):
        dt = datetime(2021, 7, 30, 16, 45, 0)
        res = normalizer.normalize(dt)
        assert res["status"] == "SUCCESS"
        assert res["normalized_datetime"] == dt
        assert res["precision"] == TimestampPrecision.MINUTE_ONLY
        assert res["timezone_info"] == "Asia/Shanghai"

    def test_native_datetime_exact_precision(self, normalizer: TimestampNormalizer):
        dt = datetime(2021, 7, 30, 16, 45, 23)
        res = normalizer.normalize(dt)
        assert res["status"] == "SUCCESS"
        assert res["precision"] == TimestampPrecision.EXACT_TIMESTAMP

    def test_native_date_only(self, normalizer: TimestampNormalizer):
        d = date(2021, 7, 30)
        res = normalizer.normalize(d)
        assert res["status"] == "SUCCESS_DATE_ONLY"
        assert res["normalized_datetime"] == datetime(2021, 7, 30, 0, 0, 0)
        assert res["precision"] == TimestampPrecision.DATE_ONLY

    def test_iso_string_parsing(self, normalizer: TimestampNormalizer):
        res = normalizer.normalize("2021-07-30 16:45:00")
        assert res["status"] == "SUCCESS"
        assert res["normalized_datetime"].year == 2021
        assert res["normalized_datetime"].minute == 45

    def test_epoch_timestamp(self, normalizer: TimestampNormalizer):
        epoch_str = "1627663500"  # 2021-07-30 16:45:00 UTC
        res = normalizer.normalize(epoch_str)
        assert res["status"] == "SUCCESS"
        assert res["timezone_info"] == "UTC"
        assert res["precision"] == TimestampPrecision.EXACT_TIMESTAMP

    def test_missing_or_empty_timestamp(self, normalizer: TimestampNormalizer):
        res_none = normalizer.normalize(None)
        assert res_none["status"] == "MISSING_TIMESTAMP"
        assert res_none["normalized_datetime"] is None
        assert res_none["precision"] == TimestampPrecision.UNKNOWN

        res_empty = normalizer.normalize("   ")
        assert res_empty["status"] == "MISSING_TIMESTAMP"
        assert res_empty["normalized_datetime"] is None

    def test_invalid_unresolvable_timestamp(self, normalizer: TimestampNormalizer):
        res = normalizer.normalize("not-a-valid-date-time-12345")
        assert res["status"] == "INVALID_TIMESTAMP_FORMAT"
        assert res["normalized_datetime"] is None
