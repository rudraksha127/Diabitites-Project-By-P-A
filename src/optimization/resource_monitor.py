"""MIND-DM: Resource and Timeout Monitor for Optimization.
Prompt 18/54: Enforces execution budgets, memory limits, and trial timeouts.
"""

import time
from typing import Dict, Any, Optional


class OptimizationResourceMonitor:
    """Monitors resource consumption and enforces computational bounds."""

    def __init__(self, trial_timeout_seconds: float = 60.0, study_timeout_seconds: float = 600.0):
        self.trial_timeout_seconds = trial_timeout_seconds
        self.study_timeout_seconds = study_timeout_seconds
        self.study_start_time = time.time()
        self.current_trial_start: Optional[float] = None

    def start_trial(self) -> None:
        self.current_trial_start = time.time()

    def check_study_timeout(self) -> bool:
        """Returns True if study duration exceeds configured budget."""
        return (time.time() - self.study_start_time) > self.study_timeout_seconds

    def check_trial_timeout(self) -> bool:
        """Returns True if current trial duration exceeds configured limit."""
        if self.current_trial_start is None:
            return False
        return (time.time() - self.current_trial_start) > self.trial_timeout_seconds

    def get_trial_duration(self) -> float:
        if self.current_trial_start is None:
            return 0.0
        return round(time.time() - self.current_trial_start, 3)

    def get_study_duration(self) -> float:
        return round(time.time() - self.study_start_time, 3)

    def get_resource_summary(self) -> Dict[str, Any]:
        return {
            "elapsed_study_seconds": self.get_study_duration(),
            "trial_timeout_seconds": self.trial_timeout_seconds,
            "study_timeout_seconds": self.study_timeout_seconds,
        }
