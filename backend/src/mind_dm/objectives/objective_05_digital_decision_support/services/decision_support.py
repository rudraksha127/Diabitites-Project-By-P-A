"""Objective 05 (Digital Decision Support) service.

Purpose
-------
Assemble the clinician-facing card from an estimate that has already been computed
and sufficiency-checked upstream. This module deliberately takes the tier and
probability as *inputs* instead of importing Objective 04, so the two objectives
stay independent and the card can be produced by any scoring source.

Safety rules
------------
* The statutory non-device watermark is reused from the shared warning engine.
* Every evidence line passes the shared non-causal language gate; causal phrasing
  raises :class:`mind_dm.evaluation.explainability.CausalLanguageViolationError`.
* Clinician authority is restated on the card, never implied.
"""

from __future__ import annotations

from typing import List, Optional, Sequence

from mind_dm.evaluation.calibration import ClinicalWarningEngine, WarningTier
from mind_dm.evaluation.explainability import assert_non_causal_language
from mind_dm.objectives.objective_05_digital_decision_support.schemas.card import (
    DecisionSupportCard,
)

#: Evidence lines shown on the card; the rest stay in the underlying payload.
MAX_EVIDENCE_ITEMS: int = 5

_HEADLINES = {
    WarningTier.GREEN: "Low calibrated risk: routine follow-up.",
    WarningTier.AMBER: "Elevated calibrated risk: adherence and follow-up review suggested.",
    WarningTier.RED: "High calibrated near-term risk: in-consult clinician review suggested.",
}

_ACTIONS = {
    WarningTier.GREEN: [
        "Continue the current regimen and standard follow-up cadence.",
        "Reinforce lifestyle and medication adherence at the next visit.",
    ],
    WarningTier.AMBER: [
        "Review medication adherence and pharmacy dispensing consistency.",
        "Bring the next review forward and confirm lifestyle barriers.",
    ],
    WarningTier.RED: [
        "Review the regimen in consultation with the patient.",
        "Order confirmatory labs and screen for primary non-adherence.",
    ],
}


class DecisionSupportService:
    """Builds the clinician-facing card for an already-computed risk estimate."""

    @staticmethod
    def build_card(
        patient_id: str,
        warning_tier: WarningTier,
        calibrated_risk_probability: float,
        contributing_evidence: Optional[Sequence[str]] = None,
        data_sufficiency_note: str = "Record meets the minimum longitudinal sufficiency gates.",
        max_evidence_items: int = MAX_EVIDENCE_ITEMS,
    ) -> DecisionSupportCard:
        """Assemble a decision support card.

        Args:
            patient_id: Pseudonymous patient key.
            warning_tier: Tier computed by the scoring layer.
            calibrated_risk_probability: Calibrated risk in ``[0, 1]``.
            contributing_evidence: Observational evidence lines; causal phrasing is
                rejected by the shared language gate.
            data_sufficiency_note: Plain-language sufficiency statement.
            max_evidence_items: Maximum evidence lines carried on the card.

        Returns:
            A :class:`DecisionSupportCard`.

        Raises:
            ValueError: If the probability is outside ``[0, 1]`` or the tier is unknown.
            CausalLanguageViolationError: If the headline or evidence uses causal wording.
        """
        probability = float(calibrated_risk_probability)
        if not 0.0 <= probability <= 1.0:
            raise ValueError(
                f"calibrated_risk_probability must be within [0, 1]; got {probability}."
            )
        if not isinstance(warning_tier, WarningTier):
            raise ValueError(f"Unsupported warning tier: {warning_tier!r}.")

        evidence = []
        for item in list(contributing_evidence or [])[:max_evidence_items]:
            assert_non_causal_language(item)
            evidence.append(item)

        headline = _HEADLINES[warning_tier]
        assert_non_causal_language(headline)

        return DecisionSupportCard(
            patient_id=patient_id,
            warning_tier=warning_tier,
            calibrated_risk_probability=round(probability, 4),
            headline=headline,
            contributing_evidence=evidence,
            data_sufficiency_note=data_sufficiency_note,
            clinician_actions=list(_ACTIONS[warning_tier]),
            statutory_disclaimer=ClinicalWarningEngine.STATUTORY_WATERMARK,
        )


#: Shared instance mirroring the module-level singleton convention in the backend.
decision_support_service = DecisionSupportService()


__all__ = ["MAX_EVIDENCE_ITEMS", "DecisionSupportService", "decision_support_service"]
