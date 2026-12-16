# E-08: EHR database credentials (redacted)

```
# /etc/internal-api/ehr-db.env   (mode 0644, owner root)
EHR_DB_USER=api_service
EHR_DB_PASSWORD=****************     # redacted for this study
# last changed: 2023-04-12 (per password manager entry)
```

From the IT manager: "The same `api_service` account and password are also used by the nightly reporting script on file-shares. Rotating it means updating both places, so we have not done it since 2023."
