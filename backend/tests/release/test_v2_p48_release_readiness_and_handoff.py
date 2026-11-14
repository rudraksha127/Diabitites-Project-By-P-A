"""MIND-DM Automated Verification Suite: Release Readiness & Final Handoff (V2-P48).

Tests:
1. Version Manifest (VERSION_MANIFEST.json) completeness, version tag, and 100% completion.
2. Release Readiness Review (RELEASE_READINESS.md) milestone gates and operational tiers.
3. Formal Go/No-Go Decision Record (GO_NO_GO_DECISION_RECORD.md) consortium voting audit.
4. Master Handoff Guide (FINAL_HANDOFF_GUIDE.md) and Final Architecture (FINAL_SYSTEM_ARCHITECTURE.md).
5. User and Administrator Guide (USER_AND_ADMIN_GUIDE.md) multi-role operational instructions.
6. Portable handoff bundle exclusion filters and archive generation rules.
"""

from __future__ import annotations

import json
from pathlib import Path
import pytest

from scripts.ops.generate_handoff_bundle import should_include_file
from tests.paths import REPO_ROOT


def test_version_manifest_integrity():
    """Verify that VERSION_MANIFEST.json is valid, complete, and records 100% program completion."""
    manifest_path = REPO_ROOT / "docs/execution/VERSION_MANIFEST.json"
    assert manifest_path.exists(), "VERSION_MANIFEST.json must exist"

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    assert manifest["system"] == "MIND-DM"
    assert manifest["release_version"] == "2.0.0"
    assert manifest["blueprint_execution"]["total_stages"] == 49
    assert manifest["blueprint_execution"]["completed_stages"] == 49
    assert manifest["blueprint_execution"]["completion_percentage"] == 100.0

    # Invariants
    assert manifest["statutory_classification"]["is_diagnostic"] is False
    assert manifest["cloud_architecture"]["zero_aws_footprint"] is True
    assert manifest["security_and_privacy"]["dpdp_act_2023_compliance"] is True
    assert manifest["security_and_privacy"]["zero_phi_log_leak_guarantee"] is True
    assert manifest["ml_champion_specification"]["model_id"] == "v2.0-parsimonious-catboost-trial01"


def test_release_readiness_matrix_and_gates():
    """Verify that RELEASE_READINESS.md documents all 7 milestone gates and operational tiers."""
    rel_path = REPO_ROOT / "docs/execution/RELEASE_READINESS.md"
    assert rel_path.exists()
    content = rel_path.read_text(encoding="utf-8")

    # All 7 milestones audited
    for m in ["M0", "M1", "M2", "M3", "M4", "M5", "M6"]:
        assert f"**{m}**" in content
        assert "PASS (Closed)" in content

    # Operational tiers
    assert "Research Demo" in content
    assert "Shadow-Mode Pilot" in content
    assert "Controlled Pilot" in content
    assert "Full Production" in content


def test_go_no_go_decision_record():
    """Verify that GO_NO_GO_DECISION_RECORD.md records unanimous consortium approval."""
    decision_path = REPO_ROOT / "docs/execution/GO_NO_GO_DECISION_RECORD.md"
    assert decision_path.exists()
    content = decision_path.read_text(encoding="utf-8")

    assert "GO FOR CONTROLLED CLINICAL SHADOW PILOT" in content
    assert "Chief Medical Officer (CMO)" in content
    assert "Chief Information Security Officer (CISO)" in content
    assert "Lead Systems Architect" in content
    assert "Lead Machine Learning Scientist" in content
    assert "Data Protection Officer (DPO)" in content


def test_final_handoff_guide_and_architecture():
    """Verify that Master Handoff Guide and Final System Architecture are complete."""
    handoff_path = REPO_ROOT / "docs/handoff/FINAL_HANDOFF_GUIDE.md"
    arch_path = REPO_ROOT / "docs/architecture/FINAL_SYSTEM_ARCHITECTURE.md"

    assert handoff_path.exists()
    assert arch_path.exists()

    handoff_text = handoff_path.read_text(encoding="utf-8")
    assert "30-Second Pre-Consultation Glance" in handoff_text
    assert "5-Tier Medication Semantic Hierarchy" in handoff_text
    assert "Two-Phase Cryptographic Dissociation" in handoff_text

    arch_text = arch_path.read_text(encoding="utf-8")
    assert "C4 Context & Container Architecture" in arch_text
    assert "18-Table ERD" in arch_text
    assert "Four-Tier Decoupled Timestamps" in arch_text


def test_user_and_admin_guide():
    """Verify that USER_AND_ADMIN_GUIDE.md provides role-specific manuals."""
    guide_path = REPO_ROOT / "docs/guides/USER_AND_ADMIN_GUIDE.md"
    assert guide_path.exists()
    guide_text = guide_path.read_text(encoding="utf-8")

    assert "Clinician Operational Manual" in guide_text
    assert "Care Coordinator Operational Manual" in guide_text
    assert "Clinic Administrator Operational Manual" in guide_text
    assert "Systems & SRE Operations Manual" in guide_text
    assert "Inviolable Non-Causal Vocabulary Gate" in guide_text


def test_portable_handoff_bundle_script():
    """Test exclusion filters of the portable bundle generator."""
    # Excluded directories
    assert not should_include_file(Path(".git/config"))
    assert not should_include_file(Path("node_modules/react/index.js"))
    assert not should_include_file(Path(".venv/lib/python3.12/site.py"))
    assert not should_include_file(Path("src/mind_dm/__pycache__/app.cpython-312.pyc"))

    # Excluded extensions
    assert not should_include_file(Path("src/file.pyc"))
    assert not should_include_file(Path("archive.zip"))

    # Included repository files
    assert should_include_file(Path("docs/execution/VERSION_MANIFEST.json"))
    assert should_include_file(Path("src/mind_dm/api/app.py"))
    assert should_include_file(Path("frontend/src/App.tsx"))
    assert should_include_file(Path("catalyst.json"))
