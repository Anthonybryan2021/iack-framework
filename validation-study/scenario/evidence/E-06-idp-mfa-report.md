# E-06: Identity provider MFA report

Exported 2026-11-18.

- Active user accounts: **120**
- Enrolled in MFA: **112** (93%)
- MFA enforced by conditional access for: all users signing in from outside the clinic network; all 6 administrator accounts, always; VPN sign-in.
- Users not enrolled (8): all clinic front-desk staff on shared reception PCs. Access is allowed from inside the clinic network without MFA.

**MFA methods in use**

| Method | Users |
|---|---|
| Authenticator app push with number matching | 64 |
| SMS one-time code | 46 |
| FIDO2 security key | 2 (both administrators) |

**Excluded from MFA:** 3 "break-glass" emergency administrator accounts. Passwords are kept in a sealed envelope in the IT manager's safe. No alert is configured for their sign-in.
