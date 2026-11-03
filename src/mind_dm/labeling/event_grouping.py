"""MIND-DM: Clinical Episode Grouping & Persistence Engine.

Identifies continuous episodes of hypoglycemia or hyperglycemia, grouping consecutive
abnormal observations and computing episode duration, extrema, and persistence.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd


class ClinicalEpisodeGrouper:
    """Groups consecutive anomalous measurements into clinically defined episodes."""

    @staticmethod
    def identify_episodes(
        timestamps: List[pd.Timestamp],
        values: np.ndarray,
        is_event_mask: np.ndarray,
        max_step_gap_minutes: float = 20.0,
    ) -> List[Dict[str, Any]]:
        """Identify contiguous episodes from boolean event mask.
        
        Args:
            timestamps: List of measurement timestamps.
            values: Array of glucose values.
            is_event_mask: Boolean array where True indicates threshold breach.
            max_step_gap_minutes: Maximum permitted time delta between consecutive readings within one episode.
            
        Returns:
            List of episode dictionaries with start, end, duration_min, reading_count, and extremum.
        """
        episodes: List[Dict[str, Any]] = []
        n = len(is_event_mask)
        in_episode = False
        start_idx = 0

        for i in range(n):
            if is_event_mask[i]:
                if not in_episode:
                    # Episode starts
                    in_episode = True
                    start_idx = i
                else:
                    # Check gap from previous reading
                    gap_min = (timestamps[i] - timestamps[i - 1]).total_seconds() / 60.0
                    if gap_min > max_step_gap_minutes:
                        # Gap too large: terminate previous episode and start a new one
                        ep_vals = values[start_idx:i]
                        episodes.append({
                            "start_time": timestamps[start_idx],
                            "end_time": timestamps[i - 1],
                            "duration_minutes": (timestamps[i - 1] - timestamps[start_idx]).total_seconds() / 60.0,
                            "reading_count": i - start_idx,
                            "min_glucose": float(np.min(ep_vals)),
                            "max_glucose": float(np.max(ep_vals)),
                        })
                        start_idx = i
            else:
                if in_episode:
                    # Episode ends
                    ep_vals = values[start_idx:i]
                    episodes.append({
                        "start_time": timestamps[start_idx],
                        "end_time": timestamps[i - 1],
                        "duration_minutes": (timestamps[i - 1] - timestamps[start_idx]).total_seconds() / 60.0,
                        "reading_count": i - start_idx,
                        "min_glucose": float(np.min(ep_vals)),
                        "max_glucose": float(np.max(ep_vals)),
                    })
                    in_episode = False

        if in_episode:
            ep_vals = values[start_idx:n]
            episodes.append({
                "start_time": timestamps[start_idx],
                "end_time": timestamps[n - 1],
                "duration_minutes": (timestamps[n - 1] - timestamps[start_idx]).total_seconds() / 60.0,
                "reading_count": n - start_idx,
                "min_glucose": float(np.min(ep_vals)),
                "max_glucose": float(np.max(ep_vals)),
            })

        return episodes
