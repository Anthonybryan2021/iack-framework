# E-05: Configuration drift scan, 2026-11-01

Monthly scan against CIS-based baselines. Scope: patient-portal, internal-api, vpn-bastion, build-signing, file-shares.

| Host | Drift items | First seen | Status |
|---|---|---|---|
| vpn-bastion | `PermitRootLogin yes` in sshd_config | 2026-08-01 | Open, no ticket |
| vpn-bastion | Password authentication enabled | 2026-08-01 | Open, no ticket |
| file-shares | SMBv1 enabled | 2026-10-01 | Open, ticket CHG-1182 "accepted until PACS upgrade" |
| internal-api | Audit logging disabled | 2026-11-01 | Open, new |

The other hosts show no drift.
