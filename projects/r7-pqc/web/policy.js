/* Generated from policy/policy.json. */
window.R7_POLICY = {
  "policy_version": "2026-12-03.1",
  "name": "R7 PQC evidence triage",
  "classification_notice": "Triage priorities are investigation and planning recommendations, not certifications or predictions of quantum capability.",
  "legacy_algorithms": [
    "DES",
    "3DES",
    "RC4"
  ],
  "legacy_signature_hashes": [
    "MD5",
    "SHA-1"
  ],
  "classical_public_key": [
    "RSA",
    "DH",
    "DSA",
    "ECDH",
    "ECDSA",
    "Ed25519",
    "Ed448",
    "X25519",
    "X448",
    "EC"
  ],
  "public_key_purposes": [
    "key_establishment",
    "signature",
    "key_wrapping"
  ],
  "confidentiality_purposes": [
    "key_establishment",
    "key_wrapping"
  ],
  "pqc_kem": [
    "ML-KEM",
    "ML-KEM-512",
    "ML-KEM-768",
    "ML-KEM-1024"
  ],
  "hybrid_kem": [
    "X25519MLKEM768",
    "SecP256r1MLKEM768",
    "SecP384r1MLKEM1024",
    "mlkem768x25519-sha256"
  ],
  "pqc_signature": [
    "ML-DSA",
    "ML-DSA-44",
    "ML-DSA-65",
    "ML-DSA-87",
    "SLH-DSA",
    "SLH-DSA-SHA2-128s",
    "SLH-DSA-SHA2-128f",
    "SLH-DSA-SHA2-192s",
    "SLH-DSA-SHA2-192f",
    "SLH-DSA-SHA2-256s",
    "SLH-DSA-SHA2-256f",
    "SLH-DSA-SHAKE-128s",
    "SLH-DSA-SHAKE-128f",
    "SLH-DSA-SHAKE-192s",
    "SLH-DSA-SHAKE-192f",
    "SLH-DSA-SHAKE-256s",
    "SLH-DSA-SHAKE-256f",
    "LMS",
    "XMSS"
  ],
  "symmetric_algorithms": [
    "AES",
    "AES-128",
    "AES-192",
    "AES-256",
    "ChaCha20",
    "ChaCha20-Poly1305"
  ],
  "hash_algorithms": [
    "MD5",
    "SHA-1",
    "SHA-224",
    "SHA-256",
    "SHA-384",
    "SHA-512",
    "SHA3-256",
    "SHA3-384",
    "SHA3-512"
  ],
  "password_algorithms": [
    "Argon2",
    "Argon2id",
    "scrypt",
    "bcrypt",
    "PBKDF2"
  ],
  "aliases": {
    "TRIPLEDES": "3DES",
    "TDEA": "3DES",
    "DESEDE3": "3DES",
    "DESEDE3CBC": "3DES",
    "ARCFOUR": "RC4",
    "DIFFIEHELLMAN": "DH",
    "RSAPSS": "RSA",
    "RSAOAEP": "RSA"
  },
  "labels": {
    "legacy_review": "Legacy cryptography review",
    "quantum_migration": "Quantum migration dependency",
    "pqc_candidate": "PQC candidate - verify implementation",
    "symmetric_review": "Symmetric dependency review",
    "contextual_review": "Context and purpose review",
    "unknown": "Evidence gap"
  },
  "next_actions": {
    "legacy_review": "Confirm deployed use, identify protected data and dependencies, then plan a supported replacement.",
    "quantum_migration": "Map the dependency and its lifetime, obtain vendor evidence, and plan protocol or signature migration.",
    "pqc_candidate": "Verify the exact parameters, product version, negotiated behavior, validation status, and deployment profile.",
    "symmetric_review": "Check mode, parameters, key protection, key establishment, implementation, and retained copies.",
    "contextual_review": "Establish the exact cryptographic purpose and parameters before choosing a migration action.",
    "unknown": "Collect traceable evidence and identify the actual algorithm and purpose; retain this as an open gap."
  },
  "evidence_warnings": {
    "observed": "An observation applies only to the recorded object, time, and test conditions; it does not prove estate-wide deployment.",
    "configured": "Configuration is evidence of settings, not proof of negotiated behavior or migration of historical data.",
    "declared": "A supplier or operator declaration requires supporting technical evidence.",
    "inferred": "A source or metadata lead does not establish deployed use; verify it with the owner.",
    "unknown": "No usable evidence classification is recorded."
  },
  "sources": [
    {
      "id": "NIST-PQC",
      "title": "NIST post-quantum cryptography project",
      "url": "https://csrc.nist.gov/projects/post-quantum-cryptography",
      "checked_at": "2026-12-03",
      "status": "verified"
    },
    {
      "id": "NSA-2026-CSA",
      "title": "NSA Immediate Actions to Push Toward Post-Quantum, PP-26-4956, December 2026 v1.0",
      "url": "https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF",
      "checked_at": "2026-12-03",
      "status": "verified"
    },
    {
      "id": "RFC10024",
      "title": "RFC 10024: Post-Quantum Hybrid ECDHE-MLKEM Key Agreement for TLSv1.3",
      "url": "https://www.rfc-editor.org/rfc/rfc10024.html",
      "checked_at": "2026-12-03",
      "status": "verified"
    }
  ]
};
