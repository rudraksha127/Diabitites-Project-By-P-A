"""Response analysis subpackage for Objective 03."""

from typing import Dict


def classify_response_category(pre_val: float, post_val: float, min_clinically_meaningful_delta: float = 0.5) -> str:
    """Classify medication response as IMPROVED, NON_RESPONDER, or DETERIORATED."""
    delta = post_val - pre_val
    if delta <= -min_clinically_meaningful_delta:
        return "IMPROVED"
    elif delta >= min_clinically_meaningful_delta:
        return "DETERIORATED"
    return "STABLE_OR_NON_RESPONDER"
