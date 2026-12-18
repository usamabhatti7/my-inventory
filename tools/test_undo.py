"""Functional tests for undo / redo (v2.1). Starts a throwaway server with a temporary database.
Run:  python tools/test_undo.py   (needs openpyxl)"""
import http.client, json, os, sys, tempfile, threading
os.environ["MYINVENTORY_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import server

srv = server.make_server(0, "TOK", "BOOT"); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
H = {"Host": f"127.0.0.1:{port}", "Cookie": f"mi_{port}=TOK", "Content-Type": "application/json"}
def call(m, p, b=None):
    c = http.client.HTTPConnection("127.0.0.1", port); c.request(m, p, json.dumps(b) if b is not None else None, H)
    r = c.getresponse(); d = r.read()
    try: return r.status, json.loads(d)
    except Exception: return r.status, d
res = []
def ok(name, cond): print(("PASS " if cond else "FAIL ") + name); res.append(bool(cond))

_, boot = call("GET", "/api/bootstrap"); cat = boot["categories"][1]["id"]            # Laptop
_, dep = call("POST", "/api/departments", {"name": "IT"}); dep = dep["id"]
_, e1 = call("POST", "/api/employees", {"name": "Muhammad Ahmad", "department_id": dep}); e1 = e1["id"]
_, e2 = call("POST", "/api/employees", {"name": "Sheikh Tahir", "department_id": dep}); e2 = e2["id"]
_, a = call("POST", "/api/assets", {"category_id": cat, "model": "Dell Latitude E5520", "employee_id": e1}); a = a["id"]
asset = lambda: call("GET", f"/api/assets/{a}")[1]
hist = lambda: call("GET", "/api/history")[1]

ok("history reports undo available, nothing to redo", hist()["undo"] and hist()["redo"] is None)
issued = asset()["assigned_date"]
call("POST", f"/api/assets/{a}/return", {})                                            # the accident from the screenshot
ok("return took effect", asset()["employee_id"] is None and asset()["status"] == "In Stock")
ok("label describes the action", "Returned" in hist()["undo"] and "LAP-" in hist()["undo"])
s, r = call("POST", "/api/undo"); ok("undo returns 200", s == 200)
x = asset(); ok("undo restores holder, status and issue date", x["employee_id"] == e1 and x["status"] == "Assigned" and x["assigned_date"] == issued)
ok("redo now available", hist()["redo"] is not None)
call("POST", "/api/redo"); ok("redo re-applies the return", asset()["employee_id"] is None)
call("POST", "/api/undo")
log = call("GET", f"/api/log?asset_id={a}")[1]; acts = [l["action"] for l in log]
ok("audit trail kept: original Returned entry still present", "Returned" in acts)
ok("audit trail shows Undo and Redo entries on the asset", "Undo" in acts and "Redo" in acts)

# new action after an undo clears redo
call("POST", f"/api/assets/{a}/return", {}); call("POST", "/api/undo")
call("PUT", f"/api/assets/{a}", {"category_id": cat, "model": "Edited", "employee_id": e1, "status": "Assigned"})
ok("new change clears redo stack", hist()["redo"] is None)
call("POST", "/api/undo"); ok("undo of an edit restores the old model", asset()["model"] == "Dell Latitude E5520")

# delete user with equipment, then undo
s, _ = call("DELETE", f"/api/employees/{e1}?return=1"); ok("delete user (returns assets)", s == 200 and call("GET", f"/api/employees/{e1}")[0] == 404)
call("POST", "/api/undo")
u = call("GET", f"/api/employees/{e1}")[1]
ok("undo brings back the user with the same id and name", u["name"] == "Muhammad Ahmad")
ok("undo restores the equipment assignment too", asset()["employee_id"] == e1)

# bulk transfer is one undo step
call("POST", "/api/assets", {"category_id": cat, "model": "Second", "employee_id": e1})
n_before = hist()["undo_count"]
call("POST", f"/api/employees/{e1}/transfer", {"to": e2})
ok("transfer is a single undo step", hist()["undo_count"] == n_before + 1)
call("POST", "/api/undo")
ok("undo reverses the whole transfer", all(x["employee_id"] == e1 for x in call("GET", f"/api/assets?employee_id={e1}")[1]) and len(call("GET", f"/api/assets?employee_id={e1}")[1]) == 2)

# reset is undoable
call("POST", "/api/reset", {"confirm": "RESET"}); ok("reset wipes", boot and call("GET", "/api/assets")[1] == [])
call("POST", "/api/undo"); ok("undo brings everything back after reset", len(call("GET", "/api/assets")[1]) == 2 and len(call("GET", "/api/employees")[1]) == 2)

# no-ops and failures leave history alone
cnt = hist()["undo_count"]
call("PUT", "/api/settings", {"appearance": {"mode": "dark"}}); ok("settings change is not an undo step", hist()["undo_count"] == cnt)
s, _ = call("POST", "/api/assets", {"category_id": 9999}); ok("failed request rejected", s == 400)
ok("failed request is not an undo step", hist()["undo_count"] == cnt)
s, _ = call("POST", "/api/assets/999/return", {}); ok("request on a missing item fails", s == 404 and hist()["undo_count"] == cnt)

# empty stacks
server.HISTORY.clear()
s, r = call("POST", "/api/undo"); ok("undo on empty stack -> 409", s == 409)
s, r = call("POST", "/api/redo"); ok("redo on empty stack -> 409", s == 409)

# cap
for i in range(server.MAX_UNDO + 7): call("POST", "/api/departments", {"name": f"D{i}"})
ok(f"undo stack capped at {server.MAX_UNDO}", hist()["undo_count"] == server.MAX_UNDO)

# restore clears history
b = server.backup_bytes(); c = http.client.HTTPConnection("127.0.0.1", port); c.request("POST", "/api/restore", b, {**H, "Content-Type": "application/octet-stream"}); c.getresponse().read()
ok("restoring a backup clears undo history", hist()["undo_count"] == 0)
print(f"\n{sum(res)}/{len(res)} checks passed"); sys.exit(0 if all(res) else 1)
