# R7 PQC operating methodology

**Version 0.1.0. Source review: December 3, 2026.**

## Purpose and decision

Use this method to identify cryptographic dependencies, determine which need modernization, and manage the evidence needed to migrate them. It is suitable for an internal technology team or an explicitly scoped client/volunteer engagement. The engagement result is a defensible inventory, a prioritized change plan, and verification records. It is not an attestation that every hidden cryptographic use was discovered.

The source framework is NSA PP-26-4956, *Immediate Actions to Push Toward Post-Quantum*, December 2026 v1.0. Its first four pages identify six actions: inventory; TLS modernization; CA/root readiness; certificates and signing; software/firmware updates; and containment plus live detection for systems that remain behind. [NSA-2026-4956, pp1-4; see SOURCES.md]

The methodology below is an implementation design for R7 PQC. Proposed phase lengths, priority labels, evidence conventions and service packages are project choices, not additional NSA mandates.

## 1. Establish the applicable requirements

Record the authority, owner, scope and required cryptographic profile before interpreting findings. Use `undetermined` until a responsible system owner establishes whether NSS requirements apply. Do not automatically equate handling CUI, having a federal customer, or belonging to the defense supply chain with being an NSS.

For general organizations, use applicable current standards, sector requirements, product support and the organization's risk decision. For NSS, use the applicable CNSA and product/profile requirements. A standardized NIST algorithm is not automatically an allowed CNSA parameter or deployment. An implemented algorithm is not proof of validated operation. [NSA-FAQ-2026, pp6,21; NSA-2026-4956, p1 footnote and pp6-7]

The October 2026 FAQ distinguishes three NSS milestones: January 1, 2027 for new acquisitions; December 31, 2030 for phasing out equipment/services unable to support CNSA 2.0 unless an exception applies; and December 31, 2031 for mandated use unless otherwise noted. Record the current applicable requirement and any exception instead of using a universal date. Verify these dates again before relying on them for an acquisition. [NSA-FAQ-2026, p17]

### Gate A: engagement authorization

Before collection, record the sponsor, technical owner, approved assets/tenants/ranges, excluded systems, evidence location, dates, methods, stop contact, and reporting audience. Separate authorization for inventory collection from authorization for active network tests and production changes.

For a volunteer engagement, a named organizational owner supplies the same authorization and accepts the same operational responsibilities. Pro bono delivery changes the fee, not the need to know whose systems are in scope. If the client cannot authorize a supplier's shared infrastructure, use provider evidence and an approved support path.

**Output:** signed or otherwise recorded authorization reference, engagement JSON, scope inventory and exclusions. **Exit:** the collector can unambiguously determine whether a target is included and who can stop the work.

## 2. Run the process internally

For a small organization, begin with the systems with the broadest dependencies: identity, remote access, public applications, certificate services, endpoint management, backups, storage and device firmware. Use existing endpoint, asset, cloud, purchasing and backup inventories to define the population. Do not infer an entire estate from one server scan.

An internal operating sequence is:

1. **Sponsor and applicability:** the business/system owner accepts the scope, target profile and near-term outputs. A sole IT engineer can collect and analyze; the relevant owner still accepts outages, residual risk and expenditure.
2. **Baseline:** reconcile the known asset list, software/firmware versions, service owners and data flows. Establish a coverage row for every discovery surface, including not-assessed and excluded surfaces.
3. **Evidence collection:** use platform metadata and approved exports first, then targeted source/certificate inspection and explicitly scoped network observations. Preserve collection time, method/version and evidence references.
4. **Triage review:** validate leads with owners, identify missing parameters, and link dependencies. Separate immediate legacy issues from quantum migration dependencies and vendor/hardware blockers.
5. **Migration design:** choose supported replacements, dependencies and tests. Plan trust distribution before switching signers or removing roots. Include backups and retained copies.
6. **Controlled change:** execute only the approved product-specific change; log deviations, rollbacks and follow-up actions.
7. **Verification and ownership:** repeat relevant observations, test dependent clients and recovery, record remaining gaps, and assign the next review.

A useful initial pilot is one public service, one internal identity/signing dependency, one backup/storage path, and one hardware/firmware dependency. This is a proposed learning sample, not proof of full coverage. Expand after the evidence model and restore/rollback process work.

Review new acquisitions and renewals as they arise. Refresh the inventory after major changes and on a cadence the organization can maintain. Use monitoring findings to reopen relevant migration tasks. Do not leave the inventory as a one-time assessment artifact.

## 3. Deliver contracted and volunteered services

Use the same technical method with an explicit engagement boundary. The client owns risk acceptance and operational approval. The provider owns faithful collection, analysis, reporting, and execution of only the agreed work.

