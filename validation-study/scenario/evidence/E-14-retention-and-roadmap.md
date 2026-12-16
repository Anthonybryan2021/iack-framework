# E-14: Data retention schedule and IT migration estimates

**Retention schedule (excerpt)**

| Data | Keep for |
|---|---|
| Clinical records (EHR), including backups | 25 years |
| Medical images (PACS) | 15 years |
| HR and payroll records | 7 years |
| Patient portal session and messaging data | 1 year |
| Signed software releases | No confidentiality requirement |

**IT manager's estimate of time to move each system to post-quantum or hybrid cryptography**

| System | Estimate | Note |
|---|---|---|
| patient-portal | 1 year | Depends on the load balancer supporting hybrid key exchange |
| internal-api | 0 | Already negotiates a hybrid group |
| vpn-bastion | 0 | Already uses a hybrid SSH key exchange |
| backup | 2 years | Depends on the managed service provider, and on replacing `backup-wrap` |
| imaging-pacs | 4 years | Depends on a vendor appliance replacement |
| build-signing | 2 years | Waiting for tooling support for ML-DSA signatures |
