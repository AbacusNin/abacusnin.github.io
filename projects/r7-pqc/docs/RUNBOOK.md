# R7 PQC - Operational Runbook

Version 0.1.0 | Source review: 2026-12-03 | Prepared for Chadwick Powell

This is the complete text companion to the interactive 20-page PDF. Light blue PDF controls are real text fields, selectors and checkboxes.

The operational method is broader than v0.1. The tool organizes and assesses evidence and performs bounded local discovery; it does not actively scan networks, change keys, re-encrypt data or provide live sensors.


## 01. Operational runbook

Cryptographic discovery, migration planning and evidence-based verification

Prepared for Chadwick Powell  |  Internal, contracted and volunteer engagements

> **Purpose** Find cryptographic dependencies, establish their actual use, plan supported changes, and verify the resulting behavior. Maintain the distinction between observed evidence, vendor statements and unresolved questions.


### Start a controlled record

- **Engagement ID:** [entry] (schema: engagement.id)
- **Organization:** [entry] (schema: engagement.organization)

- **Accountable owner:** [entry] (schema: engagement.owner)
- **Engagement mode:** internal / contracted / volunteer (schema: engagement.mode)

- **Assessment date (YYYY-MM-DD):** [entry] (schema: engagement.assessment_date)
- **Applicable profile:** undetermined / general / nss (schema: engagement.profile)


### Use the runbook

1. Scope first. Complete pages 2-3 before collection. 2. Establish coverage. Use pages 4-6 to organize findings. 3. Follow each dependency. Complete the technical worksheets on pages 7-11. 4. Plan and verify. Use pages 12-16 before closing work. 5. Hand over. Finish pages 17-20 and attach the evidence register.

| Pages | Use |
| --- | --- |
| 2-4 | Authority, applicability and the six NSA actions |
| 5-11 | Discovery, evidence and technical dependency worksheets |
| 12-16 | Priority waves, change control, testing and residual risk |
| 17-20 | Closeout, reusable records, tool workflow and sources |

The light blue areas are fillable. Use short entries and evidence references; attach longer records using stable IDs. Save a new copy for each engagement. Copy reusable record pages as separate files with distinct record IDs. PDF fields are not automatically synchronized with the workbench.

Capability boundary: v0.1 organizes evidence and performs bounded local discovery. Active network testing, production changes, key operations, re-encryption and live sensors require separately authorized tools and workflows. This operating method is not a certification or agency endorsement.


## 02. Engagement and scope

Complete before discovery. Authority follows the asset and the agreed activity.

INPUTS  Sponsor, asset owners, proposed targets, requested activities and evidence-handling rules.

01  Identify who can authorize each asset. For internal work, use the sponsor and system-owner process. For contracted work, bind scope to the engagement agreement. For volunteer work, obtain an accountable organization's authorization; goodwill does not extend technical scope.

02  Record targets, exclusions, methods, windows, contacts and stop conditions. Treat new domains, certificate names, connected tenants and supplier systems as leads until separately scoped.

03  Agree who may view evidence, where completed records are stored, when they expire, and how incidents or accidental sensitive-data exposure are escalated.

OUTPUTS  An approved scope record and a collection plan tied to named owners.

EXIT CRITERIA  Authority is documented, methods are bounded, and an emergency contact is reachable.

- **Authorization / agreement reference:** [entry] (schema: engagement.authorization_ref)
- **Authorizing person and role:** [entry]

- **Explicit targets, tenants, paths and allowed methods:** [entry] (schema: engagement.scope)

- **Exclusions and third-party boundaries:** [entry]

- **Approved window and timezone:** [entry]
- **Stop / incident contact and channel:** [entry]

- **Stop conditions and escalation procedure:** [entry]

- **Evidence location, access, retention and deletion owner:** [entry]

- [ ] Scope approved
- [ ] Contact confirmed
- [ ] Methods agreed
- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 03. Applicability and baseline

Record the governing policy before translating an observation into a finding.

INPUTS  System designation, contractual requirements, organizational standards and authoritative guidance.

