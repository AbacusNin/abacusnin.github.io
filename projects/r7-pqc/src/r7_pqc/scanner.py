"""Bounded, local-only discovery. Findings contain metadata, never source excerpts."""
from __future__ import annotations

import hashlib
import os
import re
import stat
from pathlib import Path

from .model import MAX_ITEMS, new_asset, new_document, utc_now

EXCLUDED_DIRS = {".git", ".hg", ".svn", ".venv", "venv", "env", "node_modules", "__pycache__", ".tox", ".mypy_cache", "site-packages"}
TEXT_EXTENSIONS = {".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".c", ".h", ".cpp", ".hpp", ".go", ".rs", ".cs", ".ps1", ".sh", ".yaml", ".yml", ".toml", ".json", ".conf", ".config", ".ini", ".cnf", ".properties", ".xml", ".tf", ".sql"}
CERT_EXTENSIONS = {".pem", ".crt", ".cer", ".der"}
ARCHIVE_EXTENSIONS = {".zip", ".7z", ".rar", ".gz", ".bz2", ".xz", ".tar", ".tgz", ".bak"}
ALGORITHM_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    r"mlkem768x25519-sha256|X25519MLKEM768|SecP256r1MLKEM768|SecP384r1MLKEM1024|"
    r"ML[-_]?KEM(?:[-_]?(?:512|768|1024))?|"
    r"ML[-_]?DSA(?:[-_]?(?:44|65|87))?|"
    r"SLH[-_]?DSA(?:[-_](?:SHA2|SHAKE)[-_](?:128|192|256)[sf])?|"
    r"AES[-_]?(?:128|192|256)|AES|ChaCha20(?:[-_]Poly1305)?|"
    r"TripleDES|3DES|TDEA|DES[-_]EDE3(?:[-_]CBC)?|DES|RC4|ARCFOUR|"
    r"ECDSA|ECDH|ED25519|ED448|X25519|X448|RSA|DSA|DH|"
    r"SHA3[-_]?(?:256|384|512)|SHA[-_]?(?:1|224|256|384|512)|MD5|"
    r"Argon2id|Argon2|PBKDF2|bcrypt|scrypt|XMSS|LMS"
    r")(?![A-Za-z0-9])", re.IGNORECASE)
PRIVATE_MARKER = re.compile(br"-----BEGIN (?:ENCRYPTED |RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")


def _stable_id(location: str, suffix: str) -> str:
    return "asset-" + hashlib.sha256((location + "\0" + suffix).encode("utf-8")).hexdigest()[:16]


def _source_records(data: bytes, rel: str, observed: str) -> list[dict]:
    if b"\x00" in data:
        return []
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return []
    from .assessment import normalize_algorithm
    found = {}
    for number, line in enumerate(text.splitlines(), 1):
        for match in ALGORITHM_PATTERN.finditer(line):
            algorithm = normalize_algorithm(match.group(0))
            if algorithm not in found:
                found[algorithm] = number
    return [new_asset(
        id=_stable_id(rel, algorithm), name=f"{rel} - {algorithm} reference", asset_type="application",
        location=rel, algorithm=algorithm, purpose="unknown", evidence_type="inferred",
        evidence_ref=f"{rel}:L{line_number}", observed_at=observed,
        notes="Algorithm token found in a source/configuration file. Comments, examples, and unused paths can match. No source excerpt was collected; verify purpose and deployed use.",
    ) for algorithm, line_number in found.items()]


