# Algorithm names: what they mean

You don't need a cryptography background for Part 2. **You do not classify algorithms yourself:** `iack-pqc` reads the name you record and classifies it. This table explains what it does with the names you will meet in the evidence, so you can follow its output.

A large enough quantum computer could break today's **public-key** algorithms (RSA and elliptic curves). Data encrypted today with them could be recorded now and decrypted later. **Symmetric** algorithms such as AES are not broken this way at the key sizes used here. **Hybrid** schemes combine a classical algorithm with a post-quantum one, so they stay secure if either part holds.

| Name as it appears | What it is | IACK category |
|---|---|---|
| `RSA` | RSA public-key algorithm | `quantum_vulnerable` |
| `rsaEncryption` | An RSA key, as `openssl` prints it | `quantum_vulnerable` |
| `RSA-PSS` | RSA signature | `quantum_vulnerable` |
| `RSA_4096` | RSA key of 4096 bits, as KMS names it | `quantum_vulnerable` |
| `rsa-sha2-512` | RSA signature, as SSH names it | `quantum_vulnerable` |
| `ECDSA` | Elliptic-curve signature | `quantum_vulnerable` |
| `ECDH` | Elliptic-curve key exchange | `quantum_vulnerable` |
| `ECDHE` | Elliptic-curve key exchange, with a new key each session | `quantum_vulnerable` |
| `ECC_NIST_P256` | Elliptic-curve key on the P-256 curve, as KMS names it | `quantum_vulnerable` |
| `X25519` | Elliptic-curve key exchange (Curve25519) | `quantum_vulnerable` |
| `curve25519-sha256` | X25519 key exchange, as SSH names it | `quantum_vulnerable` |
| `Ed25519` | Elliptic-curve signature (Curve25519) | `quantum_vulnerable` |
| `ssh-ed25519` | Ed25519 signature, as SSH names it | `quantum_vulnerable` |
| `X25519MLKEM768` | X25519 combined with post-quantum ML-KEM | `hybrid` |
| `sntrup761x25519-sha512` | X25519 combined with post-quantum NTRU Prime, in SSH | `hybrid` |
| `ML-KEM-768` | Post-quantum key establishment (NIST FIPS 203) | `post_quantum` |
| `ML-DSA-65` | Post-quantum signature (NIST FIPS 204) | `post_quantum` |
| `AES-256-GCM` | Symmetric encryption | `symmetric` |

**A curve name on its own, such as `prime256v1` (the P-256 curve), is not an algorithm.** Record the algorithm that uses the curve instead, for example `ECDHE` for a TLS key exchange. IACK 0.3.2 does not recognise `prime256v1` and rejects it.

The study's test suite checks that every row of this table matches what `iack-pqc` does.