01  Choose general, NSS or undetermined. CUI handling or defense-sector work alone does not establish NSS status. Obtain the responsible authority's determination and record its basis.

02  Select the policy version and distinguish requirements from advisory planning goals. Keep NIST-standardized algorithms separate from the narrower CNSA-approved set and applicable product/profile validation.

03  Recheck source versions at kickoff and before a change. Record qualifications, exceptions and the person who resolves ambiguous requirements.

OUTPUTS  A cited baseline with applicable milestones and unresolved applicability questions.

EXIT CRITERIA  The owner accepts the baseline, or uncertain applicability remains visibly unresolved.

Sources: [S01 p1, pp6-7]; [S02 pp6-8, 17-22]; [S03 footnote 4].

| NSS milestone | Meaning and qualification |
| --- | --- |
| 2027-01-01 | CNSA 2.0 required for new NSS acquisitions; apply the FAQ's profile and conditional deployment qualifications. |
| 2030-12-31 | Phase out equipment/services unable to support CNSA 2.0 unless an exception is granted; plan fielded-equipment transition. |
| 2031-12-31 | CNSA 2.0 mandated for use, unless otherwise noted. Track remaining non-QR dependencies. |

- **Profile:** undetermined / general / nss (schema: engagement.profile)
- **Decision authority:** [entry]
- **Source review date:** [entry]

- **Policy / contract / designation and evidence reference:** [entry]

- **Applicable dates, exceptions and unresolved questions:** [entry]

> **Use dates in context** NSS milestones are not universal enterprise deadlines. The vendor guide's 2030 references reflect ASD planning objectives and require jurisdiction-specific application. [S02; S03]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 04. Six-action crosswalk

NSA PP-26-4956, December 2026, version 1.0. Exact action headings below.

INPUTS  Approved scope and baseline. ACTIONS  Assign an owner to each applicable action, link its assets and evidence, and open mitigation records for blocked dependencies. OUTPUTS  A complete action register. EXIT  Each action is assigned, evidenced or explicitly out of scope.

| NSA action [S01] | Runbook evidence and destination |
| --- | --- |
| 1. Inventory where cryptography is currently used - p1 | Coverage and asset records; algorithm purpose, product/version, owner and actual use. Pages 5-6. |
| 2. Move TLS services to TLS 1.3 with approved crypto profiles - p2 | Separate protocol, cipher, key exchange and authentication evidence; fallback and termination paths. Page 7. |
| 3. Stand up PQC Certificate Authorities and roots of trust - p2 | CA ownership, trust dependencies and a staged trust deployment plan. Page 8. |
| 4. Replace or reconfigure certificates, PKI, and code signing - p3 | Credential reissue, signer/verifier compatibility and controlled retirement of prior trust. Pages 8-9. |
| 5. Update and upgrade software and firmware to enable PQC - pp3-4 | Versioned vendor support, test evidence and enabled approved configuration. Pages 11, 13-14. |
| 6. Triage non-upgradable systems and add live detection for residual weak cryptography - p4 | Containment, detection ownership, POA&M and follow-up validation. Pages 15-16. |

- **Crosswalk owner:** [entry]
- **Review date:** [entry]

- **Excluded / blocked actions and linked mitigation IDs:** [entry]

> **Follow the dependency** TLS migration does not replace firmware trust, and modern storage settings do not prove historical objects were migrated. Link those workstreams through asset and action IDs.

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 05. Discovery and coverage

Define the denominator. A clean report is meaningful only within known coverage.

INPUTS  Approved asset lists, network/service inventories, identity systems, repositories, storage and backup catalogs.

01  Build coverage rows for services, hosts, applications, certificates, PKI, firmware, cloud storage, databases, backups and offline assets. Identify the owner and available method.

02  Collect existing configuration exports, supported metadata, inventories and approved scanner results. The v0.1 local scan yields bounded leads; active probes and authenticated platform queries are separate work.