def _certificate_records(data: bytes, rel: str, observed: str) -> tuple[list[dict], str | None]:
    try:
        from cryptography import x509
        from cryptography.exceptions import UnsupportedAlgorithm
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import rsa, dsa, ec, ed25519, ed448, x25519, x448
    except ImportError:
        return [], "optional_certificate_parser_unavailable"
    try:
        certs = x509.load_pem_x509_certificates(data) if b"-----BEGIN CERTIFICATE-----" in data else [x509.load_der_x509_certificate(data)]
    except (ValueError, TypeError):
        return [], "unsupported_certificate_format"
    records = []
    key_classes = ((rsa.RSAPublicKey, "RSA"), (dsa.DSAPublicKey, "DSA"), (ec.EllipticCurvePublicKey, "EC"),
                   (ed25519.Ed25519PublicKey, "Ed25519"), (ed448.Ed448PublicKey, "Ed448"),
                   (x25519.X25519PublicKey, "X25519"), (x448.X448PublicKey, "X448"))
    signature_oids = {
        "1.2.840.113549.1.1.5": "RSA", "1.2.840.113549.1.1.10": "RSA", "1.2.840.113549.1.1.11": "RSA",
        "1.2.840.113549.1.1.12": "RSA", "1.2.840.113549.1.1.13": "RSA", "1.2.840.113549.1.1.4": "RSA",
        "1.2.840.10045.4.1": "ECDSA", "1.2.840.10045.4.3.2": "ECDSA", "1.2.840.10045.4.3.3": "ECDSA",
        "1.2.840.10045.4.3.4": "ECDSA", "1.2.840.10040.4.3": "DSA", "2.16.840.1.101.3.4.3.2": "DSA",
        "1.3.101.112": "Ed25519", "1.3.101.113": "Ed448",
        "2.16.840.1.101.3.4.3.17": "ML-DSA-44", "2.16.840.1.101.3.4.3.18": "ML-DSA-65", "2.16.840.1.101.3.4.3.19": "ML-DSA-87",
    }
    for index, cert in enumerate(certs):
        fingerprint = cert.fingerprint(hashes.SHA256()).hex()
        reference = f"{rel}#certificate-{index + 1};sha256={fingerprint}"
        try:
            key = cert.public_key()
            algorithm = next((name for cls, name in key_classes if isinstance(key, cls)), "unknown")
            bits = getattr(key, "key_size", None)
            curve = key.curve.name if isinstance(key, ec.EllipticCurvePublicKey) else ""
        except (ValueError, TypeError, NotImplementedError, UnsupportedAlgorithm):
            algorithm, bits, curve = "unknown", None, ""
        records.append(new_asset(
            id=_stable_id(rel, f"certificate-{index}-subject"), name=f"{rel} - certificate {index + 1} subject public key",
            asset_type="pki", location=rel, algorithm=algorithm, purpose="unknown", key_bits=bits,
            evidence_type="observed", evidence_ref=reference, observed_at=observed,
            curve=curve,
            notes="Public certificate metadata only. Subject-key purpose requires context; this does not identify TLS negotiated key exchange or prove deployed use." + (f" Public EC key curve: {curve}. EC key type alone does not establish ECDSA or ECDH use." if curve else ""),
        ))
        signature_algorithm = signature_oids.get(cert.signature_algorithm_oid.dotted_string, "unknown")
        records.append(new_asset(
            id=_stable_id(rel, f"certificate-{index}-signature"), name=f"{rel} - certificate {index + 1} issuer signature",
            asset_type="pki", location=rel, algorithm=signature_algorithm, purpose="signature",
            evidence_type="observed", evidence_ref=reference, observed_at=observed,
            notes=f"Certificate signature algorithm OID {cert.signature_algorithm_oid.dotted_string}. Certificate signature was identified, not cryptographically verified. Issuer key size is not inferred from the subject key.",
        ))
        try:
            hash_name = cert.signature_hash_algorithm.name if cert.signature_hash_algorithm else None
        except (ValueError, TypeError, NotImplementedError, UnsupportedAlgorithm):
            hash_name = None
        if hash_name in ("sha1", "md5"):
            records.append(new_asset(
                id=_stable_id(rel, f"certificate-{index}-signature-hash"), name=f"{rel} - certificate {index + 1} legacy signature hash",
                asset_type="pki", location=rel, algorithm="SHA-1" if hash_name == "sha1" else "MD5", purpose="signature",
                evidence_type="observed", evidence_ref=reference, observed_at=observed,
                notes="Legacy hash in a certificate signature. Trust-chain validity and deployed use need separate verification.",
            ))
    return records, None


