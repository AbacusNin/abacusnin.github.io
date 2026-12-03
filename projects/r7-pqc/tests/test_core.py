from __future__ import annotations

import copy
import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from r7_pqc.assessment import assess_asset, assess_document, normalize_algorithm
from r7_pqc.model import load_document, new_asset, new_document, save_document, validate_document
from r7_pqc.reporting import export_csv, markdown_report, safe_csv
from r7_pqc.scanner import scan_path


class ModelTests(unittest.TestCase):
    def test_empty_document_is_valid_but_no_security_claim(self):
        doc = new_document()
        self.assertEqual(validate_document(doc), [])
        self.assertIn("No security conclusion", markdown_report(doc))

    def test_round_trip_preserves_extensions_and_nulls(self):
        doc = new_document()
        doc["extension"] = {"custom": [1, None, "kept"]}
        doc["assets"].append(new_asset(name="test", algorithm="RSA"))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "inventory.json"
            save_document(doc, p)
            self.assertEqual(load_document(p), doc)

    def test_duplicate_asset_and_missing_fields_fail(self):
        doc = new_document()
        a = new_asset(name="test")
        doc["assets"] = [a, dict(a)]
        self.assertTrue(any("duplicated" in x for x in validate_document(doc)))
        del doc["assets"][0]["purpose"]
        self.assertTrue(any("purpose" in x for x in validate_document(doc)))

    def test_numbers_do_not_accept_boolean_negative_nan(self):
        for value in (True, -1, float("nan"), float("inf"), "3"):
            doc = new_document()
            doc["engagement"]["quantum_horizon_years"] = value
            self.assertTrue(validate_document(doc), repr(value))

    def test_dates_and_references(self):
        doc = new_document()
        doc["engagement"]["assessment_date"] = "2026-02-30"
        self.assertTrue(validate_document(doc))
        doc = new_document()
        a = new_asset(name="app", depends_on=["missing"])
        doc["assets"] = [a]
        self.assertTrue(any("absent" in e for e in validate_document(doc)))
        b = new_asset(id="missing", name="CA")
        doc["assets"].append(b)
        self.assertEqual(validate_document(doc), [])

    def test_invalid_json_duplicate_nonfinite_and_depth(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            for raw in ('{"a":1,"a":2}', '{"a":NaN}', '{"a":1e309}'):
                p.write_text(raw)
                with self.assertRaises(ValueError):
                    load_document(p)
        doc = new_document()
        nested = {}
        for _ in range(70):
            nested = {"next": nested}
        doc["extension"] = nested
        self.assertTrue(any("nesting" in e for e in validate_document(doc)))


class AssessmentTests(unittest.TestCase):
    def assess(self, algorithm, purpose, **kwargs):
        engagement = new_document()["engagement"]
        engagement.update(kwargs.pop("engagement", {}))
        asset = new_asset(name="test", algorithm=algorithm, purpose=purpose, evidence_type="observed", evidence_ref="record-1", **kwargs)
        return assess_asset(asset, engagement)

    def test_quantum_dependency_not_claim_of_present_break(self):
        result = self.assess("RSA", "key_wrapping")
        self.assertEqual(result["category"], "quantum_migration")
        self.assertEqual(result["priority"], "P2")
        self.assertIn("does not establish a practical break today", " ".join(result["reasons"]))

    def test_legacy_exposure_and_hardware_priorities(self):
        self.assertEqual(self.assess("3DES", "data_encryption", internet_exposed="yes")["priority"], "P1")
        self.assertEqual(self.assess("ECDSA", "signature", hardware_bound="yes")["priority"], "P1")

    def test_missing_evidence_overrides_recognized_algorithm(self):
        a = new_asset(name="test", algorithm="ML-KEM-1024", purpose="key_establishment", evidence_type="declared", evidence_ref="", criticality="high")
        result = assess_asset(a, new_document()["engagement"])
        self.assertEqual(result["category"], "unknown")
        self.assertEqual(result["priority"], "P1")

    def test_purpose_mismatch_is_visible(self):
        self.assertEqual(self.assess("ML-KEM-768", "signature")["category"], "contextual_review")
        self.assertEqual(self.assess("RSA", "unknown")["category"], "contextual_review")
        for algorithm, purpose in (("ML-KEM", "key_establishment"), ("ML-DSA", "signature"), ("SLH-DSA", "signature")):
            self.assertEqual(self.assess(algorithm, purpose)["category"], "contextual_review")

    def test_aes128_and_nss_parameter_caveats(self):
        result = self.assess("AES-128", "data_encryption")
        self.assertEqual(result["category"], "symmetric_review")
        self.assertIn("not inherently broken", " ".join(result["reasons"]))
        result = self.assess("ML-KEM-768", "key_establishment", engagement={"profile": "nss"})
        self.assertIn("ML-KEM-1024", " ".join(result["reasons"]))
        self.assertEqual(result["priority"], "P2")
        result = self.assess("ML-DSA-65", "signature", engagement={"profile": "nss"})
        self.assertIn("ML-DSA-87", " ".join(result["reasons"]))
        self.assertEqual(result["priority"], "P2")
        self.assertEqual(self.assess("AES-128", "data_encryption", engagement={"profile": "nss"})["priority"], "P2")

    def test_hashes_are_not_encryption(self):
        self.assertEqual(self.assess("SHA1", "hash")["category"], "contextual_review")
        self.assertEqual(self.assess("SHA-1", "signature")["category"], "legacy_review")

    def test_horizon_is_confidentiality_only_and_missing_is_null(self):
        values = dict(confidentiality_years=7, migration_years=3, engagement={"quantum_horizon_years": 10})
        result = self.assess("RSA", "key_wrapping", **values)
        self.assertIs(result["horizon_flag"], True)
        self.assertEqual(result["priority"], "P1")
        self.assertIsNone(self.assess("RSA", "signature", **values)["horizon_flag"])
        self.assertIsNone(self.assess("RSA", "key_wrapping", confidentiality_years=7)["horizon_flag"])
        result = self.assess("RSA", "key_wrapping", confidentiality_years=0, migration_years=0, engagement={"quantum_horizon_years": 0})
        self.assertIs(result["horizon_flag"], True)

    def test_all_standardized_hybrid_names(self):
        for alg in ("X25519MLKEM768", "SecP256r1MLKEM768", "SecP384r1MLKEM1024", "mlkem768x25519-sha256"):
            self.assertEqual(self.assess(alg, "key_establishment")["category"], "pqc_candidate")

    def test_exact_matching_prevents_incidental_identifiers(self):
        self.assertEqual(normalize_algorithm("AES_256"), "AES-256")
        self.assertEqual(self.assess("VERSATILE", "signature")["category"], "unknown")


class ScannerTests(unittest.TestCase):
    def test_source_leads_have_no_source_content(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "settings.py").write_text('cipher="RSA"; password="DO_NOT_EXPORT_THIS_SECRET"\n# AES_256\n')
            doc = scan_path(p)
            raw = json.dumps(doc)
            self.assertNotIn("DO_NOT_EXPORT_THIS_SECRET", raw)
            self.assertEqual({a["algorithm"] for a in doc["assets"]}, {"RSA", "AES-256"})
            self.assertTrue(all(a["evidence_type"] == "inferred" for a in doc["assets"]))
            self.assertTrue(all(a["purpose"] == "unknown" for a in doc["assets"]))
            self.assertEqual(validate_document(doc), [])

    def test_private_key_marker_never_exports_key(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "private.pem").write_text("-----BEGIN PRIVATE KEY-----\nVERY_SECRET_KEY_MATERIAL\n-----END PRIVATE KEY-----\n")
            doc = scan_path(d)
            self.assertEqual(doc["collector"]["counts"]["private_key_containers"], 1)
            self.assertNotIn("VERY_SECRET_KEY_MATERIAL", json.dumps(doc))
            self.assertEqual(doc["assets"][0]["algorithm"], "unknown")

    def test_limits_archives_and_symlinks(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "a.py").write_text("RSA")
            (p / "b.py").write_text("ECDSA")
            doc = scan_path(p, max_files=1)
            self.assertTrue(doc["collector"]["file_limit_reached"])
            self.assertEqual(doc["collector"]["counts"]["files_read"], 1)
            (p / "large.py").write_text("x" * 1024)
            (p / "old.zip").write_bytes(b"PK12345")
            if hasattr(os, "symlink"):
                (p / "link.py").symlink_to(p / "a.py")
            doc = scan_path(p, max_bytes=128)
            self.assertEqual(doc["collector"]["counts"]["oversized"], 1)
            self.assertEqual(doc["collector"]["counts"]["archive_files"], 1)
            if hasattr(os, "symlink"):
                self.assertEqual(doc["collector"]["counts"]["symlinks"], 1)

    def test_dependencies_and_binaries_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "node_modules").mkdir()
            (p / "node_modules" / "hidden.js").write_text("RSA")
            (p / "binary.py").write_bytes(b"\0RSA")
            doc = scan_path(p)
            self.assertEqual(doc["assets"], [])
            self.assertEqual(doc["collector"]["counts"]["excluded_directories"], 1)
            self.assertEqual(doc["collector"]["counts"]["unsupported"], 1)

    def test_cert_subject_key_is_not_tls_key_exchange(self):
        try:
            from cryptography import x509
            from cryptography.hazmat.primitives import serialization, hashes
            from cryptography.hazmat.primitives.asymmetric import rsa
            from cryptography.x509.oid import NameOID
        except ImportError:
            self.skipTest("optional cryptography parser unavailable")
        from datetime import datetime, timedelta, timezone
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "fictional.example")])
        now = datetime.now(timezone.utc)
        cert = x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(1).not_valid_before(now).not_valid_after(now + timedelta(days=1)).sign(key, hashes.SHA256())
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
            doc = scan_path(d)
            self.assertEqual(len(doc["assets"]), 2)
            subject, signature = doc["assets"]
            self.assertEqual(subject["purpose"], "unknown")
            self.assertEqual(subject["key_bits"], 2048)
            self.assertEqual(signature["purpose"], "signature")
            self.assertIsNone(signature["key_bits"])
            self.assertNotIn("fictional.example", json.dumps(doc))

    def test_ec_subject_key_retains_curve_without_inventing_usage(self):
        try:
            from cryptography import x509
            from cryptography.hazmat.primitives import serialization, hashes
            from cryptography.hazmat.primitives.asymmetric import ec
            from cryptography.x509.oid import NameOID
        except ImportError:
            self.skipTest("optional cryptography parser unavailable")
        from datetime import datetime, timedelta, timezone
        key = ec.generate_private_key(ec.SECP384R1())
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "fictional.example")])
        now = datetime.now(timezone.utc)
        cert = x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(2).not_valid_before(now).not_valid_after(now + timedelta(days=1)).sign(key, hashes.SHA384())
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
            doc = scan_path(d)
            subject, signature = doc["assets"]
            self.assertEqual(subject["algorithm"], "EC")
            self.assertEqual(subject["purpose"], "unknown")
            self.assertEqual(subject["curve"], "secp384r1")
            self.assertEqual(signature["algorithm"], "ECDSA")


