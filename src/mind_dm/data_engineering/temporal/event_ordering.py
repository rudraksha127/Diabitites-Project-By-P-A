"""MIND-DM: Temporal Event Ordering Module.

Enforces stable, auditable chronological sequencing across longitudinal clinical
and sensor event streams without inventing artificial temporal resolution.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class TemporalEventSorter:
    """Sorts clinical observations chronologically using stable deterministic tie-breaking."""

    @staticmethod
    def sort_canonical_events(
        events: List[Dict[str, Any]],
        time_key: str = "event_time",
        tie_breaker_key: str = "event_id",
    ) -> List[Dict[str, Any]]:
        """Sort event dictionaries chronologically.
        
        Args:
            events: List of event records.
            time_key: Primary timestamp key.
            tie_breaker_key: Stable secondary deterministic key (e.g. event_id).
            
        Returns:
            Chronologically ordered list of events.
        """
        if not events:
            return []

        def sort_key(item: Dict[str, Any]) -> Tuple[datetime, str]:
            raw_t = item.get(time_key)
            if isinstance(raw_t, datetime):
                dt = raw_t
            else:
                dt = pd.to_datetime(raw_t) if raw_t is not None else datetime.min
            tie = str(item.get(tie_breaker_key, ""))
            return dt, tie

        return sorted(events, key=sort_key)

    @staticmethod
    def sort_dataframe_events(
        df: pd.DataFrame,
        time_col: str = "event_time",
        tie_breaker_col: str = "event_id",
        patient_col: Optional[str] = "patient_key",
    ) -> pd.DataFrame:
        """Sort DataFrame chronologically while preserving all simultaneous events."""
        df_sorted = df.copy()
        sort_cols = [time_col]
        if patient_col and patient_col in df_sorted.columns:
            sort_cols = [patient_col, time_col]
        if tie_breaker_col in df_sorted.columns:
            sort_cols.append(tie_breaker_col)

        return df_sorted.sort_values(sort_cols, ascending=True).reset_index(drop=True)

    @staticmethod
    def identify_simultaneous_events(
        df: pd.DataFrame,
        time_col: str = "event_time",
        patient_col: Optional[str] = "patient_key",
    ) -> pd.DataFrame:
        """Identify groups of events occurring at the exact same timestamp."""
        group_cols = [time_col]
        if patient_col and patient_col in df.columns:
            group_cols = [patient_col, time_col]

        counts = df.groupby(group_cols).size()
        simultaneous_keys = counts[counts > 1].index

        if patient_col and patient_col in df.columns:
            mask = df.set_index(group_cols).index.isin(simultaneous_keys)
        else:
            mask = df[time_col].isin(simultaneous_keys)

        return df[mask].copy()
