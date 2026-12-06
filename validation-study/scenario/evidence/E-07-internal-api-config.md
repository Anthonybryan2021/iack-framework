# E-07: internal-api service authentication configuration (excerpt)

```yaml
# internal-api/config/production.yaml
server:
  tls:
    enabled: true
    client_auth: require          # mutual TLS
    client_ca: /etc/pki/larkspur-internal-ca.pem
allowed_clients:
  - CN=patient-portal.larkspur.example
upstreams:
  ehr:
    url: postgres://ehr-db.larkspur.example:5432/ehr
    auth: password
    credentials_file: /etc/internal-api/ehr-db.env
```

Client certificates for patient-portal are issued by the internal CA (see E-13) and expire after 1 year.