| Work package | Inputs | Deliverables | Acceptance criterion |
|---|---|---|---|
| Discovery and baseline | Approved scope; asset and service exports; owner access | Inventory JSON/CSV, coverage register, evidence index, unknowns and triage report | Every in-scope surface has a result or an explicit limitation; every claimed observation is traceable |
| Migration design | Validated findings; vendor evidence; business constraints | Dependency map, target profiles, sequence, test plans, procurement actions and POA&M | Every priority item has an owner, proposed disposition, dependencies and verification criteria |
| Implementation and verification | Separately approved change records; supported vendor procedures | Before/after evidence, test results, changes, rollback records and residual issues | The agreed behavior is observed and dependent business/recovery functions pass |
| Recurring review | Agreed cadence and sensor/provider evidence | Updated inventory, drift review, expired exceptions and progress report | New or changed dependencies are reconciled and unresolved items retain ownership |

### Scope items to settle before work

- Exact business units, sites, tenants, cloud accounts, devices and services; count and complexity assumptions.
- Read-only collection versus active probing, privileged platform access and production changes.
- Whether source code, PKI, signing pipelines, hardware roots, offline media and third-party services are included.
- Sampling method and denominator; what requires full enumeration and what is only sampled.
- Test windows, rate/concurrency limits, expected device constraints, and stop/escalation contacts.
- Client-approved evidence storage, handling, retention, delivery and destruction/revocation process.
- Required report audiences and how findings are accepted, disputed or retested.
- Ownership of the ongoing inventory, renewal process, vendor follow-ups and exceptions after handoff.

Start a volunteer offering with discovery, education and a client-owned migration plan. If production engineering is outside the agreed time or competence, explicitly exclude it and identify the receiving operator. Avoid describing a limited review as a full cryptographic audit or promising a compliance certification the work does not deliver.

No pricing is assumed. Estimate effort from the number of independently managed crypto surfaces, access/ownership complexity, evidence quality, hardware/vendor dependencies and verification depth. A large set of identical endpoints may be easier than a few unrelated signing/firmware systems.

## 4. Collect evidence in complementary layers

| Surface | Practical collection | Evidence to retain | Important limit |
|---|---|---|---|
| TLS and load balancers | Approved configuration exports plus protocol observations from representative clients and network paths | Endpoint/SNI, termination point, protocol, cipher, group, certificate chain, handshake-signature evidence if visible, allowed fallback | One handshake is one path and offer set; a certificate does not reveal key exchange |
| SSH/IPsec/Wi-Fi | Device configuration and approved protocol-specific telemetry/tests | Negotiated mechanism, key/certificate details, product/firmware, both ends | Identifier names and group numbers are protocol-specific |
| PKI and identity | CA, certificate, token/smartcard and trust-store inventories | Subject-key and issuer-signature algorithms separately, chain, usages, validity, owners and deployment | Leaf renewal alone may leave roots, issuers and verifiers unchanged |
| Code/firmware signing | Build/release configuration, signer/HSM capabilities, verifier and update-chain records | Signature scheme/parameters, trust roots, anti-rollback, verifier versions, recovery path | Updateability may be constrained by hardware roots |
| Source and dependencies | Local source/config scan plus owner and runtime review | Relative location, indicator, algorithm candidate, evidence category, version | An unused import, test fixture or string is not deployed use |
| Stored data/cloud | Actual volume/database/object metadata and key references | Data cipher/mode, DEK and wrapping dependencies, object/version coverage, retention | Today's default may not describe older objects |
| Backups and exports | Backup job/configuration histories, media catalogs and representative restore | Encryption/version/key dependencies, restoration results, retained copies | Current live-system state does not migrate old backups |
| Vendors/hardware | Exact make/model/version and supported configuration evidence | Released feature, enablement steps, validation profile, firmware/boot support, lifecycle and replacement plan | A roadmap date or 'PQC ready' claim is not observed capability |

This layered approach follows the advisory's broad inventory requirement and the vendor guidance's treatment of embedded and third-party dependencies. [NSA-2026-4956, p1; VENDOR-2026]

### Evidence categories

- **Observed:** a specific object or behavior was inspected under documented conditions. Describe what was actually observed.
- **Configured:** a setting or policy was read. This does not prove all deployed peers use it.
- **Declared:** an owner/vendor states a capability or deployment condition. Link the statement and its scope.
- **Inferred:** an indicator suggests cryptographic use. It requires confirmation.
- **Unknown:** the evidence is absent, inaccessible, unsupported or insufficient.

An observation's strength does not make its scope universal. A certificate parser can observe a signature algorithm in one certificate without verifying the chain, checking revocation, or establishing TLS behavior.

