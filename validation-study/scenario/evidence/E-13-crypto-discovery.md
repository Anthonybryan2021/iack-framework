# E-13: Cryptography discovery outputs

Collected by the developer on 2026-11-19. Output is trimmed to the relevant lines.

## patient-portal (public HTTPS)

```
$ openssl s_client -connect portal.larkspur.example:443 </dev/null 2>/dev/null | grep -Ei "group|temp key|signature type|Protocol"
Negotiated TLS1.3 group: X25519
Peer signature type: ECDSA
Protocol: TLSv1.3
```

## internal-api (mutual TLS)

```
$ openssl s_client -connect api.larkspur.example:8443 -cert portal-client.pem -key portal-client.key </dev/null 2>/dev/null | grep -Ei "group|signature type"
Negotiated TLS1.3 group: X25519MLKEM768
Peer signature type: RSA-PSS
```

## vpn-bastion (SSH)

```
$ ssh -v admin@bastion.larkspur.example exit 2>&1 | grep -E "kex: algorithm|host key algorithm"
debug1: kex: algorithm: sntrup761x25519-sha512
debug1: kex: host key algorithm: ssh-ed25519
```

## backup (SSH transfer to the managed service provider)

```
$ ssh -v backup@msp-backup.example exit 2>&1 | grep -E "kex: algorithm|host key algorithm"
debug1: kex: algorithm: curve25519-sha256
debug1: kex: host key algorithm: rsa-sha2-512
```

The backup data keys are wrapped with KMS key `backup-wrap` (RSA_4096, see E-11).

## imaging-pacs (DICOM over TLS to the clinics)

```
$ openssl s_client -connect pacs.larkspur.local:2762 -tls1_2 </dev/null 2>/dev/null | grep -E "Cipher is|Server Temp Key"
Server Temp Key: ECDH, prime256v1, 256 bits
New, TLSv1.2, Cipher is ECDHE-RSA-AES128-GCM-SHA256
```

## build-signing

Release signatures use `Ed25519` (key stored on build-signing).

## internal CA

```
$ openssl x509 -in larkspur-internal-ca.pem -noout -text | grep "Public Key Algorithm"
        Public Key Algorithm: rsaEncryption
                Public-Key: (3072 bit)
```

## Not collected

`ehr-db` (database encryption covered in E-09 and E-11), `hr-app` (SaaS, vendor would not share details) and `file-shares` were not checked.