def scan_path(root_path: str | Path, *, max_files: int = 5000, max_bytes: int = 2 * 1024 * 1024,
              organization: str = "", mode: str = "internal") -> dict:
    """Read bounded regular files beneath an explicit directory; never follow links."""
    if max_files < 1 or max_files > 100000 or max_bytes < 128 or max_bytes > 20 * 1024 * 1024:
        raise ValueError("max_files must be 1..100000 and max_bytes must be 128..20971520.")
    requested = Path(root_path).expanduser()
    if requested.is_symlink():
        raise ValueError("Scan root must not be a symbolic link.")
    root = requested.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Scan root must be a directory.")
    document = new_document(organization, mode)
    document["engagement"]["scope"] = f"Local bounded scan of directory: {root.name}"
    now = utc_now()
    counts = {name: 0 for name in ("files_considered", "files_read", "source_files", "certificates_parsed", "unsupported", "oversized", "symlinks", "excluded_directories", "inaccessible", "private_key_containers", "archive_files", "opaque_files")}
    skipped = []
    limit_reached = False
    asset_limit_reached = False

    def add_records(records):
        nonlocal asset_limit_reached
        remaining = MAX_ITEMS - len(document["assets"])
        if len(records) > remaining:
            asset_limit_reached = True
        document["assets"].extend(records[:remaining])

    def skip(path, reason):
        if len(skipped) < 250:
            skipped.append({"location": str(path), "reason": reason})

    def on_walk_error(error):
        counts["inaccessible"] += 1
        try:
            rel = str(Path(error.filename).relative_to(root))
        except (ValueError, TypeError):
            rel = "[directory]"
        skip(rel, "directory_inaccessible")

    for current, directories, names in os.walk(root, followlinks=False, onerror=on_walk_error):
        current_path = Path(current)
        kept = []
        for name in sorted(directories):
            p = current_path / name
            if p.is_symlink():
                counts["symlinks"] += 1
                skip(p.relative_to(root), "directory_symlink")
            elif name in EXCLUDED_DIRS or name.startswith("."):
                counts["excluded_directories"] += 1
                skip(p.relative_to(root), "excluded_directory")
            else:
                kept.append(name)
        directories[:] = kept
        for name in sorted(names):
            if len(document["assets"]) >= MAX_ITEMS:
                asset_limit_reached = True
                break
            if counts["files_considered"] >= max_files:
                limit_reached = True
                break
            path = current_path / name
            rel = path.relative_to(root).as_posix()
            counts["files_considered"] += 1
            try:
                info = path.lstat()
                if stat.S_ISLNK(info.st_mode):
                    counts["symlinks"] += 1
                    skip(rel, "file_symlink")
                    continue
                if not stat.S_ISREG(info.st_mode):
                    counts["unsupported"] += 1
                    skip(rel, "not_regular_file")
                    continue
                if info.st_size > max_bytes:
                    counts["oversized"] += 1
                    skip(rel, "file_size_limit")
                    continue
                suffix = path.suffix.lower()
                if suffix in ARCHIVE_EXTENSIONS:
                    counts["archive_files"] += 1
                    skip(rel, "archive_not_extracted")
                    continue
                if suffix not in TEXT_EXTENSIONS | CERT_EXTENSIONS | {".pdf"}:
                    counts["unsupported"] += 1
                    skip(rel, "unsupported_extension")
                    continue
                # O_NOFOLLOW also protects the open against a link swapped after lstat.
                flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
                descriptor = os.open(path, flags)
                with os.fdopen(descriptor, "rb") as handle:
                    opened = os.fstat(handle.fileno())
                    if not stat.S_ISREG(opened.st_mode) or (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino):
                        counts["inaccessible"] += 1
                        skip(rel, "file_changed_during_scan")
                        continue
                    first = handle.read(min(4096, max_bytes + 1))
                    if PRIVATE_MARKER.search(first):
                        counts["files_read"] += 1
                        counts["private_key_containers"] += 1
                        add_records([new_asset(
                            id=_stable_id(rel, "private-key-marker"), name=f"{rel} - private key container marker",
                            asset_type="pki", location=rel, algorithm="unknown", evidence_type="observed",
                            evidence_ref=f"{rel}#private-key-marker", observed_at=now,
                            notes="A private-key container marker was observed. No key values were parsed, copied, or assessed. Establish owner and dependencies through the key-management system.",
                        )])
                        continue
                    data = first + handle.read(max_bytes + 1 - len(first))
                if len(data) > max_bytes:
                    counts["oversized"] += 1
                    skip(rel, "file_grew_beyond_limit")
                    continue
                counts["files_read"] += 1
                if suffix in CERT_EXTENSIONS:
                    records, issue = _certificate_records(data, rel, now)
                    if issue:
                        counts["unsupported"] += 1
                        skip(rel, issue)
                    else:
                        counts["certificates_parsed"] += 1
                        add_records(records)
                elif suffix == ".pdf":
                    counts["opaque_files"] += 1
                    if data.startswith(b"%PDF") and re.search(br"/Encrypt(?:\s|/|<|\d)", data):
                        add_records([new_asset(
                            id=_stable_id(rel, "pdf-encryption-lead"), name=f"{rel} - PDF encryption dictionary lead",
                            asset_type="storage", location=rel, algorithm="unknown", evidence_type="inferred",
                            evidence_ref=f"{rel}#pdf-encryption-marker", observed_at=now,
                            notes="An encryption marker was found in a bounded PDF read. This is not a PDF parser and does not establish algorithm, confidentiality, or password protection. Inspect with a supported PDF tool.",
                        )])
                    skip(rel, "pdf_requires_format_specific_inspection")
                else:
                    if b"\x00" in data:
                        counts["unsupported"] += 1
                        skip(rel, "binary_content")
                    else:
                        try:
                            data.decode("utf-8-sig")
                        except UnicodeDecodeError:
                            counts["unsupported"] += 1
                            skip(rel, "unsupported_text_encoding")
                            continue
                        counts["source_files"] += 1
                        add_records(_source_records(data, rel, now))
            except OSError:
                counts["inaccessible"] += 1
                skip(rel, "file_inaccessible")
        if limit_reached or asset_limit_reached:
            break
    document["collector"] = {
        "name": "r7-pqc scan-path", "version": "0.1.0", "collected_at": now,
        "limits": {"max_files": max_files, "max_bytes_per_file": max_bytes}, "counts": counts,
        "file_limit_reached": limit_reached, "skipped_examples": skipped,
        "asset_limit_reached": asset_limit_reached,
        "notice": "Local metadata and source-reference discovery only. No network probes, archive extraction, decryption, or source excerpts. An empty result does not prove absence of cryptography.",
    }
    for row in document["coverage"]:
        if row["surface"] == "Applications and configuration":
            row.update(status="partial", method="Bounded UTF-8 source/configuration token scan", evidence_ref="collector.counts",
                       limitations="Only supported file types inside the explicit root were inspected. Comments and unused code can match. Runtime and historical-data use remain unverified.")
        elif row["surface"] == "PKI and certificates":
            row.update(status="partial" if counts["certificates_parsed"] else "not_assessed", method="Optional local public certificate metadata parser", evidence_ref="collector.counts",
                       limitations="No trust-chain verification, deployed-service probing, certificate-store enumeration, or private-key parsing.")
    return document
