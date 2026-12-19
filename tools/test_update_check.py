"""Tests for the update check (v2.3): real failure reasons and the github.com fallback route.
Run:  python tools/test_update_check.py"""
import io, json, os, socket, ssl, sys, tempfile, urllib.error, urllib.request
os.environ["MYINVENTORY_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import server
res = []
def ok(n, c): print(("PASS " if c else "FAIL ") + n); res.append(bool(c))

class Resp:
    def __init__(s, body=b"", url=""): s._b, s._u = body, url
    def read(s, n=-1): return s._b
    def geturl(s): return s._u
    def __enter__(s): return s
    def __exit__(s, *a): return False

def run(api, head=None):
    """api / head: an exception to raise, or a Resp to return."""
    def fake(req, timeout=None):
        v = head if req.get_method() == "HEAD" else api
        if isinstance(v, BaseException): raise v
        return v
    real = urllib.request.urlopen; urllib.request.urlopen = fake
    try: return server.check_update()
    finally: urllib.request.urlopen = real

rel = lambda tag: Resp(json.dumps({"tag_name": tag, "name": "x", "published_at": "2026-12-19T00:00:00Z", "body": ""}).encode())
URL = urllib.error.URLError
boom = lambda reason: URL(reason)
http = lambda code: urllib.error.HTTPError("u", code, "m", {}, io.BytesIO(b""))

r = run(rel("v9.9.9")); ok("newer release is reported", r["latest"] == "9.9.9" and r["up_to_date"] is False)
r = run(rel("v" + server.VERSION)); ok("same version is up to date", r["up_to_date"] is True)
for name, exc, want in [("untrusted certificate (firewall inspecting HTTPS)", boom(ssl.SSLCertVerificationError("CERTIFICATE_VERIFY_FAILED")), "certificate"),
                        ("timeout", boom(socket.timeout("timed out")), "timeout"), ("DNS failure", boom(socket.gaierror(11001, "getaddrinfo failed")), "dns"),
                        ("connection reset", boom(ConnectionResetError()), "blocked"), ("TLS cut off", boom(ssl.SSLError("EOF")), "tls")]:
    r = run(exc, exc); ok(f"{name} -> '{want}' with a readable message", r.get("reason") == want and r["error"] == server.NET_REASONS[want] and "Check your internet" not in r["error"])
r = run(http(403), http(403)); ok("rate limit (403) is named as such", r.get("reason") == "rate")
r = run(http(404)); ok("no release published yet is not an error", r.get("up_to_date") is True and "error" not in r)
# second route
r = run(boom(socket.timeout("timed out")), Resp(url="https://github.com/usamabhatti7/my-inventory/releases/tag/v9.9.9"))
ok("API blocked but github.com reachable -> still finds the new version", r.get("latest") == "9.9.9" and "error" not in r)
r = run(http(403), Resp(url="https://github.com/usamabhatti7/my-inventory/releases/tag/v" + server.VERSION)); ok("fallback route also recognises 'up to date'", r.get("up_to_date") is True)
r = run(boom(socket.timeout("t")), Resp(url="https://github.com/usamabhatti7/my-inventory/releases")); ok("fallback with no tag in redirect -> reports the failure", "error" in r)
print(f"\n{sum(res)}/{len(res)} checks passed"); sys.exit(0 if all(res) else 1)
