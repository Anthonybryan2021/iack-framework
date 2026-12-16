# E-12: KMS key policies and logging (excerpt)

**Key policy for `ehr-tde`**

```json
{"Statement": [
  {"Sid": "KeyAdmins", "Principal": {"Role": "it-key-admin"}, "Action": ["kms:Create*", "kms:Describe*", "kms:Enable*", "kms:Disable*", "kms:ScheduleKeyDeletion", "kms:Put*"]},
  {"Sid": "KeyUse",    "Principal": {"Role": "ehr-db-service"}, "Action": ["kms:Encrypt", "kms:Decrypt", "kms:GenerateDataKey*"]}
]}
```

**Key policy for `backup-wrap`**

```json
{"Statement": [
  {"Sid": "Backup", "Principal": {"Role": "msp-backup-operator"}, "Action": "kms:*"}
]}
```

**Logging:** KMS API calls are recorded in the cloud audit log. Retention is set to **30 days**, and logs are not exported anywhere else. The co-op's logging standard requires 1 year.
