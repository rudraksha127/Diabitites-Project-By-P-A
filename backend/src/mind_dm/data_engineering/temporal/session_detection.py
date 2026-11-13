"""MIND-DM: Temporal Session & Monitoring Boundary Detection Module.

Segments continuous biosignals and episodic encounters into distinct, auditable
monitoring sessions without merging discontinuous periods or discarding boundary records.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class SessionDetector:
    """Identifies and annotates continuous monitoring sessions and episode boundaries."""

    @staticmethod
    def detect_cgm_sessions(
        df: pd.DataFrame,
        patient_col: str = "patient_key",
        time_col: str = "event_time",
        gap_threshold_hours: float = 24.0,
        max_session_days: float = 14.0,
    ) -> pd.DataFrame:
        """Detect and annotate continuous CGM monitoring sessions for each patient.
        
        Rules:
            1. An elapsed gap > gap_threshold_hours starts a new session.
            2. Continuous wear exceeding max_session_days starts a new sensor session.
            3. Each session receives a unique session_id.
            
        Returns:
            DataFrame with 'session_id' and 'session_step_idx' columns added.
        """
        df_out = df.sort_values([patient_col, time_col]).reset_index(drop=True).copy()
        n = len(df_out)
        session_ids: List[str] = []
        step_indices: List[int] = []

        current_pat: Optional[str] = None
        current_sess_idx = 0
        current_sess_start: Optional[pd.Timestamp] = None
        prev_t: Optional[pd.Timestamp] = None
        curr_step = 0

        for i in range(n):
            pat = df_out.loc[i, patient_col]
            t = pd.to_datetime(df_out.loc[i, time_col])

            if pat != current_pat:
                # New patient
                current_pat = pat
                current_sess_idx = 0
                current_sess_start = t
                prev_t = t
                curr_step = 0
            else:
                gap_hours = (t - prev_t).total_seconds() / 3600.0 if prev_t is not None else 0.0
                session_duration_days = (t - current_sess_start).total_seconds() / 86400.0 if current_sess_start is not None else 0.0

                if gap_hours >= gap_threshold_hours or session_duration_days >= max_session_days:
                    # New session triggered by prolonged gap or hardware lifespan
                    current_sess_idx += 1
                    current_sess_start = t
                    curr_step = 0
                else:
                    curr_step += 1

                prev_t = t

            sess_id = f"SESS-{current_pat}-{current_sess_idx:02d}"
            session_ids.append(sess_id)
            step_indices.append(curr_step)

        df_out["session_id"] = session_ids
        df_out["session_step_idx"] = step_indices
        return df_out

    @staticmethod
    def extract_session_metadata(
        df_with_sessions: pd.DataFrame,
        session_col: str = "session_id",
        patient_col: str = "patient_key",
        time_col: str = "event_time",
    ) -> List[Dict[str, Any]]:
        """Extract summary metadata for every identified monitoring session."""
        sessions = []
        for sess_id, grp in df_with_sessions.groupby(session_col, sort=False):
            t_start = pd.to_datetime(grp[time_col].iloc[0])
            t_end = pd.to_datetime(grp[time_col].iloc[-1])
            duration_hrs = (t_end - t_start).total_seconds() / 3600.0
            pat = grp[patient_col].iloc[0]

            sessions.append({
                "session_id": sess_id,
                "patient_key": pat,
                "session_start": t_start.isoformat(),
                "session_end": t_end.isoformat(),
                "duration_hours": round(duration_hrs, 2),
                "total_observations": len(grp),
            })
        return sessions
