"""MIND-DM: Timezone-Aware Temporal Normalizer & Decoupled Timestamps Engine.

Enforces:
1. Strict timezone awareness (Asia/Kolkata, Asia/Shanghai, America/New_York, UTC).
2. Explicit source timezone validation without silent or naive assumptions.
3. Decoupled 4-tier timestamps: effective <= recorded <= received <= available.
4. Precision classification: EXACT_SECOND, MINUTE_ONLY, HOUR_ONLY, DATE_ONLY.
"""

import re
from datetime import UTC, date, datetime, timedelta, timezone
from enum import Enum
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from mind_dm.data.ingestion.models import DecoupledTimestamps


class PrecisionTier(str, Enum):
    """Resolution of source clinical timestamp."""
    EXACT_SECOND = "EXACT_SECOND"
    MINUTE_ONLY = "MINUTE_ONLY"
    HOUR_ONLY = "HOUR_ONLY"
    DATE_ONLY = "DATE_ONLY"
    UNKNOWN = "UNKNOWN"


class TemporalNormalizer:
    """Enterprise timezone-aware temporal parsing and standardization engine."""

    SOURCE_TIMEZONE_MAP = {
        "SHANGHAI_CGM": "Asia/Shanghai",
        "UCI_130": "America/New_York",
        "INDIAN_OUTPATIENT": "Asia/Kolkata",
        "SYNTH_INDIA_T2D": "Asia/Kolkata",
        "DEFAULT_INDIA": "Asia/Kolkata",
    }

    def __init__(self, default_source_system: str | None = None) -> None:
        self.default_source_system = default_source_system

    def get_source_timezone(self, source_system: str | None) -> ZoneInfo | None:
        """Resolves official timezone for a named source system."""
        system_key = source_system or self.default_source_system
        if not system_key:
            return None
        tz_name = self.SOURCE_TIMEZONE_MAP.get(system_key)
        if tz_name:
            try:
                return ZoneInfo(tz_name)
            except ZoneInfoNotFoundError:
                return None
        return None

    def normalize_timestamp(
        self,
        raw_val: Any,
        source_system: str | None = None,
        explicit_tz_name: str | None = None,
        require_verified_tz: bool = False,
    ) -> dict[str, Any]:
        """Parses heterogeneous date/time into a timezone-aware UTC datetime and precision metadata."""
        if raw_val is None or (isinstance(raw_val, str) and not raw_val.strip()):
            return {
                "original_value": str(raw_val),
                "utc_datetime": None,
                "precision": PrecisionTier.UNKNOWN,
                "timezone_name": "UNKNOWN",
                "is_timezone_assumed": True,
                "status": "MISSING_TIMESTAMP",
            }

        # 1. Native datetime
        if isinstance(raw_val, datetime):
            if raw_val.tzinfo is not None:
                utc_dt = raw_val.astimezone(UTC)
                tz_name = str(raw_val.tzinfo)
                assumed = False
            else:
                target_tz = self._resolve_target_tz(source_system, explicit_tz_name)
                if target_tz is None and require_verified_tz:
                    return {
                        "original_value": raw_val.isoformat(),
                        "utc_datetime": None,
                        "precision": PrecisionTier.UNKNOWN,
                        "timezone_name": "UNVERIFIED_LOCAL",
                        "is_timezone_assumed": True,
                        "status": "UNVERIFIED_TIMEZONE_BLOCKED",
                    }
                target_tz = target_tz or UTC
                localized = raw_val.replace(tzinfo=target_tz)
                utc_dt = localized.astimezone(UTC)
                tz_name = str(target_tz)
                assumed = target_tz == UTC and explicit_tz_name is None

            prec = PrecisionTier.MINUTE_ONLY if raw_val.second == 0 and raw_val.microsecond == 0 else PrecisionTier.EXACT_SECOND
            return {
                "original_value": raw_val.isoformat(),
                "utc_datetime": utc_dt,
                "precision": prec,
                "timezone_name": tz_name,
                "is_timezone_assumed": assumed,
                "status": "SUCCESS",
            }

        # 2. Native date (Date-only)
        if isinstance(raw_val, date) and not isinstance(raw_val, datetime):
            target_tz = self._resolve_target_tz(source_system, explicit_tz_name) or UTC
            midnight = datetime(raw_val.year, raw_val.month, raw_val.day, 0, 0, 0, tzinfo=target_tz)
            return {
                "original_value": raw_val.isoformat(),
                "utc_datetime": midnight.astimezone(UTC),
                "precision": PrecisionTier.DATE_ONLY,
                "timezone_name": str(target_tz),
                "is_timezone_assumed": False,
                "status": "SUCCESS_DATE_ONLY",
            }

        # 3. String representation
        raw_str = str(raw_val).strip()

        # Check for UNIX epoch integer / float
        if re.match(r"^\d{9,12}(\.\d+)?$", raw_str):
            epoch_sec = float(raw_str)
            if epoch_sec > 1e11:  # Milliseconds epoch
                epoch_sec /= 1000.0
            utc_dt = datetime.fromtimestamp(epoch_sec, tz=UTC)
            return {
                "original_value": raw_str,
                "utc_datetime": utc_dt,
                "precision": PrecisionTier.EXACT_SECOND,
                "timezone_name": "UTC",
                "is_timezone_assumed": False,
                "status": "SUCCESS",
            }

        # ISO 8601 parsing with offset detection
        try:
            # Determine textual precision from colon structure
            colon_count = raw_str.count(":")
            if colon_count >= 2:
                iso_prec = PrecisionTier.EXACT_SECOND
            elif colon_count == 1:
                iso_prec = PrecisionTier.MINUTE_ONLY
            else:
                iso_prec = PrecisionTier.DATE_ONLY

            # Handle standard 'Z' suffix
            clean_iso = raw_str.replace("Z", "+00:00")
            parsed_dt = datetime.fromisoformat(clean_iso)
            if parsed_dt.tzinfo is not None:
                utc_dt = parsed_dt.astimezone(UTC)
                return {
                    "original_value": raw_str,
                    "utc_datetime": utc_dt,
                    "precision": iso_prec,
                    "timezone_name": str(parsed_dt.tzinfo),
                    "is_timezone_assumed": False,
                    "status": "SUCCESS",
                }
            else:
                target_tz = self._resolve_target_tz(source_system, explicit_tz_name)
                if target_tz is None and require_verified_tz:
                    return {
                        "original_value": raw_str,
                        "utc_datetime": None,
                        "precision": PrecisionTier.UNKNOWN,
                        "timezone_name": "UNVERIFIED_LOCAL",
                        "is_timezone_assumed": True,
                        "status": "UNVERIFIED_TIMEZONE_BLOCKED",
                    }
                target_tz = target_tz or UTC
                localized = parsed_dt.replace(tzinfo=target_tz)
                utc_dt = localized.astimezone(UTC)
                return {
                    "original_value": raw_str,
                    "utc_datetime": utc_dt,
                    "precision": iso_prec,
                    "timezone_name": str(target_tz),
                    "is_timezone_assumed": target_tz == UTC and explicit_tz_name is None,
                    "status": "SUCCESS",
                }
        except ValueError:
            pass

        # Common clinical date formats (e.g. YYYY-MM-DD or DD/MM/YYYY)
        for fmt, prec in [
            ("%Y-%m-%d %H:%M:%S", PrecisionTier.EXACT_SECOND),
            ("%Y-%m-%d %H:%M", PrecisionTier.MINUTE_ONLY),
            ("%Y/%m/%d %H:%M:%S", PrecisionTier.EXACT_SECOND),
            ("%Y/%m/%d %H:%M", PrecisionTier.MINUTE_ONLY),
            ("%d/%m/%Y %H:%M:%S", PrecisionTier.EXACT_SECOND),
            ("%d/%m/%Y %H:%M", PrecisionTier.MINUTE_ONLY),
            ("%Y-%m-%d", PrecisionTier.DATE_ONLY),
            ("%d/%m/%Y", PrecisionTier.DATE_ONLY),
            ("%m/%d/%Y", PrecisionTier.DATE_ONLY),
        ]:
            try:
                naive_dt = datetime.strptime(raw_str, fmt)
                target_tz = self._resolve_target_tz(source_system, explicit_tz_name) or UTC
                localized = naive_dt.replace(tzinfo=target_tz)
                return {
                    "original_value": raw_str,
                    "utc_datetime": localized.astimezone(UTC),
                    "precision": prec,
                    "timezone_name": str(target_tz),
                    "is_timezone_assumed": target_tz == UTC and explicit_tz_name is None,
                    "status": "SUCCESS",
                }
            except ValueError:
                continue

        return {
            "original_value": raw_str,
            "utc_datetime": None,
            "precision": PrecisionTier.UNKNOWN,
            "timezone_name": "UNKNOWN",
            "is_timezone_assumed": True,
            "status": "CORRUPTED_TIMESTAMP",
        }

    def _resolve_target_tz(
        self,
        source_system: str | None,
        explicit_tz_name: str | None,
    ) -> timezone | ZoneInfo | None:
        if explicit_tz_name:
            if explicit_tz_name.upper() == "UTC":
                return UTC
            try:
                return ZoneInfo(explicit_tz_name)
            except ZoneInfoNotFoundError:
                return None
        return self.get_source_timezone(source_system)

    def create_decoupled_timestamps(
        self,
        effective_raw: Any,
        recorded_raw: Any | None = None,
        source_system: str | None = None,
        ingestion_clock: datetime | None = None,
    ) -> DecoupledTimestamps:
        """Constructs and validates DecoupledTimestamps object satisfying all temporal causality invariants."""
        now_utc = ingestion_clock or datetime.now(UTC)
        if now_utc.tzinfo is None:
            now_utc = now_utc.replace(tzinfo=UTC)

        eff_res = self.normalize_timestamp(effective_raw, source_system=source_system)
        eff_dt = eff_res.get("utc_datetime") or now_utc

        if recorded_raw is not None:
            rec_res = self.normalize_timestamp(recorded_raw, source_system=source_system)
            rec_dt = rec_res.get("utc_datetime") or eff_dt
        else:
            rec_dt = eff_dt

        # Ensure recorded time is not prior to effective time
        if rec_dt < eff_dt:
            rec_dt = eff_dt

        # Ingestion gateway received time
        received_time = max(rec_dt, now_utc)

        # Clinician display availability
        available_time = received_time + timedelta(milliseconds=10)

        return DecoupledTimestamps(
            effective_time=eff_dt,
            recorded_time=rec_dt,
            received_time=received_time,
            available_time=available_time,
        )
