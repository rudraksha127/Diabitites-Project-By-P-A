"""MIND-DM: LSTM Classification Output Head.
Prompt 19/54: Emits raw logits during training and probabilities during inference.
"""

from mind_dm.models.lstm.components.classification_head import ClassificationHead

__all__ = ["ClassificationHead"]
