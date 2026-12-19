# MyInventory v2.0 Security Audit

**Scope:** `server.py`, `main.py`, `web/` (HTML, JS), `installer.iss`, `build_exe.bat`, `.github/workflows/build.yml`, repository history (v1.1 to v1.10).
**Method:** manual source review, live exploit probes against a running server (before and after fixes), headless-browser smoke test under the new CSP, `pip-audit` on build dependencies (no known vulnerabilities), `bandit` static analysis (remaining items are false positives: constant table names, `?`-placeholder joins, an empty-string token default), and a secrets scan of the full git history (nothing found).
**Threat model:** a local desktop app. Attackers considered: other users or processes on the same machine, a malicious website open in the user's browser, a malicious Excel or backup file, and the supply chain (CI, dependencies, installer).

## What was already good
All SQL is parameterised (no SQL injection found). Every dynamic value in the UI goes through an `esc()` HTML-escaper (no XSS found). Server binds to `127.0.0.1` only. Static-file serving blocks path traversal. Destructive actions need confirmation, and reset needs the typed word `RESET`. `.gitignore` keeps databases and spreadsheets out of git.

## Findings

| ID | Severity | Finding | Status in v2.0 |
|----|----------|---------|----------------|
| MI-01 | **High** | The session token was injected into `index.html`, which any process could fetch without authentication (`GET /`). Anyone who could reach the port (another Windows user on a shared or RDP machine, or any local process) obtained the token and full API access: read all employee names, emails and phones, restore a malicious backup, reset all data. *Proven by probe.* | Fixed: one-time launch code to `HttpOnly` + `SameSite=Strict` cookie; nothing secret in page content |
| MI-02 | **Medium** | No `Host` header validation, so a malicious website could use DNS rebinding to become same-origin with the local server and read the page (and token). *Proven by probe.* | Fixed: strict `Host` and `Origin` allow-list |
| MI-03 | **Medium** | Excel formula injection: asset text such as `=HYPERLINK(...)` was exported as a live formula. *Proven by probe.* | Fixed: all text cells written as strings |
| MI-04 | **Medium** | Backup restore only checked for four table names. A crafted `.db` could carry triggers that silently alter data on every future write. *Proven by probe.* | Fixed: integrity check, triggers and views rejected, size limit |
| MI-05 | **Medium** | CI supply chain: third-party Actions referenced by mutable tag, whole job had `contents: write`, unpinned `pip install`, no checksums. | Fixed: SHA-pinned actions, read-only build job, separate release job, pinned requirements, `SHA256SUMS.txt` |
| MI-06 | **Medium** | Installer and update path are unsigned and the in-app updater only opens the download page. Users cannot cryptographically tell a tampered installer from the real one. | Mitigated (checksums published). **Open:** obtain a code-signing certificate |
| MI-07 | Low | Excel import: no size, archive-expansion or row limit; `defusedxml` not enforced. | Fixed |
| MI-08 | Low | No request body size limit (memory exhaustion by a local client). | Fixed |
| MI-09 | Low | No Content-Security-Policy or other security headers. | Fixed (strict CSP, no inline script) |
| MI-10 | Low | Bulk status update accepted any string (stored arbitrary values, used in a CSS class name). | Fixed |
| MI-11 | Low | Unexpected errors returned Python exception text to the browser; non-numeric input produced HTTP 500. | Fixed: generic message, details in local `error.log` |
| MI-12 | Low | `open-url` allow-list was a string prefix check; `MYINVENTORY_UPDATE_URL` override worked in the installed app. | Fixed: parsed URL validation; override ignored when frozen; HTTPS only |
| MI-13 | Low | "Reset all data" kept no copy. | Fixed: automatic `.before_reset` snapshot |
| MI-14 | Low | Token compared with `!=`, accepted in query strings (ends up in URLs). | Fixed: constant-time compare, query-string auth removed |

## Residual risks (accepted or open)
1. **Data at rest is not encrypted.** `%APPDATA%\MyInventory\myinventory.db` and its `.before_*` copies hold employee contact details. Rely on Windows account security and BitLocker.
2. **No in-app login.** Anyone using the same Windows account can open the app. The app is designed as single-user.
3. **Launch code on the command line.** The one-time code is passed to the browser in its start URL for a few seconds. It is single-use and expires after 3 minutes, but a same-user process watching process creation could race it.
4. **Unsigned installer** (MI-06). Windows SmartScreen will warn until it is signed.
5. **`style-src 'unsafe-inline'`** remains because the UI uses inline `style` attributes. Scripts are fully locked down.

## v2.1 addendum (undo / redo)
The new `/api/undo`, `/api/redo` and `/api/history` endpoints sit behind the same session-cookie, `Host` and `Origin` checks as every other endpoint. Undo snapshots are kept in process memory only (never written to disk), are capped at 50 steps and 300,000 rows, and are discarded when the app closes. They hold the same employee and asset data as the database, so the residual-risk notes above apply unchanged. The activity log is excluded from rollback, so an undo cannot be used to erase the audit trail.

## v2.3 addendum (update check)
The update check can now run from the app window, so the CSP `connect-src` directive allows `https://api.github.com` in addition to the app itself. The request is read-only, sent without cookies or referrer, and the response is used only to compare version numbers. The server-side check reports a short, fixed set of error categories and never returns raw exception text.

## Re-test
Run `python tools/security_check.py`. It starts a throwaway server with a temporary database and probes every fixed finding above (27 checks, all passing for v2.0 and v2.1).
