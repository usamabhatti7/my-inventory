"""Tests for equipment-by-location (v2.9). Run:  python tools/test_locations.py   (needs openpyxl)"""
import http.client, io, json, os, sys, tempfile, threading
os.environ["MYINVENTORY_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import openpyxl, server
res = []
def ok(n, c): print(("PASS " if c else "FAIL ") + n); res.append(bool(c))
srv = server.make_server(0, "TOK", "BOOT"); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
H = {"Host": f"127.0.0.1:{port}", "Cookie": f"mi_{port}=TOK", "Content-Type": "application/json"}
def call(m, p, b=None, raw=False):
    cn = http.client.HTTPConnection("127.0.0.1", port); cn.request(m, p, json.dumps(b) if b is not None else None, H); r = cn.getresponse(); d = r.read()
    return r.status, (d if raw else json.loads(d))
cats = {x["name"]: x["id"] for x in call("GET", "/api/bootstrap")[1]["categories"]}
dep = call("POST", "/api/departments", {"name": "Sales"})[1]["id"]
def emp(name, loc, code=""): return call("POST", "/api/employees", {"name": name, "location": loc, "emp_code": code, "department_id": dep})[1]["id"]
def asset(cat, e=None, status=None, model=""):
    b = {"category_id": cats[cat], "model": model, "employee_id": e}
    if status: b["status"] = status
    return call("POST", "/api/assets", b)[1]["id"]

# the head-office name is written many ways; other cities too
ho1, ho2, ho3, ho4 = emp("A One", "Head office", "1"), emp("B Two", "  Head   Office "), emp("C Three", "HO"), emp("D Four", "HEAD OFFICE", "4")
fsd1, fsd2, lhr, blank = emp("E Five", "Faisalabad", "5"), emp("F Six", "faisalabad "), emp("G Seven", "Lahore", "7"), emp("H Eight", "")
for e in (ho1, ho2, ho3, ho4): asset("Laptop", e)
asset("Desktop", ho1)
asset("Laptop", fsd1); asset("Laptop", fsd2); asset("Laptop", lhr); asset("Laptop", blank)
asset("Laptop"); asset("Laptop"); asset("Laptop", status="Repair")              # not issued (3, one of them in repair)
asset("Laptop", ho1, status="Retired"); asset("Laptop", fsd1, status="Lost")    # not on the premises any more: not counted
asset("Laptop Bag", ho2); asset("Laptop Bag", fsd1)

s, L = call("GET", "/api/locations"); rows = {r["key"]: r for r in L["rows"]}
ok("endpoint answers with rows, categories and a total", s == 200 and L["total"] == 14 and "Laptop" in L["categories"])
ok("'Head office', '  Head   Office ', 'HO' and 'HEAD OFFICE' are one head-office bucket", sum(r["counts"].get("Laptop", 0) for r in L["rows"] if r["kind"] == "head") == 4 and len([r for r in L["rows"] if r["kind"] == "head"]) == 2)
ok("head office rows sort first, and are counted per category", L["rows"][0]["kind"] == "head" and sum(r["counts"].get("Desktop", 0) for r in L["rows"] if r["kind"] == "head") == 1 and sum(r["counts"].get("Laptop Bag", 0) for r in L["rows"] if r["kind"] == "head") == 1)
ok("'Faisalabad' / 'faisalabad ' merge into one location with the most common spelling", rows["faisalabad"]["counts"]["Laptop"] == 2 and rows["faisalabad"]["name"] in ("Faisalabad", "faisalabad") and rows["faisalabad"]["kind"] == "location")
ok("other cities are separate rows", rows["lahore"]["counts"]["Laptop"] == 1)
ok("a holder with no location is its own bucket", rows["__none"]["kind"] == "none" and rows["__none"]["counts"]["Laptop"] == 1)
ok("unissued items are 'In stock' whatever their status (3 laptops)", rows["__stock"]["kind"] == "stock" and rows["__stock"]["counts"]["Laptop"] == 3)
ok("retired and lost items are not counted anywhere", sum(r["counts"].get("Laptop", 0) for r in L["rows"]) == 4 + 2 + 1 + 1 + 3)
ok("in-stock and no-location rows come last", [r["kind"] for r in L["rows"]][-2:] == ["none", "stock"])
ok("dashboard carries the same summary", call("GET", "/api/dashboard")[1]["locations"]["total"] == 14)

# filters
f = lambda q: call("GET", "/api/assets?" + q)[1]
ok("filter: Laptops at head office = 4", len(f("category=Laptop&location=__head")) == 4)
ok("filter: Laptops at other locations = 3 (Faisalabad x2, Lahore)", len(f("category=Laptop&location=__other")) == 3)
ok("filter: Laptops in stock = 3", len(f("category=Laptop&location=__stock")) == 3)
ok("filter: Laptops with a holder who has no location = 1", len(f("category=Laptop&location=__none")) == 1)
ok("filter by a named location (any spelling of the key)", len(f("category=Laptop&location=Faisalabad")) == 2 and len(f("category=Laptop&location=FAISALABAD")) == 2)
ok("filter counts match the summary exactly (retired/lost hidden)", len(f("category=Laptop&location=__head")) == sum(r["counts"].get("Laptop", 0) for r in L["rows"] if r["kind"] == "head"))
ok("an explicit status filter still shows retired items", len(f("category=Laptop&location=__head&status=Retired")) == 1)
ok("asset rows carry the holder's location", all("location" in r for r in f("category=Laptop")) and any(r["location"] == "HO" for r in f("category=Laptop")))
ok("assets without a holder have no location", all(r["location"] is None for r in f("category=Laptop&location=__stock")))

# export
s, raw = call("GET", "/api/export/assets?category=Laptop&location=__other", raw=True); ws = openpyxl.load_workbook(io.BytesIO(raw)).active
hdr = [c.value for c in ws[1]]; ok("Excel export has a Location column and honours the location filter", "Location" in hdr and ws.max_row == 4 and {r[hdr.index("Location")].value for r in ws.iter_rows(min_row=2)} <= {"Faisalabad", "faisalabad", "Lahore"})
# undo is untouched: moving a person changes the counts
call("PUT", f"/api/employees/{lhr}", {"name": "G Seven", "location": "Head office", "emp_code": "7", "department_id": dep})
ok("changing a person's location moves their equipment", len([r for r in call("GET", "/api/locations")[1]["rows"] if r["kind"] == "head"]) >= 1 and len(f("category=Laptop&location=__head")) == 5 and len(f("category=Laptop&location=__other")) == 2)
print(f"\n{sum(res)}/{len(res)} checks passed"); sys.exit(0 if all(res) else 1)
