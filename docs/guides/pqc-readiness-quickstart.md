# Post-quantum readiness: a first pass

This guide walks you through a first post-quantum readiness assessment of a few systems with IACK. For a handful of systems a first pass takes around 30 minutes. A complete inventory of a real organisation takes much longer, and the result is only as good as the inventory.

**What you get:** three Key Management metrics.

- **KM-PQC-01 Inventory coverage:** how many of your systems you have inventoried.
- **KM-PQC-02 Harvest-now-decrypt-later exposure:** how much confidential data is protected by quantum-vulnerable algorithms for longer than the time you have.
- **KM-PQC-03 Migration progress:** how much of your public-key cryptography already uses post-quantum or hybrid algorithms.

**What IACK does not do:**

- It does not discover cryptography for you.
- It does not test implementations.
- It does not verify your evidence.

The steps below show how to collect the data yourself.

## 1. Install IACK and copy the template

```bash
pip install iack-framework
curl -O https://raw.githubusercontent.com/Anthonybryan2021/iack-framework/main/templates/pqc-inventory-template.json
cp pqc-inventory-template.json my-inventory.json
```

On Windows PowerShell, use `Invoke-WebRequest -Uri <url> -OutFile pqc-inventory-template.json` instead of `curl -O`.

The template deliberately fails validation until you replace every `REPLACE` value.

## 2. List your systems

Decide which systems are in scope, and set `systems_total` to that number. Systems you count but do not inventory lower **KM-PQC-01**, which is the honest result.

## 3. Find the public-key cryptography in each system

Add one asset per algorithm in use. These commands help, though exact output varies by tool version.

**TLS (web servers, APIs):**

```bash
openssl s_client -connect example.com:443 </dev/null 2>/dev/null | grep -Ei "group|temp key|signature type"
```

- The negotiated group or temp key is the **key establishment**, for example `X25519` or `X25519MLKEM768`.
- The signature type is the **signature**, for example `ECDSA` or `RSA-PSS`.

**Certificates:**

```bash
openssl x509 -in cert.pem -noout -text | grep "Public Key Algorithm"
```

**SSH:**

```bash
ssh -v user@host exit 2>&1 | grep -E "kex: algorithm|host key algorithm"
```

- `kex: algorithm` is the **key establishment**, for example `curve25519-sha256` (vulnerable), `sntrup761x25519-sha512` or `mlkem768x25519-sha256` (hybrid).
- `host key algorithm` is the **signature**, for example `ssh-ed25519`.

**Key management services:** list each key's type in your KMS console or command line. Record symmetric keys by their real algorithm, for example `AES-256-GCM` for AWS KMS `SYMMETRIC_DEFAULT`.

**Code signing, VPNs, backups, databases:** check their configuration or vendor documentation.

For each asset, record:

| Field | Meaning |
|---|---|
| `algorithm` | The name as the system reports it. IACK rejects names it does not recognise rather than guess. |
| `use` | `key_establishment`, `encryption` or `signature` |
| `data_shelf_life_years` | How long the data this protects must stay confidential. Required for `key_establishment` and `encryption`. |
| `migration_time_years` | How long it would realistically take you to move this system to post-quantum cryptography |
| `evidence` | Where you found it: a scan output, a configuration file, a document |

## 4. State your quantum timeline assumption

Set `assumptions.years_to_crqc` to your estimate of the years until a cryptographically relevant quantum computer exists. In `assumptions.source`, say where the estimate comes from. Published expert surveys, such as the Global Risk Institute's annual *Quantum Threat Timeline Report*, are a good starting point.

NIST's 2030 and 2035 dates in NIST IR 8547 are **policy deadlines** for deprecating and disallowing quantum-vulnerable algorithms. They are not a prediction of when such a computer will exist.

**Good practice:** run IACK twice, once with your expected timeline and once with a more cautious one. If the result changes a lot, say so when you report it.

## 5. Run IACK

```bash
iack-pqc my-inventory.json --weight 0.1
```

For a first look in the terminal, add `--format table`. It prints one line per metric, with its score, what it counts, and the CRQC assumption and its source. The default output stays JSON, for tools.

```bash
iack-pqc my-inventory.json --weight 0.1 --format table
```

If the inventory is incomplete or inconsistent, IACK lists every problem and stops. Fix them and run again.

## 6. Read the results

- **Exposure:** each metric's `details` lists the assets it counted. For **KM-PQC-02**, `exposed_assets` shows exactly which assets are exposed, using Mosca's inequality: *shelf life + migration time > years to CRQC*. Start with those.
- **Signatures:** they cannot be harvested now and decrypted later, so they only affect **KM-PQC-03**. They still need to migrate before a quantum computer could forge them.
- **Symmetric algorithms** such as AES are not counted as quantum-vulnerable, in line with NIST IR 8547.

To include the metrics in a full IACK assessment, add them to its `metrics` list and rebalance the weights so they sum to 1. Then run `iack-validate` and `iack-score`.

## Share what you learn

If an algorithm name was not recognised, a step was unclear, or the result surprised you, please open a [discussion](https://github.com/Anthonybryan2021/iack-framework/discussions). Real-world inventories are how IACK improves.
