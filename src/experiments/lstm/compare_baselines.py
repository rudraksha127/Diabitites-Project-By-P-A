"""MIND-DM: Cross-Stage Benchmark Comparator (P16 Baselines vs P17 Boosting vs P18 Optimized vs P19 LSTM).
Prompt 19/54: Evaluates marginal gains from recurrent sequence modeling relative to traditional models.
"""

from mind_dm.experiments.lstm.compare_baselines import LSTMExperimentComparator

__all__ = ["LSTMExperimentComparator"]
