"""MIND-DM: Timestamp Normalization Module.

Provides robust temporal parsing, precision classification, and timezone
standardization across diverse clinical sources without inventing missing clock times.
"""

from datetime import date, datetime, timezone
import re
from typing import Any, Dict, Optional, Tuple

from mind_dm.data_engineering.canonical_schemas import TimestampPrecision


class TimestampNormalizer:
    """Standardizes heterogeneous clinical date/time representations."""

    def __init__(self, default_timezone: str = "UNKNOWN") -> None:
        self.default_timezone = default_timezone

    def normalize(
        self,
        raw_val: Any,
        expected_timezone: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Normalize raw timestamp input into structured canonical temporal record.
        
        Returns:
            Dict containing:
                - original_value: str
                - normalized_datetime: Optional[datetime]
                - precision: TimestampPrecision
                - timezone_info: str
                - status: str (SUCCESS, UNVERIFIED_TIMEZONE, INVALID)
        """
        tz = expected_timezone or self.default_timezone
        if raw_val is None or (isinstance(raw_val, str) and not raw_val.strip()):
            return {
                "original_value": str(raw_val),
                "normalized_datetime": None,
                "precision": TimestampPrecision.UNKNOWN,
                "timezone_info": tz,
                "status": "MISSING_TIMESTAMP",
            }

        # 1. Native Python datetime
        if isinstance(raw_val, datetime):
            return {
                "original_value": raw_val.isoformat(),
                "normalized_datetime": raw_val,
                "precision": TimestampPrecision.MINUTE_ONLY if raw_val.second == 0 and raw_val.microsecond == 0 else TimestampPrecision.EXACT_TIMESTAMP,
                "timezone_info": tz if raw_val.tzinfo is None else str(raw_val.tzinfo),
                "status": "SUCCESS",
            }

        # 2. Native Python date (Date-only)
        if isinstance(raw_val, date) and not isinstance(raw_val, datetime):
            return {
                "original_value": raw_val.isoformat(),
                "normalized_datetime": datetime(raw_val.year, raw_val.month, raw_val.day),
                "precision": TimestampPrecision.DATE_ONLY,
                "timezone_info": tz,
                "status": "SUCCESS_DATE_ONLY",
            }

        # 3. String Parsing
        raw_str = str(raw_val).strip()

        # Check for Unix epoch (integer/float string > 1e8)
        if re.match(r"^\d{9,10}(\.\d+)?$", raw_str):
            try:
                epoch_sec = float(raw_str)
                dt = datetime.fromtimestamp(epoch_sec, tz=timezone.utc)
                return {
                    "original_value": raw_str,
                    "normalized_datetime": dt,
                    "precision": TimestampPrecision.EXACT_TIMESTAMP,
                    "timezone_info": "UTC",
                    "status": "SUCCESS",
                }
            except (ValueError, OverflowError):
                pass

        # Check for ISO format with replacement of '/'
        iso_candidate = raw_str.replace("/", "-")
        try:
            dt = datetime.fromisoformat(iso_candidate)
            prec = TimestampPrecision.MINUTE_ONLY if dt.second == 0 and dt.microsecond == 0 else TimestampPrecision.EXACT_TIMESTAMP
            return {
                "original_value": raw_str,
                "normalized_datetime": dt,
                "precision": prec,
                "timezone_info": tz if dt.tzinfo is None else str(dt.tzinfo),
                "status": "SUCCESS",
            }
        except ValueError:
            pass

        # Check for Date-only string (YYYY-MM-DD)
        if re.match(r"^\d{4}-\d{2}-\d{2}$", iso_candidate):
            try:
                y, m, d = map(int, iso_candidate.split("-"))
                dt = datetime(y, m, d)
                return {
                    "original_value": raw_str,
                    "normalized_datetime": dt,
                    "precision": TimestampPrecision.DATE_ONLY,
                    "timezone_info": tz,
                    "status": "SUCCESS_DATE_ONLY",
                }
            except ValueError:
                pass

        # Check for Year-only string (YYYY)
        if re.match(r"^\d{4}$", raw_str):
            y = int(raw_str)
            if 1900 <= y <= 2100:
                return {
                    "original_value": raw_str,
                    "normalized_datetime": datetime(y, 1, 1),
                    "precision": TimestampPrecision.YEAR_ONLY,
                    "timezone_info": tz,
                    "status": "SUCCESS_YEAR_ONLY",
                }

        # Unresolvable format
        return {
            "original_value": raw_str,
            "normalized_datetime": None,
            "precision": TimestampPrecision.UNKNOWN,
            "timezone_info": tz,
            "status": "INVALID_TIMESTAMP_FORMAT",
        }