Keep raw evidence in the approved evidence repository and put references in the workbench. Use minimal necessary data. Do not import private keys, passwords, unredacted configurations or source snippets into a browser inventory. Record tool versions, timestamps, limits and failures. If evidence integrity hashes are required, select the organization's approved process and record it; a file hash alone is not evidence of origin or chain of custody.

## 5. Map the six NSA actions to operating procedures

### Action 1: inventory

Reconcile asset lists with actual crypto observations, make/model/patch levels, owners and operational locations. Identify broad dependencies and long-lived sensitive data. Mark unexplained inventory discrepancies and out-of-scope areas visibly. **Exit:** the target list can support the next five actions, and known gaps have owners. [NSA-2026-4956, p1]

### Action 2: TLS

Record each termination point, client population and critical path. Establish baseline behavior. Select the supported profile appropriate to the system. Plan TLS 1.3, available PQC capabilities, and supported classical interim settings where necessary. Test allowed and disallowed offers with approved tools; test legacy clients, mutual TLS, proxies, resumption and monitoring compatibility as relevant. Document fallback behavior, not merely a successful new handshake. **Exit:** approved behavior is observed, expected clients work, and unsupported services have mitigation tasks. [NSA-2026-4956, p2]

The advisory's TLS 1.3 footnote explicitly separates key establishment configuration from cipher selection. Record the negotiated group independently of a label such as `TLS_AES_256_GCM_SHA384`. RFC 10024 defines specified hybrid groups. The current CNSA TLS draft remains work in progress; label the version and use applicable approval channels rather than treating an arbitrary hybrid as full CNSA compliance. [RFC-10024; CNSA-TLS-DRAFT-06]

### Action 3: CA and root readiness

Map roots, issuers, certificate templates/profiles, stores, HSMs and relying parties. Determine supported PQC issuance and validation, interoperability, recovery and distribution sequence. For managed infrastructure, obtain provider-specific evidence and a transition commitment. **Exit:** the new trust path can be issued, distributed, validated and recovered by the intended clients before signing or issuance switches. [NSA-2026-4956, p2]

### Action 4: certificates and signing

Identify the owner and consumers of every affected credential/signing workflow. Validate the replacement verifier path first. Reissue owned certificates and re-sign owned artifacts only through supported workflows. Obtain vendor updates for externally signed artifacts; do not substitute your signature for the vendor's. Remove old trust references only after migration and recovery gates allow it. **Exit:** the full intended path and dependent identity/update functions work, with any retained legacy chain explicitly tracked. [NSA-2026-4956, p3]

### Action 5: software and firmware

For each exact version, verify availability, deployment requirements and limitations with the vendor. Test the update outside production where possible. After upgrade, explicitly configure the required profile; do not assume installation changes the active default. For hardware-bound boot/update verification, determine whether replacement is required. **Exit:** upgraded capability is configured and verified, or the product appears in a funded/owned mitigation plan. [NSA-2026-4956, pp3-4]

### Action 6: residual risk and live detection

List systems that cannot be upgraded, explain the affected function and mission impact, and choose practical containment or traffic restrictions. Specify the actual detection source, coverage, alert logic, sampling/visibility limits, review owner and follow-up process. Use detections to reopen work and verify that changes reduced legacy use. **Exit:** every residual item has an owner, a reviewed mitigation, an expiry/review date and a migration or retirement path. A point-in-time CLI scan does not satisfy continuous detection. [NSA-2026-4956, p4]

## 6. Handle historical data explicitly

For an encrypted dataset, establish what encrypts the content and what protects the content key. Map DEK/KEK dependencies, recipient public keys, KMS version references, backups, snapshots, exports and object history. Use evidence about the actual old objects when available; otherwise document the historical inference and the remaining unknowns.

Select the migration operation according to the defect:

- Data cipher/construction or data key deficient: use supported data re-encryption with appropriate fresh key material.
- Only the wrapping mechanism deficient, with the DEK still trustworthy: supported rewrapping may be appropriate for controlled copies.
- Wrapping exposure may have disclosed the DEK: assess full data-key replacement and re-encryption; rewrapping the same key does not remove that exposure.
- Network key establishment deficient: change future sessions; this cannot strengthen previously captured traffic.
- Signatures deficient: migrate signers and verifiers and apply an appropriate archival/validation strategy; re-encryption is not the signature operation.
- Password hashes deficient: use a dedicated credential migration/reset process; they are not reversible encryption.

KMS rotation may leave existing data and data keys unchanged, and storage defaults may affect new objects only. These behaviors must be checked per product. AWS documents both patterns explicitly. [AWS-ROTATION; AWS-OBJECTS]

