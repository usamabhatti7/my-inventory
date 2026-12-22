# Security Policy

MyInventory is a single-user Windows desktop app. It runs a small web server bound to `127.0.0.1` only and stores data in `%APPDATA%\MyInventory`.

**Supported version:** the latest release (v2.6).

**Reporting a vulnerability:** please open a private report through the repository's *Security → Report a vulnerability* page rather than a public issue. Include steps to reproduce and the version number.

**Verifying a download:** every release includes `SHA256SUMS.txt`. In PowerShell run `Get-FileHash .\MyInventory_Setup.exe -Algorithm SHA256` and compare the result.

The full v2.0 audit is in [`docs/SECURITY_AUDIT_v2.0.md`](docs/SECURITY_AUDIT_v2.0.md).
