# R7 PQC command-line package

R7 PQC is a local evidence collector and migration triage tool. Its JSON inventory interoperates with the browser workbench. Version 0.1.0 is an initial working release, not a security certification or an enterprise-wide discovery agent.

## Installation

Install the supplied wheel in a virtual environment:

```bash
python -m venv .venv
# Linux/macOS:
. .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install ./dist/r7_pqc-0.1.0-py3-none-any.whl
```

Optional public-certificate parsing uses the maintained `cryptography` package:

```bash
python -m pip install './dist/r7_pqc-0.1.0-py3-none-any.whl[certificates]'
```

These instructions install local build artifacts licensed under MIT. A package named `r7-pqc` has not been published to PyPI by this delivery. Establish the owning PyPI account and configure publishing separately before publishing.

## Start an engagement

```bash
r7-pqc init --organization "Example Organization" --mode internal --out engagement.json
r7-pqc validate engagement.json
```

Modes are `internal`, `contracted`, and `volunteer`. The policy profile starts as `undetermined`; the operator must establish whether NSS-specific requirements apply. Record authorization, scope, owners, and evidence-handling arrangements in the runbook before collecting client data. The collector itself cannot verify engagement authorization.

## Collect local evidence

```bash
r7-pqc scan-path ./approved-config-export --organization "Example Organization" --mode contracted --out inventory.json
r7-pqc scan-path ./approved-config-export --max-files 2000 --max-bytes 1048576 --out bounded-inventory.json
```

The collector reads only the explicit local directory and supported file types. It uses file count and per-file byte limits, skips symbolic links, ignores hidden and dependency directories, and does not extract archives. Source and configuration matches are labeled **inferred**, because comments, examples, and unused code can contain algorithm names. A line reference is recorded; the source line itself is not copied into the result.

Public certificate parsing is optional. It creates distinct records for a certificate's subject public key and issuer signature. The subject key's purpose remains unknown until contextual evidence establishes it. A certificate does not reveal a TLS connection's negotiated key exchange. Certificate signatures and trust chains are not verified by this collector.

Private-key markers create a metadata lead only. No private key is parsed or exported. The collector does not decrypt files, test passwords, change keys, re-encrypt data, issue certificates, contact targets, or modify the source tree. Output inventory files can still contain sensitive paths, owner details, network names entered by the operator, and evidence references; handle them as engagement records.

### Supported surfaces in 0.1.0

| Surface | Capability | Limit |
|---|---|---|
| UTF-8 source/configuration | Algorithm token leads with relative path and line number | No call-graph or runtime verification; comments can match |
| Public PEM/DER certificates | Subject public-key and issuer-signature metadata | Optional dependency; no store enumeration, chain validation, or network probing |
| Private-key containers | Marker presence only | No private values parsed or copied |
| PDFs | Encryption-marker lead | Not a full PDF parser; algorithm stays unknown |
| Archives/backups | Count and flag for follow-up | No extraction or format-level assessment |
| Network, cloud, hardware, and deployed systems | Manual evidence import via complete JSON records | No native connectors or active probes in this release |

Review `collector.counts`, `collector.file_limit_reached`, and `collector.skipped_examples` after every scan. Skipped examples are capped at 250 entries. Unsupported, oversized, unreadable, binary, and excluded content does not count as inspected. An empty result does not establish absence of cryptography. The output explicitly leaves unassessed surfaces visible.

## Assess and report

```bash
r7-pqc assess inventory.json --out triage.json
r7-pqc report inventory.json --out review.md
r7-pqc export-csv inventory.json --out assets.csv
```

`inventory.json` is the editable interchange document to import into the browser. `triage.json` is a separate derived report. It deliberately does not overwrite evidence or migration status. `review.md` is a readable engagement report. The CSV is an asset/report table with spreadsheet-formula neutralization; JSON is the lossless interchange format.

Outputs are created exclusively by default; use `--force` to replace an existing output file. Derived reports cannot overwrite the input inventory. Parent directories must already exist.

## Triage interpretation

- **Legacy review:** a legacy algorithm or signature hash requires contextual confirmation and a supported replacement plan.
- **Quantum migration dependency:** classical public-key cryptography needs migration planning. This label does not claim a practical cryptanalytic break today.
- **PQC candidate:** a recognized algorithm requires verification of parameters, implementation, protocol integration, deployment, and applicable profile.
- **Symmetric dependency review:** inspect key protection, mode, key establishment, and retained copies. AES-128 is not automatically broken.
- **Context review:** purpose or parameters need clarification.
- **Evidence gap:** missing/unrecognized algorithm or unusable evidence; never a pass.

P1/P2/P3 are explainable planning priorities, not vulnerability severity, compliance scores, or quantum-readiness percentages. P1 marks first-wave investigation or planning. Evidence confidence remains independent of cryptographic category. A vendor roadmap, a configuration setting, and a negotiated runtime observation are different kinds of evidence.

If a user supplies a quantum scenario horizon, the confidentiality triage rule compares `confidentiality_years + migration_years >= quantum_horizon_years`. Blank values remain unknown. This is scenario arithmetic, not a predicted arrival date; it applies to confidentiality dependencies, not signature lifetimes.

For the NSS profile, the tool calls out reviewed CNSA parameter distinctions. It never establishes CNSA compliance or FIPS validation from an algorithm name. NSS applicability, product validation, permitted implementation, and authoritative deadlines require separate evidence.

## Schema and extensions

The canonical schema is `policy/schema.json`. The required version is `1.0`; dates use ISO formats, unknown numbers are `null`, and record IDs are unique. Extension properties are preserved, but nonfinite numbers, duplicate JSON keys, oversized input files, excessive nesting, invalid dates, and broken action references are rejected. Schema validation checks structure, not the truth of recorded evidence.

The policy lives in `policy/policy.json` and is packaged at `r7_pqc/data/policy.json`. Keep those copies synchronized when changing policy, then run Python/frontend parity checks. A policy change is not a finding unless applied to evidence in its relevant context.

## Verification and development

The no-isolation build commands below require `setuptools>=77` and `wheel` in the build environment. A PEP 517 frontend may instead provision the build requirements declared in `pyproject.toml`. The source ZIP contains the complete browser application, documentation, examples, and prepared distributions; the Python source distribution also includes the project sources and documentation for rebuilding.

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python scripts/verify_frontend.py
python -m pip wheel . --no-deps --no-build-isolation --wheel-dir dist
python -c "from setuptools.build_meta import build_sdist; build_sdist('dist')"
```

Tests exercise evidence gaps, role-aware classification, NSS parameter messages, missing scenario values, import validation, local collection bounds, private-key content omission, symlink exclusion, safe exports, and command-line workflows. They do not establish production coverage or validate any client's cryptographic implementation.

## References

- NIST: [Migration to post-quantum cryptography](https://www.nccoe.nist.gov/applied-cryptography/migration-to-pqc).
- NSA: [Immediate Actions to Push Toward Post-Quantum, December 2026](https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF).
- NIST: [Post-quantum cryptography project](https://csrc.nist.gov/projects/post-quantum-cryptography).
- PyCA: [X.509 reference](https://cryptography.io/en/latest/x509/reference/).

The wider methodology and fillable runbook define engagement authorization, manual collection, migration execution, recovery validation, and handover. This package implements the local discovery and reporting portion.
