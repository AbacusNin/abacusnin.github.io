# R7 PQC browser workbench

The browser application is an operational companion to the PQC-Starch buyer workbook. It manages evidence, cryptographic observations, coverage, and migration actions for internal, contracted, and volunteer engagements.

## Run

Serve this directory from a static web server or publish it beneath a GitHub Pages path. All asset URLs are relative. No framework build, remote library, account, or backend is needed.

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory web
```

Open `http://127.0.0.1:8765/`. The root project generates `web/policy.js` from the shared `policy/policy.json`; retain it beside `index.html`, `app.js`, and `style.css`. If the policy is unavailable, the app shows an error and returns evidence gaps instead of successful classifications.

## Workflow

1. Define the engagement, accountable owner, scope, authorization reference, and applicable policy profile.
2. Review scope and coverage. Default entries start as **not assessed**.
3. Add cryptographic observations or import a version 1.0 inventory from the local collector. Use one record for each cryptographic purpose; a certificate signature and a negotiated key exchange are different observations.
4. Review the deterministic assessment and its reasons. Priorities identify investigation/planning work; no result certifies a system.
5. Assign migration actions, owners, target dates, and evidence references.
6. Export JSON to retain the entire editable engagement. CSV contains the asset inventory and assessment fields only. Print produces a client report.

The fictional Harbor Lantern example contains no real systems or evidence. Loading it replaces the current in-memory engagement after confirmation.

## Data handling

Assessment data remains in browser memory unless the operator exports or prints it. There is no localStorage, IndexedDB, telemetry, remote code, client-side network request, or automatic upload. Hosting may log page visits. Refreshing or closing the tab discards unsaved work. A `beforeunload` warning is a convenience, not a persistence guarantee.

Keep sensitive evidence in the organization's approved evidence store. Record nonsecret IDs or locators. Do not paste private keys, passwords, plaintext data, or classified information into this public-hosted tool. For a restricted environment, deploy a reviewed copy to an approved internal static host with an appropriate origin and policies.

The local-only design does not replace an assessment of the browser, hosting origin, endpoint security, or organizational handling requirements. Exports may still contain sensitive asset names or network locations; review them before sharing.

## Import safeguards and interoperability

- JSON schema version `1.0`; required fields and enumerations match the Python package.
- Imports are limited to 10 MiB, 10,000 rows per register, 20,000 characters per required string, and 64 nesting levels.
- Duplicate JSON properties, non-finite numbers, invalid dates, duplicate record IDs, dangling action-to-asset or dependency references, and self dependencies are rejected.
- Invalid imports preserve the current engagement.
- Unknown extension properties survive JSON round trips. Edit operations preserve unknown properties on existing records.
- Imported text is rendered using DOM text nodes. Only HTTP(S) source URLs become clickable.
- CSV cells are quoted and potential spreadsheet formulas receive a leading apostrophe.
- Destructive imports, clear, demo replacement, and record deletion require confirmation. Deleting an asset removes its links from action and dependency records; renaming its ID updates those links.

The application exposes pure helpers as `R7PQC` in a browser and as CommonJS exports for local verification: `validateDocument`, `parseDocument`, `normalizeAlgorithm`, `assessAsset`, `safeCsv`, `exportCsv`, `newDocument`, and `newAsset`.

## Assessment limits

The workbench does not perform network probing, traffic monitoring, certificate issuance, signing, key rotation, or data re-encryption. It does not infer TLS key establishment from a certificate or treat a declared algorithm as observed deployment. Missing evidence remains an open gap.

The NSS profile adds parameter-specific review messages; it is not a compliance engine. General enterprise assessments do not inherit NSS deadlines. Quantum-horizon arithmetic uses only explicitly supplied values and is labeled scenario planning, never a prediction of quantum arrival.

The operating-method panel maps the six actions in NSA's December 2026 advisory to records and evidence. The organization remains responsible for validating applicability, current authority, supported product behavior, authorization, change control, and recovery.

The final website route is `/grc/r7-pqc/`. The operating-method panel links to the fillable PDF runbook, Python wheel, and source bundle under its `downloads/` directory.