03  Mark surfaces assessed, partial, not assessed or excluded. Record skipped paths, inaccessible systems, unsupported formats, sampling limits and observation windows. Reconcile conflicting evidence before closing gaps.

OUTPUTS  A coverage register and prioritized collection gaps linked to assets.

EXIT CRITERIA  Each in-scope surface has a method, status and limitation; unknowns remain counted.

Sources: [S01 action 1]; [S03 inventory and vendor-dependency sections].


### Repeat a row for each surface

- **1. Surface / asset group:** [entry]
- **Coverage status:** not_assessed / partial / assessed / excluded

- **Method and evidence reference:** [entry]
- **Limitations / missing coverage:** [entry]

- **2. Surface / asset group:** [entry]
- **Coverage status:** not_assessed / partial / assessed / excluded

- **Method and evidence reference:** [entry]
- **Limitations / missing coverage:** [entry]

- **3. Surface / asset group:** [entry]
- **Coverage status:** not_assessed / partial / assessed / excluded

- **Method and evidence reference:** [entry]
- **Limitations / missing coverage:** [entry]

- **Gap owner / next collection date:** [entry]
- **Full coverage-register reference:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 06. Asset and evidence record

One cryptographic purpose per record; link records that belong to the same system.

INPUTS  A candidate dependency, its owner and source evidence.

01  Record algorithm, parameters and purpose. A data-encryption key and the public-key mechanism protecting it are separate dependencies. Use linked records for certificate public keys and issuer signatures.

02  Label evidence observed, configured, declared, inferred or unknown. Observed behavior is specific to a path/time; configuration shows intent, vendor claims show stated capability, and source matches are leads.

03  Record stable references, dates and limitations. Verify inferred matches with the owner. Store no private keys, credentials, plaintext or raw source lines in workbench findings.

OUTPUTS  A traceable asset record with a clear next verification step.

EXIT CRITERIA  Purpose and provenance are explicit; missing evidence prevents a false pass.

- **Asset record ID:** [entry] (schema: assets[].id)
- **Name / related system ID:** [entry] (schema: assets[].name)

- **Owner:** [entry] (schema: assets[].owner)
- **Location / product / version:** [entry] (schema: assets[].location)

- **Algorithm and parameter set:** [entry] (schema: assets[].algorithm)
- **Purpose:** unknown / key_establishment / signature / data_encryption / key_wrapping / hash / password_hash (schema: assets[].purpose)

- **Key bits / curve / group; do not guess:** [entry]
- **Evidence type:** unknown / observed / configured / declared / inferred (schema: assets[].evidence_type)

- **Evidence reference and observation time:** [entry] (schema: assets[].evidence_ref)

- **Limitations, conflicting evidence and next verification:** [entry]

- **Migration status:** not_started / planned / in_progress / verified / exception (schema: assets[].migration_status)
- **Next action owner / due date:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 07. TLS dependency worksheet

Supported, configured and negotiated are separate states. Record the actual path.

INPUTS  Scoped endpoints, client/server versions, configuration evidence and approved external TLS-tool results.

01  Map client to CDN, load balancer, proxy and origin; record SNI, port, termination points and each protected leg. Observe an approved connection from a known vantage point, then compare negotiated, supported and configured choices.

02  Record protocol, cipher, key-establishment group, certificate key and issuer signature, chain validation and handshake-signature evidence separately. Mark uncollected values unknown. PQ key exchange alone does not prove PQ authentication.

03  Test intended clients, required fallback and rejection behavior in staging. Identify approved interim configurations and unsupported services. IKE group numbers 22-24 must not be treated as TLS group identifiers.

OUTPUTS  A per-path TLS record and compatibility-tested target configuration.

EXIT CRITERIA  Each termination leg is covered or declared a gap; fallback and authentication are verified.

Sources: [S01 action 2 and footnote 2]; [S04]; [S05 work in progress].

- **Endpoint / SNI / port:** [entry]
- **Client, termination path and vantage:** [entry]

- **Supported choices - evidence reference:** [entry]
- **Configured choices - evidence reference:** [entry]

