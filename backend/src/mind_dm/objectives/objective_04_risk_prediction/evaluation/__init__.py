"""Evaluation and fairness auditing subpackage for Objective 04."""

from mind_dm.evaluation.fairness.subgroup_audit import audit_subgroup_fairness
from mind_dm.evaluation.metrics.classification_metrics import compute_classification_metrics

__all__ = ["compute_classification_metrics", "audit_subgroup_fairness"]
