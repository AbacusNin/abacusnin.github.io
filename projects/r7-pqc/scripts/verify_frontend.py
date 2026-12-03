#!/usr/bin/env python3
"""Reproduce frontend safety checks and exact assessment parity without a browser.

Run from any working directory:
    python scripts/verify_frontend.py

Requires Python 3.10+ and Node.js. No network, third-party test package, installation,
or temporary fixture file is needed. Cases travel to Node through standard input.
Browser layout and interactive QA remain a separate verification step.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from r7_pqc.assessment import assess_asset, load_policy  # noqa: E402
from r7_pqc.model import new_asset, new_document  # noqa: E402


def make_cases(policy: dict) -> list[dict]:
    """Cover algorithm families, purposes, profiles, evidence, and scenario inputs."""
    algorithm_groups = (
        "legacy_algorithms", "legacy_signature_hashes", "classical_public_key",
        "pqc_kem", "hybrid_kem", "pqc_signature", "symmetric_algorithms",
        "hash_algorithms", "password_algorithms",
    )
    algorithms = sorted({name for group in algorithm_groups for name in policy[group]})
    algorithms += ["RSAish", "x25519_ml_kem_768", "TDEA", "", "RSA-PSS"]
    cases = []

    def append(asset, engagement):
        asset["id"] = f"parity-asset-{len(cases):05d}"
        engagement["id"] = "eng-parity-test"
        cases.append({"asset": asset, "engagement": engagement,
                      "expected": assess_asset(asset, engagement, policy)})

    for algorithm in algorithms:
        for purpose in ("key_establishment", "signature", "key_wrapping",
                        "data_encryption", "hash", "password_hash", "unknown"):
            for profile in ("general", "nss", "undetermined"):
                asset = new_asset(
                    name="Synthetic parity fixture", algorithm=algorithm,
                    purpose=purpose, evidence_type="observed", evidence_ref="TEST-EVIDENCE-001",
                    key_bits=128, criticality="high", hardware_bound="yes",
                    internet_exposed="yes", confidentiality_years=8, migration_years=2,
                )
                engagement = new_document()["engagement"]
                engagement.update(profile=profile, quantum_horizon_years=10)
                append(asset, engagement)

    for evidence in ("observed", "configured", "declared", "inferred", "unknown"):
        for reference in ("", "TEST-EVIDENCE-001"):
            for horizon in (None, 0, 8, 10, 11):
                for confidentiality in (None, 0, 8):
                    asset = new_asset(
                        name="Synthetic evidence fixture", algorithm="RSA",
                        purpose="key_establishment", evidence_type=evidence,
                        evidence_ref=reference, confidentiality_years=confidentiality,
                        migration_years=2, criticality="medium",
                    )
                    engagement = new_document()["engagement"]
                    engagement["quantum_horizon_years"] = horizon
                    append(asset, engagement)
    return cases


def main() -> int:
    configured_node = os.environ.get("CODEX_PRIMARY_RUNTIME_NODE")
    node = configured_node if configured_node and Path(configured_node).is_file() else shutil.which("node")
    if not node:
        print("Node.js is required. Install Node.js and rerun this command.", file=sys.stderr)
        return 2

    policy = json.loads((ROOT / "policy" / "policy.json").read_text(encoding="utf-8"))
    if policy != load_policy():
        print("Canonical and packaged policy JSON differ; synchronize them before testing.", file=sys.stderr)
        return 1

    try:
        subprocess.run([node, "--check", str(ROOT / "web" / "app.js")], cwd=ROOT, check=True)
        subprocess.run([node, str(ROOT / "tests" / "frontend_checks.cjs")], cwd=ROOT, check=True)
        fixture = {"policy": policy, "cases": make_cases(policy)}
        subprocess.run(
            [node, str(ROOT / "tests" / "frontend_parity.cjs")], cwd=ROOT,
            input=json.dumps(fixture, ensure_ascii=False, allow_nan=False),
            text=True, encoding="utf-8", check=True,
        )
    except subprocess.CalledProcessError as error:
        return error.returncode or 1
    print("Frontend logic validation passed. Browser behavior and layout require separate QA.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
