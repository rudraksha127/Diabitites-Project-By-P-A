"""Adherence analysis subpackage for Objective 03."""

from typing import Dict


def stratify_response_by_adherence(response_cat: str, adherence_ratio: float) -> Dict[str, str]:
    """Stratify observed response by adherence level to separate true non-response from non-adherence."""
    is_adherent = adherence_ratio >= 0.80
    if not is_adherent and response_cat == "STABLE_OR_NON_RESPONDER":
        interpreted = "APPARENT_NON_RESPONSE_SECONDARY_TO_NON_ADHERENCE"
    elif is_adherent and response_cat == "STABLE_OR_NON_RESPONDER":
        interpreted = "CONFIRMED_PHARMACOLOGICAL_NON_RESPONSE"
    else:
        interpreted = f"{response_cat}_UNDER_{'ADHERENT' if is_adherent else 'NON_ADHERENT'}_REGIMEN"
    return {"adherent": str(is_adherent), "stratified_interpretation": interpreted}