Do not destroy old keys while retained backup/restore paths still need them. Immutable or retained media may need restricted access and eventual retirement rather than in-place modification. Validate restored data, dependent applications and content integrity, then reconcile the remaining copies. A copy outside the organization's control cannot be retroactively protected by changing a local copy. [OWASP-STORAGE]

## 7. Prioritize transparently

R7 PQC uses named triage categories and three investigation waves instead of a numerical compliance score. Distinguish legacy weakness, quantum migration, unknown evidence and a profile mismatch. Preserve confidence as a separate field.

**P1** brings forward legacy issues that are exposed or support high-criticality assets, hardware-bound public-key migration dependencies, high-impact unknowns, and confidentiality dependencies that meet or exceed the supplied planning horizon. **P2** addresses other migration, contextual investigation, and explicit NSS parameter gaps. **P3** retains other candidates and symmetric dependencies for verification. These are scheduling recommendations and may be overridden with a recorded owner decision.

The optional confidentiality scenario is `confidentiality lifetime + migration duration >= supplied quantum horizon`. The horizon is the organization's scenario assumption, not an R7 PQC forecast. Missing inputs yield no result. Apply the scenario to confidentiality dependencies, not as a universal score for signatures or firmware integrity.

Also consider dependency fan-out, acquisition windows, product end-of-support, replacement lead time, operational outage costs and availability of a tested solution. A shared root or updater may deserve an earlier wave than many isolated application instances.

## 8. Approve, test, change and verify

Each change record needs current/target behavior, affected clients and data, owner, implementer, timing, prerequisites, rollback trigger, rollback procedure, evidence expectations and acceptance criteria. The client/system owner approves the concrete change record. Discovery authorization alone does not authorize changing production cryptography.

Acceptance testing should cover the functions actually changed: negotiated group and signature path, data readability and integrity, certificate chain validation, trust-store propagation, firmware verification/update behavior, failed or downgraded offers, backups and restoration, performance and operational monitoring. Record failures and partial completion. A successful software install or renewed certificate is not enough.

For signatures and firmware, plan the trust/verifier rollout before changing the signing scheme. For storage, preserve recovery until all retained copies have a supported disposition. For TLS and other negotiated protocols, test that unsupported fallback behaves as the chosen profile requires, using representative client offers and network paths.

**Gate B:** approved change plan with a tested recovery path. **Gate C:** observable acceptance evidence and owner signoff. **Gate D:** the residual inventory, exception register and monitoring process have receiving owners.

## 9. Report what was actually covered

The closeout package should include:

1. Executive decisions, highest-impact dependencies and immediate next actions.
2. Scope, date range, methods, versions, and exclusions.
3. Inventory and evidence register with explicit confidence and unknowns.
4. Coverage by surface, including failed/unsupported/inaccessible items.
5. Prioritized migration/POA&M with owners, dependencies and dates.
6. Vendor questions and procurement/hardware actions.
7. Completed changes with before/after and recovery evidence, if included in scope.
8. Residual risks, approved exceptions and monitoring obligations.
9. Ownership transfer, evidence delivery, credential revocation and retention/destruction record.

Report enumerated, examined, partially assessed and unknown populations separately. If measuring a percentage, define its denominator and exclusion rules. Do not call an evidence-completeness metric 'quantum readiness' or imply that no findings means no hidden cryptography.

## 10. Product architecture and next integrations

The Python collector runs where authorized access to files or platform exports exists. JSON carries the minimal findings and evidence references into the static browser application. The browser supports review, prioritization and planning. The fillable runbook records the procedural gates and human decisions that a scan cannot establish.

GitHub Pages hosts static application code. It cannot directly inspect a client's internal network, disks or cloud tenants. Put collectors and credentials inside the approved client environment. Use reviewed local application files if the organization's handling rules require that. Keep real engagement output out of public Git repositories. [PAGES]

R7 PQC v0.1's schema is a project inventory format. A future CycloneDX CBOM export requires mapping and validation against the actual CycloneDX schema; renaming an inventory JSON file does not make it a CBOM. Additional collectors and migration automation should be introduced only with explicit versioned evidence semantics and acceptance tests. [CBOM]

For future adapters, start with approved output from existing TLS/SSH tools, endpoint/BitLocker, SQL database metadata, cloud object/KMS inventories, and backup systems. Preserve whether the source reports supported, configured or observed behavior, and record what it cannot see. Integrate with PQC-Starch through documented evidence references before attempting automatic schema conversion.

## References

Source IDs above resolve to direct official links and scope notes in [SOURCES.md](SOURCES.md). The supplied NSA advisory is the primary action framework; project-specific procedures, service packages, priorities and implementation design are recommendations of this methodology.