- **Negotiated protocol and symmetric cipher:** [entry]
- **Negotiated group; unknown if not collected:** [entry]

- **Certificate public key and issuer signature:** [entry]
- **Trust chain / hostname / validity result:** [entry]

- **Handshake signature / evidence gap:** [entry]
- **Fallback, peer and denial tests:** [entry]

- **Target / owner / action ID / due date:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 08. PKI and trust transition

Stage verifier trust before issuing credentials that depend on it.

INPUTS  CA hierarchy, trust stores, credential owners, use cases and supported product profiles.

01  Inventory roots, intermediates, templates, issuance/revocation paths and clients. Identify hardware-bound trust and managed providers; obtain supported transition evidence.

02  Design the target hierarchy and interoperability period. Deploy new verifier trust in staging, issue test credentials, validate path building, hostname/purpose constraints and revocation, then expand through an approved canary group.

03  Reissue production credentials in waves. Confirm all dependents accept the new path before retiring old references. Preserve recovery decisions; route credentials that cannot migrate into an exception record.

OUTPUTS  A trust-dependency map with rollout, renewal and retirement owners.

EXIT CRITERIA  Required relying parties validate the intended chain; retirement and recovery gates are satisfied.

Sources: [S01 actions 3-4]; [S02 pp28-30].

> **Classical is still classical** RSA-3072 or P-384 roots cited as interim choices do not become post-quantum. The target must meet the applicable profile and supported trust-chain requirements. [S01 p2]

- **PKI / CA hierarchy ID:** [entry]
- **CA / trust-store owner:** [entry]

- **Current chain and dependent clients:** [entry]
- **Target hierarchy / vendor support:** [entry]

- **Trust deployment, test issuance and canary sequence:** [entry]

- **Old-chain retirement criteria and recovery path:** [entry]

- [ ] Verifier trust tested
- [ ] Reissue path tested
- [ ] Revocation tested
- **Operator / reviewer:** [entry]
- **Date (YYYY-MM-DD):** [entry]
- **Status:** not_started / in_progress / blocked / complete

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 09. Signing and firmware

Follow the signer, verifier and root of trust through the product's full lifetime.

INPUTS  Signing services, update pipelines, devices, secure-boot documentation and vendor roadmaps.

01  Map software, firmware and update signatures to every verifier and boot stage. Record fixed roots, hardware limits, stateful signing dependencies and whether supported updates can change the algorithm.

02  Arrange verifier updates before releasing artifacts signed under the new scheme. Test authentic packages, unauthorized or corrupted packages, mixed-fleet behavior, recovery mode and rollback protection using vendor-approved procedures.

03  Re-sign artifacts you own and are authorized to publish; obtain signed updates from third-party vendors. Stage rollout, verify installation/boot, then retire superseded trust only after dependent devices pass.

OUTPUTS  A signing map, staged update plan and evidence the fleet can consume future updates.

EXIT CRITERIA  Compatibility, recovery and ownership are established; fixed dependencies have replacement plans.

Sources: [S01 actions 3-5, appendix p6]; [S03 hardware and firmware questions].

- **Product / model / firmware revision:** [entry]
- **Signing / fleet owner:** [entry]

- **Signer algorithm and service:** [entry]
- **Verifier / boot stage / trust root:** [entry]

- **Fixed hardware or state-management constraints:** [entry]

- **Verifier-first rollout and vendor-signed artifact references:** [entry]

- **Recovery, rejection and rollback-protection evidence:** [entry]

- **Replacement / update action ID and due date:** [entry]

- [ ] Staging passed
- [ ] Recovery passed
- [ ] Owner accepted
- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 10. Historical data and keys

Current encryption settings are not proof that retained objects have changed.

INPUTS  Data owners, object/container metadata, backup/snapshot catalogs, key IDs and retention requirements.

01  Find active and historical copies: versions, exports, archives, replicas, snapshots and backups. Identify data encryption, key wrapping and password-derived protection separately; do not infer an algorithm from ciphertext appearance.

