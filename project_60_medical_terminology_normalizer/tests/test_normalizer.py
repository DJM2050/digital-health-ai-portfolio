import pytest
from fastapi.testclient import TestClient

from project_60_medical_terminology_normalizer.normalizer import (
    TerminologyNormalizer, normalize_surface,
)
from project_60_medical_terminology_normalizer.api import create_app


def test_unicode_normalization_is_stable():
    assert normalize_surface("  ሰላም   ") == normalize_surface("ሰላም")


def test_exact_ambiguous_and_unmapped_are_distinct():
    lexicon = TerminologyNormalizer([
        {"alias": "sample term", "concept_id": "SYN-1", "display": "Synthetic concept one",
         "mapping_version": "0.1", "source_reference": "fixture", "approval_status": "approved"},
        {"alias": "sample term", "concept_id": "SYN-2", "display": "Synthetic concept two",
         "mapping_version": "0.1", "source_reference": "fixture", "approval_status": "approved"},
    ])
    assert lexicon.resolve("unknown")["status"] == "unmapped"
    assert lexicon.resolve("sample term")["status"] == "ambiguous"
    unique = TerminologyNormalizer([
        {"alias": "sample term", "concept_id": "SYN-1", "display": "Synthetic concept",
         "mapping_version": "0.1", "source_reference": "fixture", "approval_status": "approved"}
    ])
    assert unique.resolve("sample term")["status"] == "exact"


def test_unapproved_alias_is_not_stored():
    lexicon = TerminologyNormalizer()
    result = lexicon.add_reviewed_alias(
        "local phrase", "SYN-1", "Synthetic", "reviewer", "fixture", "0.1", False
    )
    assert result["status"] == "pending_review"
    assert lexicon.resolve("local phrase")["status"] == "unmapped"


def test_malformed_and_duplicate_approved_mappings_are_rejected():
    with pytest.raises(ValueError, match="required mapping metadata"):
        TerminologyNormalizer([{"approval_status": "approved", "alias": "term"}])
    row = {"alias": "term", "concept_id": "SYN-1", "display": "Term",
           "mapping_version": "1", "source_reference": "fixture", "approval_status": "approved"}
    with pytest.raises(ValueError, match="duplicate"):
        TerminologyNormalizer([row, row])


def test_surface_and_alias_inputs_are_type_checked():
    with pytest.raises(ValueError, match="must be a string"):
        normalize_surface(None)
    with pytest.raises(ValueError, match="required"):
        TerminologyNormalizer().add_reviewed_alias(
            "term", "SYN-1", "Term", None, "fixture", "1", False
        )


def test_api_keeps_official_terminology_boundary_explicit():
    client = TestClient(create_app())
    assert client.get("/health/live").json()["official_terminology"] is False
    assert client.post("/v1/resolve", json={"surface": "  ሰላም "}).json()["status"] == "unmapped"


def test_alias_approval_is_deny_by_default():
    client = TestClient(create_app())
    response = client.post("/v1/aliases", json={
        "alias": "candidate term", "concept_id": "SYN-2", "display": "Candidate",
        "reviewer_id": "self-asserted-reviewer", "source_reference": "fixture",
        "mapping_version": "0.2", "approved": True,
    })
    assert response.status_code == 403
    assert client.post("/v1/resolve", json={"surface": "candidate term"}).json()["status"] == "unmapped"


def test_authorized_reviewer_can_approve_alias():
    client = TestClient(create_app(reviewer_authorizer=lambda reviewer: reviewer == "trusted-reviewer"))
    response = client.post("/v1/aliases", json={
        "alias": "candidate term", "concept_id": "SYN-2", "display": "Candidate",
        "reviewer_id": "trusted-reviewer", "source_reference": "fixture",
        "mapping_version": "0.2", "approved": True,
    })
    assert response.status_code == 201
    assert response.json()["stored"] is True


def test_project19_code_crosswalk_is_reused_without_duplicate_seed_data():
    client = TestClient(create_app())
    result = client.post("/v1/resolve-code", json={
        "source_system": "SYN-ECHIS", "source_code": "ANC1",
        "source_display": "Antenatal first contact",
    }).json()
    assert result["outcome"] == "exact"
    assert result["mapping"]["target_code"] == "ANC_FIRST_CONTACT"
    assert result["mapping"]["source_reference"] == "demo-terminology-2026.1"


def test_project19_unmapped_code_enters_review_queue():
    client = TestClient(create_app())
    result = client.post("/v1/resolve-code", json={
        "source_system": "SYN-ECHIS", "source_code": "UNKNOWN-9",
    }).json()
    assert result["outcome"] == "unmapped"
    assert result["review_queue_id"]
