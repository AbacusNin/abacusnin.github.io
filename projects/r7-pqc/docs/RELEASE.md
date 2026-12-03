# Release and handoff

## Prepared release

- Project: R7 PQC
- Distribution/import names: `r7-pqc` / `r7_pqc`
- Initial version: `0.1.0`
- Web route: `/grc/r7-pqc/` in `AbacusNin/abacusnin.github.io`
- Source baseline: 2026-12-03
- Registry publication: not performed by building this distribution
- Software license: MIT, selected by the project owner on December 3, 2026; the package includes the license text and SPDX metadata
- Intended PyPI owner: `AbacusNinja`, selected by the project owner

## Prepared Trusted Publisher

The repository contains a manual workflow at `.github/workflows/r7-pqc-publish.yml`; the complete project source also includes its copy under `release/`. It builds and tests the package, checks distribution metadata, and installs the result. Publishing is disabled by default. A production publish requires `publish=true`, the `main` branch, and a matching configured PyPI publisher. Only the publish job receives permission to request an OIDC token; it uses the artifacts from the build job. The workflow contains no API key.

While signed into PyPI as `AbacusNinja`, use these exact pending-publisher values for a new project:

| Field | Value |
|---|---|
| PyPI project name | `r7-pqc` |
| GitHub owner | `AbacusNin` |
| Repository | `abacusnin.github.io` |
| Workflow filename | `r7-pqc-publish.yml` |
| Environment | `r7-pqc-pypi` |

The PyPI account name and GitHub owner are intentionally different. Configure the GitHub environment's deployment branch and reviewer restrictions to match the owner's release process. Registering the publisher authorizes this workflow to release the named package; it requires the account owner's approval. A pending publisher does not reserve the package name. See PyPI's [new-project instructions](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) and [publishing instructions](https://docs.pypi.org/trusted-publishers/using-a-publisher/).

Run the workflow first with `publish=false` to validate the GitHub build. Once the publisher is registered and the exact release is approved, run it from `main` with `expected_version=0.1.0` and `publish=true`. Verify the completed publication and registry installation before replacing the local-wheel instructions with a PyPI installation claim.

## Before a public PyPI release

1. Confirm the release retains the selected MIT license text and matching package metadata. The core relies on Python's standard library; the optional external certificate parser retains its own upstream license.
2. Confirm the name can be registered to the owner's PyPI account. Search-engine absence does not reserve a name or prove availability.
3. Select the source repository/workflow that will own releases. If adopting Trusted Publishing, configure the exact GitHub owner, repository, workflow and protected environment in PyPI. Do not place API tokens in the website, source, JSON engagement data or chat.
4. Build wheel and source distribution from the same reviewed revision. Install the wheel in a fresh environment; run CLI help, sample validation, assessment, report and optional certificate checks.
5. Exercise TestPyPI first when appropriate, then perform an explicitly authorized production release. Verify the returned project/version and install from that registry before describing the package as published.
6. Record package hashes, source commit, test results, dependency versions, maintainer contact, vulnerability-reporting path, and release notes.

## GitHub Pages

Deploy only static application files, fictional examples, and public documentation. Never commit real engagement inventories, scan output, client identifiers, screenshots, credentials, private keys, or completed runbooks. The prepared source bundle and blank forms contain no client evidence.

Use relative URLs and no external code. Preserve the portfolio's existing routes and navigation. Validate the nested route and the download links after deployment. A PR or commit is not evidence of a successful Pages deployment; record the actual build/deployment result or identify that remaining verification explicitly.

## Development roadmap

| Release track | Work | Acceptance criterion |
|---|---|---|
| 0.1 | Local indicators, public certificates, evidence-led inventory, browser review, runbook | Round-trip interoperability, bounded collection, evidence labels, and fillable-form checks pass |
| 0.2 | Import adapters for testssl/SSH and approved platform inventories | Preserve observed vs supported distinction, schema versions, source provenance and skipped fields |
| 0.3 | Read-only cloud/KMS, endpoint and backup metadata collectors | Explicit scoped credentials, tenant isolation, no key material, object/history coverage limitations |
| 0.4 | Continuous monitoring input and case lifecycle | Sensor coverage and freshness measured; alerts correlate to inventory and have an owner |
| Later | Product-specific migration orchestration | Vendor-supported playbooks, backups, approval, rollback, compatibility and post-change proof per product |

The roadmap is proposed development work, not a list of capabilities delivered in version 0.1.