class ReportingTests(unittest.TestCase):
    def test_csv_formula_injection_and_escaping(self):
        for value in ("=HYPERLINK(1)", "+1", "-1", "@SUM(1)", " \t=1", "\r=1"):
            self.assertTrue(safe_csv(value).startswith("'"))
        doc = new_document()
        doc["assets"] = [new_asset(name='=HYPERLINK("x")', notes="line 1\nline 2")]
        row = list(csv.DictReader(io.StringIO(export_csv(doc))))[0]
        self.assertTrue(row["name"].startswith("'"))
        self.assertEqual(row["notes"], "line 1\nline 2")

    def test_markdown_escapes_untrusted_markup(self):
        doc = new_document('<script>alert(1)</script>')
        self.assertNotIn("<script>", markdown_report(doc))

    def test_assessment_does_not_change_migration_status(self):
        doc = new_document()
        doc["assets"] = [new_asset(name="pqc", algorithm="ML-KEM-1024", purpose="key_establishment", evidence_ref="r", evidence_type="configured")]
        before = copy.deepcopy(doc)
        assess_document(doc)
        self.assertEqual(doc, before)


class CLITests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "r7_pqc", *map(str, args)], capture_output=True, text=True)

    def test_end_to_end_and_overwrite_guard(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            inventory = root / "inventory.json"
            self.assertEqual(self.run_cli("init", "--out", inventory).returncode, 0)
            self.assertEqual(self.run_cli("validate", inventory).returncode, 0)
            self.assertEqual(self.run_cli("init", "--out", inventory).returncode, 2)
            self.assertEqual(self.run_cli("assess", inventory, "--out", root / "triage.json").returncode, 0)
            self.assertEqual(self.run_cli("report", inventory, "--out", root / "report.md").returncode, 0)
            self.assertEqual(self.run_cli("export-csv", inventory, "--out", root / "assets.csv").returncode, 0)
            self.assertEqual(self.run_cli("report", inventory, "--out", inventory, "--force").returncode, 2)
            self.assertEqual(self.run_cli("validate", inventory).returncode, 0)


if __name__ == "__main__":
    unittest.main()
