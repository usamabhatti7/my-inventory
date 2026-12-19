"""Tests for keyboard / mouse handling (v2.2): Excel import splitting and the one-click repair.
Run:  python tools/test_peripherals.py   (needs openpyxl)"""
import http.client, io, json, os, sys, tempfile, threading
os.environ["MYINVENTORY_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import openpyxl, server
res = []
def ok(n, c): print(("PASS " if c else "FAIL ") + n); res.append(bool(c))

# --- splitter
sp = server.split_peripherals
ok("brand first, no separator", sp("Dell Keyboard Logitech Mouse") == ["Dell Keyboard", "Logitech Mouse"])
ok("line break", sp("Dell Keyboard\nLogitech Mouse") == ["Dell Keyboard", "Logitech Mouse"])
ok("keyword first", sp("Keyboard Dell Mouse Logitech") == ["Keyboard Dell", "Mouse Logitech"])
ok("and / pipe / semicolon / plus", all(len(sp(s)) == 2 for s in ("HP Keyboard and HP Mouse", "A Keyboard | B Mouse", "A Keyboard; B Mouse", "A Keyboard + B Mouse")))
ok("single device untouched", sp("Dell Keyboard") == ["Dell Keyboard"] and sp("Logitech M90 Mouse") == ["Logitech M90 Mouse"])
ok("Mousepad is not a mouse", server.periph_kind("Mousepad") is None and server.periph_kind("Gaming Mousepad Keyboard") == "Keyboard")

# --- import
server.init_db()
wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Devices"
ws.append(["Department", "Name", "Designation", "Device Provided", "MAC Address", "Model", "CPU", "Storage + Memory", "Display", "Mouse Keyboard", "Mousepad", "Headphones", "Mobile", "USB/HDD", "Status"])
ws.append(["Supply Chain"])
cases = ["Dell Keyboard\nLogitech Mouse", "Dell Keyboard Logitech Mouse", "Dell Keyboard / Logitech Mouse", "Keyboard Dell Mouse Logitech", "Wireless Mouse", "No"]
for i, v in enumerate(cases): ws.append([str(7000 + i), f"User {i}", "Mgr", "Desktop", "", "OptiPlex", "i5", "8 GB | 128 GB SSD", "", v, "Yes", "No", "No", "", "Active"])
b = io.BytesIO(); wb.save(b); c = server.conn(); server.import_xlsx(c, b.getvalue()); c.commit()
def held(n): return [(x["cat"], x["model"]) for x in server.rows(c, "SELECT c.name cat,a.model FROM assets a JOIN categories c ON c.id=a.category_id JOIN employees e ON e.id=a.employee_id WHERE e.name=? AND c.name IN ('Keyboard','Mouse') ORDER BY a.id", (n,))]
for i in range(4): ok(f"import case {i} gives a separate keyboard and mouse", [k for k, _ in held(f"User {i}")] == ["Keyboard", "Mouse"])
ok("a lone mouse becomes a Mouse asset", held("User 4") == [("Mouse", "Wireless Mouse")])
ok("'No' creates nothing", held("User 5") == [])

# --- repair of data imported by older versions
srv = server.make_server(0, "TOK", "BOOT"); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
H = {"Host": f"127.0.0.1:{port}", "Cookie": f"mi_{port}=TOK", "Content-Type": "application/json"}
def call(m, p, body=None):
    cn = http.client.HTTPConnection("127.0.0.1", port); cn.request(m, p, json.dumps(body) if body is not None else None, H); r = cn.getresponse(); return r.status, json.loads(r.read())
cats = {x["name"]: x["id"] for x in call("GET", "/api/bootstrap")[1]["categories"]}
dep = call("POST", "/api/departments", {"name": "Legacy"})[1]["id"]; emp = call("POST", "/api/employees", {"name": "Muhammad Gulfam", "department_id": dep})[1]["id"]
bad = call("POST", "/api/assets", {"category_id": cats["Keyboard"], "model": "Dell Keyboard Logitech Mouse", "employee_id": emp, "ownership": "Company"})[1]
good = call("POST", "/api/assets", {"category_id": cats["Keyboard"], "model": "Dell Keyboard", "employee_id": emp})[1]
other = call("POST", "/api/assets", {"category_id": cats["Mouse"], "model": "HP Mouse", "employee_id": emp})[1]
bad = call("GET", f"/api/assets/{bad['id']}")[1]
server.HISTORY.clear()
s, p = call("GET", "/api/repair/peripherals"); ok("preview finds exactly the broken item", p["count"] == 1 and p["items"][0]["tag"] == bad["tag"] and p["new_assets"] == 1)
ok("preview changes nothing", call("GET", f"/api/assets/{bad['id']}")[1]["model"] == "Dell Keyboard Logitech Mouse")
s, r = call("POST", "/api/repair/peripherals"); ok("repair reports 1 split, 1 new asset", s == 200 and r["split"] == 1 and r["created"] == 1)
fixed = call("GET", f"/api/assets/{bad['id']}")[1]
ok("original keeps its tag and becomes the keyboard", fixed["tag"] == bad["tag"] and fixed["model"] == "Dell Keyboard" and fixed["employee_id"] == emp and fixed["ownership"] == "Company")
mine = call("GET", f"/api/assets?employee_id={emp}")[1]
newm = [a for a in mine if a["model"] == "Logitech Mouse"]
ok("a new Mouse asset exists with its own tag and the same user", len(newm) == 1 and newm[0]["category"] == "Mouse" and newm[0]["tag"] != bad["tag"] and newm[0]["employee_id"] == emp and newm[0]["status"] == fixed["status"])
ok("untouched items stay untouched", call("GET", f"/api/assets/{good['id']}")[1]["model"] == "Dell Keyboard" and call("GET", f"/api/assets/{other['id']}")[1]["model"] == "HP Mouse")
ok("running the repair again finds nothing", call("GET", "/api/repair/peripherals")[1]["count"] == 0)
ok("repair is one undo step with a clear label", server.HISTORY.status()["undo_count"] == 1 and server.HISTORY.status()["undo"].startswith("Repair"))
call("POST", "/api/undo"); ok("undo puts the combined item back and removes the new mouse", call("GET", f"/api/assets/{bad['id']}")[1]["model"] == "Dell Keyboard Logitech Mouse" and not [a for a in call("GET", f"/api/assets?employee_id={emp}")[1] if a["model"] == "Logitech Mouse"])
print(f"\n{sum(res)}/{len(res)} checks passed"); sys.exit(0 if all(res) else 1)
