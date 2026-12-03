# R7 PQC 0.1.0 validation record

Assessment date: December 3, 2026. All functional tests used synthetic examples, temporary fixtures, or the blank runbook. No client or production estate was scanned.

## Package and shared policy

- 25 Python unittest cases passed under Python 3.12.
- The cases cover validation, duplicate properties and IDs, nonfinite numbers, evidence gaps, role-aware assessment, planning horizons, NSS parameter gaps, dependency references, bounded local collection, skipped files, symlink exclusion, private-key content omission, public-certificate interpretation, CSV escaping, and CLI output handling.
- A clean virtual environment installed the wheel with `--no-index --no-deps`. Version, fictional inventory validation, local fixture collection, and Markdown reporting worked without the optional certificate parser.
- Optional certificate tests separately exercised parsing in an environment with `cryptography` installed. Certificate subject keys and issuer signatures remained separate observations; an EC subject did not imply ECDSA use.
- The canonical and packaged policy files matched.
- 12 focused frontend checks passed.
- 1,515 exact Python/JavaScript assessment comparisons passed across the final policy's algorithm families, purposes, applicability profiles, evidence categories, and planning inputs.

Reproduce the logic checks from the project root:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python scripts/verify_frontend.py
```

The second command requires Node.js. It performs no network access and sends synthetic fixtures to Node through standard input. Python 3.10+ is declared by the package; the delivery environment exercised Python 3.12 rather than every supported Python version or operating system.

## Browser workflow

The static application was exercised in Chromium through a local preview:

- Blank initial state and explicit unassessed coverage.
- Fictional example loading, inventory and prioritization display.
- Creating a cryptographic record through the form.
- Recognized PQC algorithm with missing evidence retained as an evidence gap.
- User-supplied markup displayed as literal text.
- Coverage and action register navigation.
- JSON export, reimport, and preservation of the added observation and triage results.
- Desktop visual inspection of the inventory layout.

Browser-extension metadata errors were observed in the test environment; they were associated with the extension URL rather than application code. Logic verification does not replace testing an organization's supported browser, printing workflow, accessibility requirements, or deployment environment.

## Fillable runbook

The runbook contains 20 pages and 214 uniquely named AcroForm controls: 164 text fields, 34 choice fields, and 16 checkboxes. `docs/runbook-fields.json` records the fields, page positions, choices, defaults, and relevant inventory mappings. PDF fields are independent worksheet entries; there is no automatic PDF-to-JSON synchronization.

The generator is `scripts/build_runbook.py`. It requires ReportLab; structural verification uses pypdf. The blank original and a separate all-fields-filled sample were checked for canonical field values, page widget values, valid appearances, and unique names. The PDF was rendered for visual review of all pages. Filled test copies are not release artifacts.

## Interpretation and limits

These checks establish specific software behavior and consistency, not completeness of cryptographic discovery, vendor interoperability, validated cryptographic implementation, CNSA compliance, or quantum safety. Source indicators remain inferences. Unsupported, inaccessible, skipped, or unobserved surfaces require separate evidence and explicit coverage records.

The six-action mapping was checked against every page of the supplied NSA PP-26-4956 PDF. Related requirements were recorded with their own scope, dates, and status. The browser and CLI use an intentionally limited triage policy; they do not encode all applicable cryptographic requirements.
