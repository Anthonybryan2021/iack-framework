# E-11: KMS key inventory

Exported 2026-11-18.

| Key | Spec | Purpose | Created | Automatic rotation | Last rotated |
|---|---|---|---|---|---|
| `ehr-tde` | SYMMETRIC_DEFAULT | ehr-db encryption | 2022-03-01 | Enabled, yearly | 2026-03-01 |
| `backup-wrap` | RSA_4096 | Wrapping backup data keys | 2022-06-15 | **Not supported** for asymmetric keys | Never |
| `portal-session` | SYMMETRIC_DEFAULT | Portal session token encryption | 2024-01-10 | Enabled, yearly | 2026-01-10 |
| `legacy-reports` | SYMMETRIC_DEFAULT | Old reporting system, decommissioned in 2024 | 2020-09-01 | Disabled | 2021-09-01 |
| `release-signing` | ECC_NIST_P256 | Not used; signing moved to Ed25519 on build-signing | 2023-02-01 | Not supported | Never |

**Certificates:** public TLS certificates for patient-portal are issued by a public CA and renewed automatically every 90 days. Internal CA client certificates last 1 year and are renewed by hand. The internal CA root (RSA 3072) was created in 2021 and expires in 2031.

Note: `legacy-reports` and `release-signing` are still enabled. Nobody has scheduled their deletion.
