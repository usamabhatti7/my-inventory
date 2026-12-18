"""Security regression check for MyInventory v2.0: starts a throwaway server and probes every audited weakness.
Run:  python tools/security_check.py   (needs openpyxl)"""
import sys, threading, urllib.request, urllib.error, json, io, sqlite3, shutil, http.client, os, time
import tempfile; os.environ["MYINVENTORY_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import server, openpyxl
srv = server.make_server(0, "TOK", "BOOT1"); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
def req(method, path, body=None, headers=None, raw=None):
    h = {"Host": f"127.0.0.1:{port}", **(headers or {})}
    c = http.client.HTTPConnection("127.0.0.1", port); c.putrequest(method, path, skip_host=True)
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    if data is not None: h.setdefault("Content-Type", "application/json" if raw is None else "application/octet-stream"); h["Content-Length"] = str(len(data))
    for k, v in h.items(): c.putheader(k, v)
    c.endheaders(data); r = c.getresponse(); b = r.read(); return r.status, dict(r.getheaders()), b
ok = lambda name, cond: print(("PASS " if cond else "FAIL ") + name) or cond
res = []
s, h, b = req("GET", "/");                               res.append(ok("no cookie -> / is 403 and leaks nothing", s == 403 and b"TOK" not in b))
s, h, b = req("GET", "/api/bootstrap");                  res.append(ok("no cookie -> API 403", s == 403))
s, h, b = req("GET", "/?k=wrong");                       res.append(ok("wrong boot code rejected", s == 403))
s, h, b = req("GET", "/?k=BOOT1");                       ck = h.get("Set-Cookie", ""); res.append(ok("boot code -> 302 + HttpOnly SameSite=Strict cookie", s == 302 and "HttpOnly" in ck and "SameSite=Strict" in ck and "TOK" in ck))
s, _, _ = req("GET", "/?k=BOOT1");                       res.append(ok("boot code is one-time", s == 403))
C = {"Cookie": f"mi_{port}=TOK"}
s, h, b = req("GET", "/", headers=C);                    res.append(ok("page loads with cookie, no token in HTML, CSP set", s == 200 and b"TOK" not in b and b"__TOKEN__" not in b and "Content-Security-Policy" in h and h.get("X-Frame-Options") == "DENY"))
s, _, _ = req("GET", "/web/app.js", headers=C);          res.append(ok("static asset with cookie", s == 200))
s, _, _ = req("GET", "/web/../server.py", headers=C);    res.append(ok("path traversal blocked", s == 404))
s, _, _ = req("GET", "/api/bootstrap", headers={**C, "Host": "evil.example.com"}); res.append(ok("rebinding Host rejected", s == 403))
s, _, _ = req("POST", "/api/assets", {"category_id": 1}, {**C, "Origin": "http://evil.example.com"}); res.append(ok("cross-origin write rejected", s == 403))
s, _, b = req("GET", "/api/bootstrap", headers={"Cookie": f"mi_{port}=TOK2"}); res.append(ok("wrong cookie rejected", s == 403))
s, _, b = req("GET", "/api/bootstrap", headers=C); cat = json.loads(b)["categories"][0]["id"]; res.append(ok("API works with cookie", s == 200))
# oversize
c = http.client.HTTPConnection("127.0.0.1", port); c.putrequest("POST", "/api/assets", skip_host=True)
for k, v in {"Host": f"127.0.0.1:{port}", **C, "Content-Type": "application/json", "Content-Length": str(10**9)}.items(): c.putheader(k, v)
c.endheaders(); r = c.getresponse(); r.read(); res.append(ok("oversized body -> 413", r.status == 413))
# formula injection
s, _, b = req("POST", "/api/assets", {"category_id": cat, "model": '=HYPERLINK("http://evil","x")', "notes": "+cmd"}, C); aid = json.loads(b)["id"]
s, _, b = req("GET", "/api/export/assets", headers=C); cell = openpyxl.load_workbook(io.BytesIO(b)).active["C2"]
res.append(ok("export formula neutralised (stored as text)", cell.data_type == "s" and cell.value.startswith("=")))
# status validation
s, _, _ = req("POST", "/api/bulk", {"action": "status", "ids": [aid], "status": "<img onerror=1>"}, C); res.append(ok("arbitrary status rejected", s == 400))
s, _, _ = req("POST", "/api/bulk", {"action": "status", "ids": [aid], "status": "Repair"}, C); res.append(ok("valid status accepted", s == 200))
s, _, _ = req("GET", "/api/log?limit=abc", headers=C); res.append(ok("bad limit -> 400 not 500", s == 400))
# restore hardening
dbp = server.DB_PATH; evil = server.DB_PATH + ".evil"; shutil.copy(dbp, evil); e = sqlite3.connect(evil)
e.execute("CREATE TRIGGER t AFTER INSERT ON log BEGIN UPDATE assets SET status='Lost'; END"); e.commit(); e.close()
s, _, b = req("POST", "/api/restore", headers=C, raw=open(evil, "rb").read()); res.append(ok("restore with trigger rejected", s == 400 and b"unexpected" in b))
s, _, _ = req("POST", "/api/restore", headers=C, raw=b"not a db at all"); res.append(ok("restore of junk rejected", s == 400))
good = server.backup_bytes(); s, _, _ = req("POST", "/api/restore", headers=C, raw=good); res.append(ok("legit backup restores", s == 200))
# bad xlsx
s, _, _ = req("POST", "/api/import", headers=C, raw=b"PK\x03\x04junk"); res.append(ok("corrupt xlsx rejected cleanly", s == 400))
# open-url
for u, want in [("https://github.com/usamabhatti7/my-inventory", 200), ("https://github.com@evil.com/usamabhatti7/x", 400), ("https://evil.com/usamabhatti7/", 400), ("file:///c:/windows/system32/calc.exe", 400)]:
    import webbrowser; webbrowser.open = lambda *_: True
    s, _, _ = req("POST", "/api/open-url", {"url": u}, C); res.append(ok(f"open-url {u[:40]} -> {want}", s == want))
# reset makes snapshot
s, _, _ = req("POST", "/api/reset", {"confirm": "RESET"}, C); res.append(ok("reset snapshots first", s == 200 and os.path.exists(dbp + ".before_reset")))
# 500 does not leak internals
s, _, b = req("DELETE", "/api/assets?ids=1,x", headers=C); res.append(ok("malformed input -> generic 400", s == 400 and b"Traceback" not in b))
print(f"\n{sum(res)}/{len(res)} checks passed"); sys.exit(0 if all(res) else 1)
