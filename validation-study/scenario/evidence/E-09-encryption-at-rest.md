# E-09: Encryption at rest settings

Exported on 2026-11-18 from the cloud provider console and the endpoint management tool. The imaging-pacs and hr-app rows are statements by their vendors.

| System | Data | Encryption at rest | Key |
|---|---|---|---|
| ehr-db | Clinical records | Enabled (provider transparent data encryption) | KMS key `ehr-tde` |
| backup | Backups of ehr-db and file shares | Enabled, AES-256-GCM; data keys wrapped with KMS key `backup-wrap` | KMS key `backup-wrap` |
| imaging-pacs | Medical images | **Not enabled**: vendor states the appliance's storage encryption needs firmware 7.x, and the clinic runs 6.4 | n/a |
| file-shares | Clinic documents, including some referral letters | BitLocker on data volume | TPM |
| patient-portal, internal-api | Temporary files only, no clinical data stored | Cloud disk encryption, provider default | Provider-managed |
| Staff laptops (74) | Varies | BitLocker on 70; 4 not encrypted (old devices due for replacement) | TPM |
| hr-app | HR records | Vendor SOC 2 report states encryption at rest | Vendor-managed |
