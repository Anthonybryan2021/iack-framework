# Larkspur Valley Health Co-op (fictional)

> **This organisation is fictional.** Any resemblance to a real organisation is coincidental. The configurations, logs and documents in `evidence/` were written for this study. They are not taken from any real system.

## Profile

- Community health co-operative with three clinics and about **120 staff**.
- Clinical records must be kept for **25 years** under the co-op's retention policy (see E-14).
- The IT team has 4 people: an IT manager, two system administrators and one developer. Security tooling is managed in-house, with a managed service provider for backups.

## Systems in scope

The assessment covers these **9 systems**:

| System | Purpose | Hosting |
|---|---|---|
| `patient-portal` | Web portal where patients book appointments and read results | Cloud VM |
| `internal-api` | API between the portal and clinical systems | Cloud VM |
| `ehr-db` | Electronic health record database | Cloud managed database |
| `backup` | Nightly backups of `ehr-db` and file shares | Managed service provider |
| `vpn-bastion` | Staff remote access (VPN) and SSH jump host for administrators | Cloud VM |
| `imaging-pacs` | Medical imaging archive (PACS), vendor appliance | On premises |
| `build-signing` | Builds and signs the portal and API releases | Cloud VM |
| `hr-app` | Payroll and HR records, vendor SaaS | SaaS |
| `file-shares` | Clinic file shares | On premises |

## What you are asked to do

Assess the co-op using the IACK metrics in [METRICS.md](METRICS.md), based **only** on the evidence in [evidence/](evidence/). If the evidence does not show something, treat it as not shown. Do not assume it exists.

The assessment has two parts:

1. **Eight security metrics**, two per pillar, scored from 0 to 1.
2. **A post-quantum inventory** built from the discovery outputs in E-13 and the retention schedule in E-14, then run through `iack-pqc`.

Follow the instructions in [../README.md](../README.md).