02  If the data cipher, mode or data key needs replacement, plan supported re-encryption. If only protection of a trustworthy data key needs replacement, supported rewrapping may suffice. Changing defaults or rotating a wrapping key does not prove either operation occurred.

03  Test migration and restoration. Preserve needed decryption keys until retained dependencies migrate or expire under policy. Handle immutable copies through retention and compensating controls; previously exposed copies cannot be recalled by re-encryption.

OUTPUTS  A copy-and-key map, selected migration mechanism and recovery evidence.

EXIT CRITERIA  The owner verifies actual object coverage and restoration before old keys are retired.

Sources: [S07] key rotation; [S08] existing-object defaults. Use platform-specific migration evidence.

- **Data collection / store / owner:** [entry]
- **Versions, backups and retained copies:** [entry]

- **Data cipher / mode / key ID:** [entry]
- **Wrapping / KDF / key version:** [entry]

- **Selected mechanism:** undetermined / re_encrypt_data / rewrap_data_key / provider_migration / retain_and_mitigate
- **Supported method / evidence reference:** [entry]

- **Recovery test, old-key dependencies and retirement gate:** [entry]

- **Migrated / pending copy counts and exception references:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 11. Vendor and hardware readiness

Convert generic assurances into versioned, supportable and testable commitments.

INPUTS  Product inventory, procurement/renewal dates, required profile and vendor technical contacts.

01  Request a current cryptographic inventory or equivalent: purposes, libraries, protocols, parameters, embedded dependencies and fixed trust. Ask which exact version/configuration implements each capability.

02  Confirm supported production availability, update method, hardware replacement, resource needs, validation evidence, licensing, lifecycle and enablement. Distinguish generally available releases from previews and roadmap statements.

03  Record a dated response and owner. Allow time for your tests and staged rollout. Escalate absent evidence, incompatible roadmaps and long-lead replacements into procurement and mitigation plans.

OUTPUTS  A vendor readiness record and a decision on update, replacement or exception.

EXIT CRITERIA  The path is supported and testable, or the gap has an owner and review date.

Source: [S03]. Its 2030 questions reflect ASD planning objectives, not universal deadlines.

- **Vendor / product / version:** [entry]
- **Technical contact / response date:** [entry]

- **Cryptographic inventory / root-of-trust evidence:** [entry]

- **Availability:** unknown / available / roadmap / unavailable (schema: assets[].vendor_status)
- **Supported release / delivery date:** [entry]

- **Hardware, memory, processing and replacement needs:** [entry]

- **Validation scope, module/version/mode and evidence:** [entry]

- **Support/licensing, decision, action owner and next review:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 12. Priority waves and rationale

Use explainable investigation and planning waves, not a compliance percentage.

INPUTS  Findings, coverage gaps, mission impact, exposure, data lifetime and migration lead times.

01  Separate legacy review, quantum migration, symmetric review, contextual review and unknowns. Quantum vulnerability is not a claim of exploitation today; strong symmetric encryption can still depend on vulnerable wrapping or exchange.

02  Choose a wave using exposure, mission impact, fixed hardware, lead time and uncertainty. v0.1 P1 highlights exposed/critical legacy findings, hardware-bound quantum migration, flagged confidentiality scenarios and high-criticality unknowns. Other migration/review gaps are P2; remaining candidates/symmetric review P3.

03  Treat priority as a prompt for an owner decision. For a quantum-horizon scenario, enter every assumption; compare confidentiality years plus migration years with the chosen horizon. This is planning, not a prediction of quantum arrival.

OUTPUTS  An ordered queue with written reasons, owners and dates.

EXIT CRITERIA  Every first-wave item has an actionable reason; unknowns and assumptions remain visible.

- **Asset / action IDs:** [entry]
- **Planning wave:** undetermined / P1 / P2 / P3

- **Mission impact / exposure / dependency breadth:** [entry]

- **Confidentiality years (optional):** [entry]
- **Migration years (optional):** [entry]
- **Chosen horizon years (optional):** [entry]

