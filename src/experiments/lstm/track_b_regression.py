"""MIND-DM: Track B Longitudinal HbA1c Trajectory Experiment Runner.
Prompt 19/54: Audits Task B1 as BLOCKED on clinical EHR and verifies pipeline compliance via synthetic harness.
"""

from mind_dm.experiments.lstm.track_b_regression import TrackBLSTMRegressionRunner

__all__ = ["TrackBLSTMRegressionRunner"]
