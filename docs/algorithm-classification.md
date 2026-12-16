# How algorithms are classified

An inventory entry supplies the algorithm name observed in a configuration, key record or protocol. IACK uppercases that name, drops characters outside ASCII A-Z and 0-9, then looks for the substrings below.

| Category | Recognised tokens | Example inventory names |
| --- | --- | --- |
| post_quantum | `MLKEM`, `MLDSA`, `SLHDSA`, `FNDSA`, `HQC`, `LMS`, `HSS`, `XMSS`, `SNTRUP`, `FRODO`, `MCELIECE` | `ML-DSA-65`, `ML-KEM-768`, `frodo640aes`, `mceliece6688128` |
| hybrid | Combination of a post-quantum token and a remaining vulnerable token | `mlkem768x25519-sha256`, `sntrup761x25519-sha512`, `x25519_frodo640aes` |
| quantum_vulnerable | `RSA`, `ECDSA`, `ECDH`, `EDDSA`, `ED25519`, `ED448`, `X25519`, `X448`, `ECC`, `CURVE25519`, `CURVE448`, `NISTP`, `P256`, `P384`, `P521`, `SECP`, `BRAINPOOL`, `DIFFIEHELLMAN`, `FFDH`, `DHE`, `DH`, `DSA`, `DSS` | `ecdsa-sha2-nistp256`, `ssh-ed25519`, `ECDHE` |
| symmetric | `AES`, `CHACHA20`, `SHA2`, `SHA224`, `SHA256`, `SHA384`, `SHA512`, `SHA3`, `HMAC`, `SHAKE`, `KMAC` | `aes256-gcm@openssh.com`, `hmac-sha2-256` |

The classifier checks for post-quantum tokens first. It removes them before checking for a vulnerable token. For example, removing `MLDSA` from `MLDSA65` prevents the letters `DSA` inside the scheme name from turning it into a hybrid. For names without a post-quantum token, a vulnerable token takes precedence over a symmetric or hash token. An inventory name with no matching token fails validation.

Use the name for the particular operation being assessed. IACK does not recognise a bare curve name such as `prime256v1`, so check the evidence and record the algorithm that uses the curve (for example, `ECDHE`).

A TLS 1.3 cipher suite such as `TLS_AES_128_GCM_SHA256` identifies symmetric protection. To assess the key exchange on that connection, record the negotiated group separately. A matching name alone establishes neither implementation validation nor standards approval.

## Sources

- NIST's [post-quantum cryptography project](https://csrc.nist.gov/projects/post-quantum-cryptography) links FIPS 203 (ML-KEM), FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA). [SP 800-208](https://csrc.nist.gov/pubs/sp/800/208/final) covers stateful hash-based signatures.
- [NIST IR 8547](https://doi.org/10.6028/NIST.IR.8547.ipd) describes migration from quantum-vulnerable algorithms. The table above lists the names recognised by IACK.
- [ISO/IEC 18033-2:2006/Amd 2:2026](https://www.iso.org/standard/86890.html) covers FrodoKEM and Classic McEliece. The [Open Quantum Safe provider](https://github.com/open-quantum-safe/oqs-provider#kem-algorithms) lists `frodo640aes` and `x25519_frodo640aes`.
- [OpenSSH's key-exchange documentation](https://www.openssh.org/pq.html) lists the ML-KEM and SNTRUP hybrid examples. [RFC 8446, Appendix B.4](https://www.rfc-editor.org/rfc/rfc8446#appendix-B.4) defines the TLS 1.3 cipher suites.