- **Scenario assumptions; blanks mean unknown, not zero:** [entry]

- **Priority rationale, uncertainty and owner decision:** [entry]

- **Action owner:** [entry]
- **Due date / review trigger:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 13. Migration change plan

Make the proposed change concrete, testable and reversible where possible.

INPUTS  Selected assets, supported vendor procedure, approved target profile and a verified recovery baseline.

01  Document exact before/after behavior and dependent peers, keys, trust stores, data copies and support teams. Choose staging/canary steps and a maintenance window reflecting business impact.

02  Link page 14 acceptance tests. Identify irreversible steps and whether rollback restores security as well as service. Preserve backups, required keys and known-good configuration using approved controls.

03  Name the change authority and operator. Define measurable stop conditions and escalation. Obtain required production approval after the plan, tests and rollback evidence are reviewable.

OUTPUTS  An ordered change package with owners, acceptance criteria and recovery actions.

EXIT CRITERIA  The change authority approves the concrete plan; prerequisites and recovery evidence are complete.

Sources: [S01 actions 4-5]; [S03 implementation questions].

- **Change ID / linked asset IDs:** [entry]
- **Operator / change authority:** [entry]

- **Before / target algorithms, versions and behavior:** [entry]

- **Staging, canary, rollout sequence and dependencies:** [entry]

- **Window and business impact:** [entry]
- **Backup / keys / baseline evidence:** [entry]

- **Stop threshold, recovery action and escalation contact:** [entry]

- **Approval reference and time:** [entry]
- **Acceptance / rollback test reference:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 14. Acceptance and rollback gate

Verify behavior and recoverability. Configuration intent alone cannot close a change.

INPUTS  Approved change package, baseline, representative clients/data and expected results.

01  Test successful approved operation and rejection of disallowed behavior. Include relevant peers, trust validation, signatures, data access, backup restoration and performance; document untested cases.

02  Collect before/after evidence from actual changed paths or objects. Confirm capability is enabled and used. Verify old-data migration separately from new-write defaults and key rotation.

03  Exercise rollback or recovery in staging. Stop when required criteria fail, investigate, and retest. Mark migration verified only after the reviewer accepts evidence and residual gaps.

OUTPUTS  A reproducible test record and an explicit proceed, rollback or hold decision.

EXIT CRITERIA  Required tests pass, recovery works and a named reviewer accepts residual limitations.

- **Change / asset ID:** [entry]
- **Tester / reviewer / date:** [entry]

- **Test 1: scenario and expected behavior:** [entry]
- **Actual result / evidence reference:** [entry]

- **Test 2: scenario and expected behavior:** [entry]
- **Actual result / evidence reference:** [entry]

- [ ] Approved operation passed
- [ ] Disallowed use rejected
- [ ] Recovery / rollback passed
- [ ] Required peers passed
- **Untested cases, failures and compensating controls:** [entry]

- **Gate decision:** hold / proceed / rollback
- **Reviewer acceptance / reference:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 15. Containment and monitoring

Make remaining exposure visible while replacement or migration is pending.

INPUTS  Unupgradable dependencies, traffic paths, approved monitoring sources and mission constraints.

01  Select practical segmentation, access restriction or traffic-path controls with the owner. Describe exposure reduced and remaining risk. A compensating control does not change an algorithm's properties.

02  Use separately authorized live monitoring to identify residual legacy use. Record placement, protocols visible, opaque blind spots, collection health, baseline and review cadence. v0.1 supplies no active probes or live sensor.

03  Tune detections to the applicable policy and validate with approved test evidence. Assign response owners; link observations to actions. Recheck after remediation and changes to products, paths or configuration.

OUTPUTS  A tested containment plan, monitoring coverage record and follow-up workflow.

EXIT CRITERIA  The owner understands residual risk; controls and coverage are evidenced and reviewed.

Source: [S01 action 6].

- **Residual asset IDs:** [entry]
- **Control / monitoring owner:** [entry]

- **Containment measure, approved scope and evidence:** [entry]

- **Monitoring source / placement / health check:** [entry]

