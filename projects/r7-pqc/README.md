# R7 PQC

R7 PQC is an evidence-led workbench for cryptographic discovery and migration planning. It gives internal teams, contracted assessors, and volunteers a common inventory, an explainable triage process, and a fillable engagement runbook.

The project complements [PQC-Starch](https://abacusnin.github.io/PQC-Starch/), Chadwick Powell's buyer workbook. PQC-Starch helps examine supplier claims before acquisition. R7 PQC helps organize evidence about existing systems and their migration work.

## What version 0.1.0 does

- Creates and validates an engagement inventory in JSON.
- Performs a bounded, local scan of selected source/configuration files for cryptographic indicators.
- Optionally reads public X.509 certificates and records their public-key and signature algorithms separately.
- Records evidence quality, coverage gaps, asset ownership, confidentiality lifetime, hardware constraints, and migration actions.
- Separates classical legacy review, quantum-vulnerable public-key dependencies, symmetric protection review, PQC candidates, and unknown evidence.
- Provides a browser workbench for reviewing/editing records and exporting JSON, CSV, and a printable report.
- Provides a fillable PDF runbook covering authorization, the six NSA actions, testing, migration, residual monitoring, and client acceptance.

The browser application has no assessment upload endpoint or analytics. Assessment data is held in the browser session unless the user exports it. GitHub Pages may log visits; a public hosted application is not an approved repository for sensitive evidence. Use the reviewed local copy in the organization's approved environment when required.

## Capability boundaries

The initial collector is a discovery aid. A source-code token is an inference, a certificate is evidence about that certificate, and a vendor statement is a declaration. None independently proves runtime use, end-to-end PQC, approved implementation, or CNSA compliance.

Version 0.1.0 does not perform active network probing, continuous traffic monitoring, cloud-tenant inventory, decryption, key rotation, re-encryption, certificate issuance, or production changes. Those procedures are in the runbook for appropriately scoped operator work. Imported observations must identify their collection method, time, limitations, and evidence reference.

R7 PQC does not certify systems, issue a compliance score, predict the arrival of a cryptographically relevant quantum computer, or claim NSA endorsement. Its P1/P2/P3 labels prioritize investigation and planning rather than asserting exploitation or a confirmed vulnerability.

## Install the prepared distribution

Use the wheel supplied with this release:

```bash
python -m venv .venv
# Activate the virtual environment using the command for your operating system.
python -m pip install ./dist/r7_pqc-0.1.0-py3-none-any.whl
r7-pqc --help
```

For a wheel downloaded separately into the current directory, omit `dist/`. For optional public-certificate parsing, install the package's `certificates` extra in an environment with approved dependency access. See [CLI.md](docs/CLI.md) for the exact supported commands, scan bounds, evidence handling, and examples. Until a public release is confirmed, do not assume `pip install r7-pqc` retrieves this project.

## Browser application

The static application is in `web/`. Serve that directory using a local static server, or publish it as a nested GitHub Pages path. It uses relative asset paths and no external libraries. The portfolio route is `https://abacusnin.github.io/grc/r7-pqc/`.

Run `python scripts/prepare_release.py` from a complete project checkout to synchronize the shared browser policy, prepare the full source ZIP, and populate `web/downloads/`. The website files and the Python package share one versioned policy. The Python wheel is the installable package; `R7_PQC_Source.zip` is the complete development and documentation bundle.

Use a blank engagement for real work. The demo contains fictional examples. Export a JSON backup before closing the page or replacing the current engagement. JSON is the interchange format; CSV is a reporting export, not the complete engagement backup.

## Read the operating method

- [Comprehensive fillable runbook](docs/R7_PQC_Comprehensive_Runbook.pdf): research/workflow revision 0.2, 44 pages and 361 fields, with NSA/CISA/NIST procedures and worksheets for AWS, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle. This extends the manual operating method; executable capabilities remain at 0.1.0.

- [Methodology](docs/METHODOLOGY.md): internal operations and repeatable service delivery.
- [Runbook](docs/RUNBOOK.md): procedures and completion criteria.
- [Fillable runbook](docs/R7_PQC_Runbook.pdf): interactive engagement worksheets.
- [Source register](docs/SOURCES.md): authority, scope, version, and review date.
- [Release checklist](docs/RELEASE.md): package publication and deployment gates.

## Policy and applicability

`policy/policy.json` defines the versioned triage policy. The browser and Python package use the same policy content and are checked for consistent results. The policy is a limited triage implementation, not a complete executable CNSA specification.

Select `general`, `nss`, or `undetermined` explicitly. NSS-specific parameter requirements and milestones are not universal private-sector requirements. A government customer, CUI, or a defense contract alone should not be used by the tool to infer NSS status. Record the responsible authority's applicability decision.

The source baseline was checked on December 3, 2026. The main advisory is NSA PP-26-4956, *Immediate Actions to Push Toward Post-Quantum*, December 2026, version 1.0. Its seven-page PDF was supplied by the project owner and reviewed in full. Related guidance includes the October 2026 CNSA FAQ v2.2, RFC 10024, and the still-draft CNSA TLS profile revision 06. Recheck standards and organizational requirements before production changes.

## Development

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Use `pyproject.toml` to build a wheel and source distribution with a supported PEP 517 build frontend. The initial runtime checks are documented in `docs/VALIDATION.md`. Optional integrations must not silently upgrade inferred evidence to observed evidence.

## Publication and licensing status

R7 PQC is licensed under the [MIT License](LICENSE), selected by the project owner on December 3, 2026. Public PyPI publication is separate from building an installable distribution. The owning PyPI account and publishing configuration must be established before registry release. See [RELEASE.md](docs/RELEASE.md).
