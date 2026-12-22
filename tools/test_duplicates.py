"""Tests for duplicate-user protection (v2.5): create/edit checks, import reuse, duplicate finder and merge.
Run:  python tools/test_duplicates.py   (needs openpyxl)"""
import http.client, io, json, os, sys, tempfile, threading
os.environ["MYINVENTORY_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import openpyxl, server
res = []
def ok(n, c): print(("PASS " if c else "FAIL ") + n); res.append(bool(c))

# --- normalisation
ok("name: case, spacing, dots", server.norm_name("  Umair   SHOAIB ") == server.norm_name("umair shoaib") == "umair shoaib")
ok("name: M. / Mohd / Muhammad are the same", server.norm_name("M. Dawood Anwar") == server.norm_name("Muhammad Dawood Anwar") == server.norm_name("Mohd Dawood Anwar"))
ok("name: different people stay different", server.norm_name("Ali Khan") != server.norm_name("Ali Raza"))
ok("code: padding and spaces ignored", server.norm_code(" 04294 ") == server.norm_code("4294") == "4294" and server.norm_code("EMP-7") == "emp-7")

srv = server.make_server(0, "TOK", "BOOT"); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
H = {"Host": f"127.0.0.1:{port}", "Cookie": f"mi_{port}=TOK", "Content-Type": "application/json"}
def call(m, p, b=None, raw=None):
    cn = http.client.HTTPConnection("127.0.0.1", port); hd = dict(H)
    if raw is not None: hd["Content-Type"] = "application/octet-stream"
    cn.request(m, p, raw if raw is not None else (json.dumps(b) if b is not None else None), hd); r = cn.getresponse(); d = r.read()
    try: return r.status, json.loads(d)
    except Exception: return r.status, d
dep = {n: call("POST", "/api/departments", {"name": n})[1]["id"] for n in ("MIS", "Sales", "Accounts")}
cat = call("GET", "/api/bootstrap")[1]["categories"][1]["id"]
def add(name, code="", d="MIS", **kw): return call("POST", "/api/employees", {"name": name, "emp_code": code, "department_id": dep[d], **kw})

# --- create
s, a = add("Umair Shoaib", "4294"); ok("first user is created", s == 200)
s, r = add("Someone Else", "4294"); ok("same Employee ID is blocked", s == 409 and r["duplicate"] == "code" and "Umair Shoaib" in r["error"] and r["matches"][0]["id"] == a["id"])
s, r = add("Someone Else", " 04294 "); ok("...even padded with zeros or spaces", s == 409 and r["duplicate"] == "code")
s, r = add("umair  shoaib", ""); ok("same name with no ID needs confirmation", s == 409 and r["duplicate"] == "name" and r["matches"][0]["name"] == "Umair Shoaib")
s, r = call("POST", "/api/employees", {"name": "umair  shoaib", "emp_code": "", "force": True}); ok("...and goes through when confirmed", s == 200); twin = r["id"]
s, r = add("Umair Shoaib", "5000"); ok("same name as a user with no ID still warns (could be the same person)", s == 409 and r["duplicate"] == "name")
add("Ali Raza", "1"); s, _ = add("ali  raza", "2"); ok("same name but two different Employee IDs = two different people, no warning", s == 200)
s, r = add("Muhammad Dawood Anwar", "4213"); s2, r2 = add("M. Dawood Anwar", ""); ok("'M.' vs 'Muhammad' is caught as the same name", s2 == 409 and r2["duplicate"] == "name")
b = add("Ex Employee", "7001", status="Inactive")[1]; s, r = add("Newcomer", "7001"); ok("former users count too", s == 409 and "former user" in r["error"])

# --- edit
s, _ = call("PUT", f"/api/employees/{twin}", {"name": "umair  shoaib", "designation": "Sales Coordinator"}); ok("editing an unrelated field of an existing look-alike is allowed", s == 200)
s, r = call("PUT", f"/api/employees/{twin}", {"name": "Umair Shoaib", "emp_code": "4294"}); ok("giving a user someone else's Employee ID is blocked", s == 409 and r["duplicate"] == "code")
s, _ = call("PUT", f"/api/employees/{a['id']}", {"name": "Umair Shoaib", "emp_code": "4294", "location": "Lahore"}); ok("a user can keep their own Employee ID", s == 200)
t = add("Temp Person", "")[1]; s, r = call("PUT", f"/api/employees/{t['id']}", {"name": "Muhammad Dawood Anwar"}); ok("renaming (no ID) onto an existing name asks for confirmation", s == 409 and r["duplicate"] == "name")
s, _ = call("PUT", f"/api/employees/{b['id']}", {"name": "Muhammad Dawood Anwar", "emp_code": "7001", "status": "Inactive"}); ok("renaming onto a name whose owner has a different ID is fine", s == 200)

# --- import reuses people
server.HISTORY.clear()
def sheet(rows):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Head Office Devices"
    ws.append(["Department", "Name", "Designation", "Device Provided", "MAC Address", "Model", "CPU", "Storage + Memory", "Display", "Mouse Keyboard", "Mousepad", "Headphones", "Mobile", "USB/HDD", "Status"]); ws.append(["Sales"])
    for code, name in rows: ws.append([code, name, "Exec", "Desktop", "", "OptiPlex", "i5", "8 GB", "", "", "No", "No", "No", "", "Active"])
    bio = io.BytesIO(); wb.save(bio); return bio.getvalue()
n0 = len(call("GET", "/api/employees")[1])
s, st = call("POST", "/api/import", raw=sheet([("4294", "Umair Shoaib"), ("04294", "UMAIR SHOAIB"), ("", "Umair Shoaib")]))
ok("import: same Employee ID / same name rows reuse the existing user", s == 200 and st["users"] == 0 and st["existing"] >= 1 and len(call("GET", "/api/employees")[1]) == n0)
ok("import: the equipment is still added", st["assets"] == 3)
s, st = call("POST", "/api/import", raw=sheet([("", "Brand New"), ("9100", "Brand New"), ("9100", "Brand  New")]))
users = [u for u in call("GET", "/api/employees")[1] if u["name"] == "Brand New"]
ok("import: a blank-ID row and its later ID row become ONE user, ID filled in", len(users) == 1 and users[0]["emp_code"] == "9100" and st["users"] == 1)
s, st = call("POST", "/api/import", raw=sheet([("1111", "Same Name"), ("2222", "Same Name")]))
ok("import: same name with different IDs stays two people", st["users"] == 2)

# --- finder
d1 = add("Hafiz Naqash", "4272")[1]; d2 = call("POST", "/api/employees", {"name": "Hafiz  Naqash", "emp_code": "4272", "force": True})
ok("setup: finder fixture (same ID) refused at creation, as designed", d2[0] == 409)
s, f = call("GET", "/api/repair/duplicate-users")
kinds = {g["label"]: g for g in f["groups"]}
ok("finder lists the same-name pair (Umair, no ID vs ID 4294)", any(g["kind"] == "name" and {u["name"].lower().replace("  ", " ") for u in g["users"]} == {"umair shoaib"} and len(g["users"]) == 2 for g in f["groups"]))
ok("finder does not group 'Umair Shoaib 5000' with the 4294 person's twin", all(len(g["users"]) == 2 for g in f["groups"] if "umair" in g["label"].lower()))
ok("finder keeps different-ID same-name people apart ('Same Name')", not any("same name: same name" in g["label"].lower() for g in f["groups"]))
g = next(g for g in f["groups"] if "umair" in g["label"].lower()); keeper = g["keep"]
ok("suggested keeper is the record with an Employee ID", next(u for u in g["users"] if u["id"] == keeper)["emp_code"] == "4294")

# build a same-ID duplicate via the restore path (older data) to test the 'code' group and merge with equipment
c = server.conn(); c.execute("INSERT INTO employees(emp_code,name,designation,department_id,status,created) VALUES ('8888','Legacy One','Mgr',?,'Active','x')", (dep["Sales"],))
c.execute("INSERT INTO employees(emp_code,name,designation,department_id,status,created) VALUES ('08888','L. Legacy','',NULL,'Active','x')"); c.commit()
ids = [r["id"] for r in server.rows(c, "SELECT id FROM employees WHERE emp_code IN ('8888','08888') ORDER BY id")]
c.execute("INSERT INTO assets(tag,category_id,model,status,employee_id,created) VALUES ('ZZZ-1',?,'Dell','Assigned',?,'x')", (cat, ids[1])); c.commit(); c.close()
s, f = call("GET", "/api/repair/duplicate-users"); cg = next(g for g in f["groups"] if g["kind"] == "code")
ok("finder: same Employee ID (even padded) is a certain duplicate, listed first", f["groups"][0]["kind"] == "code" and {u["id"] for u in cg["users"]} == set(ids))
server.HISTORY.clear()
s, r = call("POST", "/api/repair/duplicate-users", {"merges": [{"keep": ids[0], "remove": [ids[1]]}]})
ok("merge reports 1 user merged, 1 item moved", s == 200 and r["merged"] == 1 and r["moved"] == 1)
ok("merge: user is gone, equipment now belongs to the kept user", call("GET", f"/api/employees/{ids[1]}")[0] == 404 and [a["tag"] for a in call("GET", f"/api/employees/{ids[0]}")[1]["assets"]] == ["ZZZ-1"])
ok("merge: one undo step with a clear label", server.HISTORY.status()["undo_count"] == 1 and server.HISTORY.status()["undo"].startswith("Merge"))
call("POST", "/api/undo"); ok("undo restores both users and the equipment's owner", call("GET", f"/api/employees/{ids[1]}")[0] == 200 and call("GET", f"/api/employees/{ids[1]}")[1]["assets"][0]["tag"] == "ZZZ-1")
# fill-in of blanks
call("POST", "/api/repair/duplicate-users", {"merges": [{"keep": ids[1], "remove": [ids[0]]}]}); k = call("GET", f"/api/employees/{ids[1]}")[1]
ok("merge fills blank fields from the removed record", k["designation"] == "Mgr" and k["department"] == "Sales")
ok("bad merge requests are rejected", call("POST", "/api/repair/duplicate-users", {"merges": [{"keep": 1, "remove": [1]}]})[0] == 400 and call("POST", "/api/repair/duplicate-users", {"merges": []})[0] == 400 and call("POST", "/api/repair/duplicate-users", {"merges": [{"keep": 99999, "remove": [1]}]})[0] == 400)
print(f"\n{sum(res)}/{len(res)} checks passed"); sys.exit(0 if all(res) else 1)