- **Protocols visible, blind spots and unmonitored periods:** [entry]

- **Detection trigger / triage / escalation:** [entry]
- **Review cadence / next review:** [entry]

- **Detection test and post-change validation references:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 16. POA&M and exception record

An exception needs an accountable decision, expiry and a path out.

INPUTS  An unresolved finding, affected assets, failed prerequisites or vendor/hardware constraints.

01  Describe the dependency and mission impact. Record why it cannot yet be removed, supported interim options, current controls and residual exposure after those controls.

02  Break remediation into measurable milestones with owners, dates and evidence. Include vendor delivery, procurement, testing, change windows and contingency dates as needed.

03  Obtain the appropriate risk decision and review date. Reopen when evidence changes, controls fail, scope expands or the exception expires. Keep exceptions distinct from verified migration.

OUTPUTS  An assigned remediation path and any time-bounded exception approval.

EXIT CRITERIA  An authorized owner accepts residual risk and milestones, or the item remains escalated.

- **POA&M / exception ID:** [entry]
- **Affected asset / action IDs:** [entry]

- **Dependency, blocker and mission impact:** [entry]

- **Interim controls and residual exposure:** [entry]

- **Milestones, owners, dates and completion evidence:** [entry]

- **Risk decision authority:** [entry]
- **Expiry / next review / trigger:** [entry]

- **Decision:** pending / mitigate / replace / accept_time_bounded / escalate
- **Decision / approval reference:** [entry]

- **Current status / next measurable step:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 17. Closeout and handover

Close the engagement without losing ownership of the remaining work.

INPUTS  Scope, coverage, inventory, action/exception registers, test records and handling terms.

01  Reconcile each in-scope surface and action. Deliver findings with evidence type, limitations, affected dependencies, priorities and next steps. Identify unknown/excluded surfaces rather than treating absence of findings as completion.

02  For internal work, transfer actions to system/change owners. For contracted work, reconcile agreed deliverables and acceptance criteria. For volunteer work, provide an owner-led plan and explicit boundaries on ongoing support.

03  Obtain deliverable acceptance and separate risk decisions. Return artifacts, revoke temporary access, and retain/delete working evidence under the agreed schedule. Record deletion verification and unresolved retention holds.

OUTPUTS  A handover, continuing-action ownership and evidence disposition record.

EXIT CRITERIA  The recipient accepts deliverables and limitations; ongoing work and disposition have owners.

- **Recipient / accountable sponsor:** [entry]
- **Handover date / deliverable reference:** [entry]

- **Accepted scope, coverage limits and exclusions:** [entry]

- **Open actions, owners and next review:** [entry]

- **Evidence retained: location / access / expiry / owner:** [entry]

- **Evidence returned/deleted; method, date and verification:** [entry]

- [ ] Deliverables received
- [ ] Limitations acknowledged
- [ ] Temporary access closed
- **Typed acceptance name / role and record reference:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 18. Reusable action records

Use stable IDs and evidence references; duplicate this page as a separate record file.

INPUTS  A scoped finding or change task. ACTIONS  Assign an owner and measurable completion criteria; update status with dated evidence; link retests and exceptions. OUTPUTS  An auditable action history. EXIT  Close only when the owner verifies the criteria or records an approved alternative.


### Action record 1

- **Action ID / asset IDs:** [entry] (schema: actions[].id)
- **Owner / due date:** [entry] (schema: actions[].owner)

- **Task, target behavior and completion criteria:** [entry] (schema: actions[].title)

- **Evidence / retest / exception references:** [entry] (schema: actions[].evidence_ref)

- **Status:** open / in_progress / blocked / done (schema: actions[].status)
- **Reviewer / date / next step:** [entry]


### Action record 2

- **Action ID / asset IDs:** [entry] (schema: actions[].id)
- **Owner / due date:** [entry] (schema: actions[].owner)

- **Task, target behavior and completion criteria:** [entry] (schema: actions[].title)

- **Evidence / retest / exception references:** [entry] (schema: actions[].evidence_ref)

