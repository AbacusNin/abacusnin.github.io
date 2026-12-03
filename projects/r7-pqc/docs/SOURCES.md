# Source register

Review date: **2026-12-03**. Record versions and scope when relying on a source. A document's recommendation, a draft profile, and a binding requirement are different evidence types.

| ID | Source and version | Use and limits |
|---|---|---|
| NSA-2026-4956 | [NSA, Immediate Actions to Push Toward Post-Quantum](https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF), PP-26-4956, December 2026 v1.0 | Primary six-action method; all 7 pages reviewed from the owner-supplied PDF. Pages 1-4 contain actions, p5 references, pp6-7 algorithm tables. The online endpoint returned 403 during this review; the local supplied source was used. |
| NSA-FAQ-2026 | [NSA, CNSA 2.0 and Quantum Computing FAQ](https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/0/CSI_CNSA_2.0__FAQ_v2.2.PDF), October 2026 v2.2, PP-26-3194 | Scope and NSS milestones; especially printed pp6-7, 17-22, and hybrid guidance. The indexed alternate [PDF](https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/1/CSI_CNSA_2.0_FAQ_.PDF#page=17) exposed the current text. |
| NSA-RELEASE-2026 | [NSA announcement, December 2, 2026](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) | Corroborates the advisory, NSS audience, firmware roots, acquisition and inventory priorities. Its additional bullets are not a substitute for the advisory's exact six actions. |
| VENDOR-2026 | [ASD ACSC/CISA/NSA, Post-quantum questions to ask your vendors](https://www.cyber.gov.au/publication/post-quantum-questions-to-ask-your-vendors), reviewed November 2026 | Product-specific evidence, dependencies, migration and governance questions. Footnote 4 says its 2030 planning dates reflect ASD objectives and must be aligned with applicable jurisdiction/sector guidance. |
| RFC-10024 | [IETF RFC 10024](https://datatracker.ietf.org/doc/rfc10024/), August 2026, Proposed Standard | Defines X25519MLKEM768, SecP256r1MLKEM768 and SecP384r1MLKEM1024 TLS hybrid key agreement groups. A defined group alone does not establish full CNSA compliance. |
| CNSA-TLS-DRAFT-06 | [draft-becker-cnsa2-tls-profile-06](https://datatracker.ietf.org/doc/draft-becker-cnsa2-tls-profile/), October 30, 2026 | Work in progress, not a final IETF standard. Separates cipher, KEM and signature requirements. Review applicable approved profiles before configuration. |
| NIST-PQC | [NIST PQC project](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography) and [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final), [204](https://csrc.nist.gov/pubs/fips/204/final), [205](https://csrc.nist.gov/pubs/fips/205/final) | Standardized KEM/signature algorithms; being NIST-standardized does not automatically put every algorithm/parameter into the NSS suite. |
| NIST-DISCOVERY | [NCCoE Migration to PQC](https://www.nccoe.nist.gov/applied-cryptography/migration-to-pqc) | Discovery across networks, hosts, code, and vendors. Tool outputs have coverage limits. |
| AWS-ROTATION | [AWS KMS key rotation](https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html) | Illustrates why KEK rotation does not prove data re-encryption and does not cure a compromised data key. Not a general claim about every KMS product. |
| AWS-OBJECTS | [Amazon S3 default encryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-encryption.html) | Illustrates that new defaults do not necessarily migrate pre-existing objects. |
| OWASP-STORAGE | [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) | Encryption layers, keys, retained copies and rotation behavior. |
| CBOM | [CycloneDX CBOM](https://cyclonedx.org/capabilities/cbom/) | Interoperability direction. R7 PQC v0.1 JSON is a project-specific inventory schema, not a validated CycloneDX CBOM. |
| PYPA | [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/) | Wheel/source packaging and the separate publication step. |
| PAGES | [GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) | Static hosting model and security visit logging. |

## Interpretation notes

1. The advisory footnote on p1 defines CNSA 2.0 as the PQC guidance specific to NSS. Do not label every private-sector system noncompliant with CNSA.
2. Its p2 footnote says TLS 1.3 key establishment is configured separately from its cipher suite. Record both and keep certificate/handshake signatures separate.
3. Its reference to IKE groups 22-24 must not be translated into a TLS supported-groups numeric blocklist. Identifier namespaces differ.
4. The p1 illustrative discussion of curves mentions P-384/P-521, while its CNSA 1.0 appendix explicitly selects P-384. Preserve the exact applicable profile; do not interpret a non-flagged example as blanket approval.
5. The CNSA 2.0 appendix selects ML-KEM-1024, ML-DSA-87, AES-256, and SHA-384/SHA-512 for their defined roles; LMS/XMSS and SHA-3 have application-specific constraints. PQC candidate detection is not a parameter or implementation validation.
6. FAQ p17 distinguishes new acquisitions (2027-01-01), phaseout of equipment/services unable to support CNSA 2.0 (2030-12-31, unless exception), and mandated use (2031-12-31, unless otherwise noted). Record the correct scope, exceptions and current organizational interpretation. Do not reduce them to one global deadline.
7. A retained classical-only certificate, signing chain, boot verifier, or firmware update mechanism can remain a migration dependency even after a transport negotiates a PQC KEM.

## Supplied advisory identity

The owner-supplied seven-page PDF used in this review has SHA-256 `5a77407358a0a585ac3821895e3aeba12503cc3f55a0ee152f4c0d1ebbce786a`. This records the reviewed file; a hash alone does not authenticate its publisher. The original advisory is linked above and is not repackaged as R7 PQC content.
