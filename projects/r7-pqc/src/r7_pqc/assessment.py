"""Explainable policy triage; never a compliance or quantum-safety verdict."""
from __future__ import annotations

import json
import math
import re
from importlib.resources import files


def load_policy() -> dict:
    return json.loads(files("r7_pqc").joinpath("data/policy.json").read_text(encoding="utf-8"))


def normalize_algorithm(algorithm: str, policy: dict | None = None) -> str:
    policy = policy or load_policy()
    compact = re.sub(r"[\s_/-]", "", str(algorithm)).upper()
    for key in ("legacy_algorithms", "legacy_signature_hashes", "classical_public_key", "pqc_kem", "hybrid_kem", "pqc_signature", "symmetric_algorithms", "hash_algorithms", "password_algorithms"):
        for name in policy[key]:
            if re.sub(r"[\s_/-]", "", name).upper() == compact:
                return name
    return policy["aliases"].get(compact, str(algorithm).strip())


def assess_asset(asset: dict, engagement: dict, policy: dict | None = None) -> dict:
    policy = policy or load_policy()
    algorithm = normalize_algorithm(asset.get("algorithm", ""), policy)
    purpose = asset.get("purpose", "unknown")
    reasons = []
    category = "unknown"
    horizon_flag = None
    profile_gap = False

    if algorithm in policy["legacy_algorithms"]:
        category = "legacy_review"
        reasons.append("A legacy encryption algorithm is recorded; confirm its actual use and applicable transition policy.")
    elif algorithm in policy["legacy_signature_hashes"]:
        category = "legacy_review" if purpose == "signature" else "contextual_review"
        reasons.append("Hash functions are not encryption; assess collision resistance and the actual security purpose.")
    elif algorithm in policy["classical_public_key"]:
        category = "quantum_migration" if purpose in policy["public_key_purposes"] else "contextual_review"
        reasons.append("Classical public-key cryptography creates a quantum migration dependency; this does not establish a practical break today.")
    elif algorithm in policy["pqc_kem"] or algorithm in policy["hybrid_kem"]:
        category = "pqc_candidate" if purpose == "key_establishment" else "contextual_review"
        reasons.append("A KEM establishes key material; verify its protocol integration, parameter set, and actual deployment.")
        if algorithm in policy["hybrid_kem"]:
            reasons.append("Hybrid key establishment does not by itself migrate authentication signatures or establish CNSA compliance.")
    elif algorithm in policy["pqc_signature"]:
        category = "pqc_candidate" if purpose == "signature" else "contextual_review"
        reasons.append("A PQC signature candidate requires product, parameter, trust-chain, and implementation evidence.")
        if algorithm in ("LMS", "XMSS"):
            reasons.append("Stateful hash-based signatures require evidence of correct signing-state management.")
    elif algorithm in policy["symmetric_algorithms"]:
        category = "symmetric_review" if purpose in ("data_encryption", "key_wrapping") else "contextual_review"
        reasons.append("Review the mode, key protection, key establishment, and retained copies; a symmetric algorithm name is not an end-to-end PQC assessment.")
        if algorithm == "AES-128" or algorithm == "AES" and asset.get("key_bits") == 128:
            reasons.append("AES-128 is not inherently broken merely because AES-256 exists.")
        if engagement.get("profile") == "nss" and algorithm.startswith("AES"):
            bits = {"AES-128": 128, "AES-192": 192, "AES-256": 256}.get(algorithm, asset.get("key_bits"))
            if bits != 256:
                profile_gap = True
                reasons.append("NSS profile gap: confirm the applicable CNSA AES-256 requirement and the deployed key length.")
            else:
                reasons.append("AES-256 alone does not establish CNSA compliance or validate the enclosing system.")
    elif algorithm in policy["hash_algorithms"] or algorithm in policy["password_algorithms"]:
        category = "contextual_review"
        reasons.append("Review the security purpose and parameters; hashes and password hashes are not reversible encryption.")
    else:
        reasons.append("The algorithm is missing or unrecognized; preserve the uncertainty and collect evidence.")

    if algorithm in ("ML-KEM", "ML-DSA", "SLH-DSA") and category == "pqc_candidate":
        category = "contextual_review"
        reasons.append("The algorithm family is named without a parameter set; establish the exact standardized variant before classifying a candidate.")

    evidence_type = asset.get("evidence_type", "unknown")
    evidence_warning = policy["evidence_warnings"].get(evidence_type, policy["evidence_warnings"]["unknown"])
    if evidence_type == "unknown" or not str(asset.get("evidence_ref", "")).strip():
        category = "unknown"
        reasons.append("A traceable evidence reference and a usable evidence classification are required.")

    if engagement.get("profile") == "nss" and category == "pqc_candidate":
        if algorithm in policy["hybrid_kem"]:
            reasons.append("NSS profile review: a recognized hybrid name is not proof of an approved CNSA deployment.")
        elif algorithm in policy["pqc_kem"] and algorithm != "ML-KEM-1024":
            profile_gap = True
            reasons.append("NSS profile gap: the CNSA 2.0 key-establishment parameter set is ML-KEM-1024.")
        elif algorithm in policy["pqc_signature"] and algorithm not in ("ML-DSA-87", "LMS", "XMSS"):
            profile_gap = True
            reasons.append("NSS profile review: CNSA 2.0 uses ML-DSA-87; LMS/XMSS are restricted to specified signing use cases.")
        else:
            reasons.append("A matching algorithm name does not establish CNSA 2.0 compliance, validation, or permitted use.")

    if category == "quantum_migration" and purpose in policy["confidentiality_purposes"]:
        values = (asset.get("confidentiality_years"), asset.get("migration_years"), engagement.get("quantum_horizon_years"))
        if all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x >= 0 for x in values):
            horizon_flag = values[0] + values[1] >= values[2]
            reasons.append("The user-supplied confidentiality and migration periods " + ("meet or exceed" if horizon_flag else "are below") + " the scenario horizon; this is planning arithmetic, not a quantum-arrival prediction.")

    priority = "P3"
    if category in ("quantum_migration", "legacy_review", "contextual_review", "unknown"):
        priority = "P2"
    if profile_gap:
        priority = "P2"
        reasons.append("A recorded NSS parameter/profile gap requires tracked review before deployment.")
    if category == "legacy_review" and (asset.get("internet_exposed") == "yes" or asset.get("criticality") == "high"):
        priority = "P1"
        reasons.append("First-wave investigation: a legacy dependency is exposed or supports a high-criticality asset.")
    elif category == "quantum_migration" and asset.get("hardware_bound") == "yes":
        priority = "P1"
        reasons.append("First-wave planning: a hardware-bound dependency may require a long replacement lead time.")
    elif category == "quantum_migration" and horizon_flag is True:
        priority = "P1"
        reasons.append("First-wave planning: the supplied confidentiality scenario leaves insufficient migration margin.")
    elif category == "unknown" and asset.get("criticality") == "high":
        priority = "P1"
        reasons.append("First-wave investigation: cryptographic evidence is missing for a high-criticality asset.")
    elif priority == "P2":
        reasons.append("Plan a tracked investigation or migration task; no first-wave trigger was established.")
    else:
        reasons.append("Continue evidence and implementation review; this priority is not a security approval.")
    return {"category": category, "label": policy["labels"][category], "priority": priority,
            "reasons": reasons, "next_action": policy["next_actions"][category], "horizon_flag": horizon_flag,
            "evidence_warning": evidence_warning}


def assess_document(document: dict) -> dict:
    policy = load_policy()
    results = [{"asset_id": asset["id"], **assess_asset(asset, document["engagement"], policy)} for asset in document["assets"]]
    return {
        "schema_version": "1.0", "policy_version": policy["policy_version"],
        "notice": policy["classification_notice"], "engagement_id": document["engagement"]["id"],
        "metrics": {
            "assets": len(results), "evidence_gaps": sum(x["category"] == "unknown" for x in results),
            "first_wave": sum(x["priority"] == "P1" for x in results),
            "verified_migrations_recorded": sum(a.get("migration_status") == "verified" for a in document["assets"]),
            "coverage_assessed": sum(c["status"] == "assessed" for c in document["coverage"]),
            "coverage_total": len(document["coverage"]),
        }, "results": results,
    }