- **Status:** open / in_progress / blocked / done (schema: actions[].status)
- **Reviewer / date / next step:** [entry]

> **Action completion and asset verification are separate** Update an asset to verified only after its required acceptance evidence is reviewed; keep other dependencies and retained copies open.


## 19. Using the v0.1 workbench

The runbook describes the full operation; the companion tool supports part of it.

INPUTS  Approved engagement, local Python package or static browser app, and permitted evidence.

01  Create an engagement and choose mode/profile. The CLI provides init, scan-path, validate, assess, report and export-csv; see docs/CLI.md for syntax. Scan an explicit approved local path with bounded limits; source matches are not verified operational use.

02  Review public-certificate and source/configuration leads, then add references and coverage limitations. Exchange schema 1.0 JSON between CLI and browser. Keep IDs stable, avoid sensitive content, and check exports after a round trip.

03  Review categories, reasons and actions. Export a report/registers, then use the human change process. Browser data is session-only by default; deliberately export records before ending the session.

OUTPUTS  A portable evidence register, explainable triage and reviewable action plan.

EXIT CRITERIA  The operator checks data, limitations and exports; results are not treated as certification.

| Supported by v0.1 | Separate operational work |
| --- | --- |
| Bounded local discovery leads; optional public-certificate parsing | Active TLS/SSH/IPsec probes; authenticated estate-wide discovery |
| Inventory, coverage, actions and deterministic triage | Trust changes, upgrades, key rotation, rewrapping and re-encryption |
| JSON/CSV exchange and human-readable reports | Live sensors, continuous detection, product certification and whole-estate proof |

- **Tool / policy version used:** [entry]
- **Input register / approved scan root:** [entry]

- **Collector limits, skipped items and review findings:** [entry]

- **Export paths, report references and reviewer:** [entry]

- **Procedure status:** not_started / in_progress / blocked / complete
- **Reviewer / completion evidence reference:** [entry]


## 20. Sources and review log

Source IDs resolve the references used throughout this runbook.

Verified for this edition on 2026-12-03. Recheck changing standards, support and agency requirements before deployment. The supplied NSA PDF was read in full; linked versions may change. Citations support facts; the worksheets are R7 implementation guidance.

S01 | NSA, Immediate Actions to Push Toward Post-Quantum - PP-26-4956, December 2026 v1.0; uploaded seven-page advisory. - https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF

S02 | NSA, CNSA 2.0 and Quantum Computing FAQ - October 2026 v2.2; use current version and NSS qualifications. - https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/1/CSI_CNSA_2.0_FAQ_.PDF#page=17

S03 | ASD ACSC / CISA / NSA, vendor questions - Post-quantum questions to ask your vendors; reviewed November 2026. - https://www.cyber.gov.au/publication/post-quantum-questions-to-ask-your-vendors

S04 | IETF, RFC 10024 - Post-Quantum Traditional Hybrid Key Agreement Mechanisms for TLS 1.3. - https://datatracker.ietf.org/doc/rfc10024/

S05 | Becker / Jenkins, CNSA 2.0 TLS 1.3 profile - draft-becker-cnsa2-tls-profile-06, October 30, 2026; work in progress. - https://datatracker.ietf.org/doc/draft-becker-cnsa2-tls-profile/

S06 | NIST PQC standards - FIPS 203 (ML-KEM), 204 (ML-DSA), 205 (SLH-DSA). Not blanket CNSA approval. - https://csrc.nist.gov/pubs/fips/203/final | https://csrc.nist.gov/pubs/fips/204/final | https://csrc.nist.gov/pubs/fips/205/final

S07 | AWS KMS, Rotate AWS KMS keys - Rotation does not itself re-encrypt data or rotate data keys. - https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html

S08 | Amazon S3, Configuring default encryption - Default-setting changes do not change encryption of existing objects. - https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-encryption.html

- **Next source reviewer:** [entry]
- **Next review date / policy version:** [entry]

- **Changed sources, interpretation and action references:** [entry]

