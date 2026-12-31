"""Tests for the Excel importer (v2.8): header-driven columns, mixed 'Sr' columns, places under 'Device provided', Laptop Bag.
Run:  python tools/test_import_layouts.py   (needs openpyxl)"""
import io, os, sys, tempfile
os.environ["MYINVENTORY_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import openpyxl, server
res = []
def ok(n, c): print(("PASS " if c else "FAIL ") + n); res.append(bool(c))
def book(*sheets):
    wb = openpyxl.Workbook(); wb.remove(wb.active)
    for title, rows in sheets:
        ws = wb.create_sheet(title)
        for r in rows: ws.append(r)
    b = io.BytesIO(); wb.save(b); return b.getvalue()
def fresh():
    p = os.path.join(tempfile.mkdtemp(), "t.db"); server.DB_PATH = p; server.init_db(); return server.conn()
def held(c, name): return [(x["cat"], x["model"]) for x in server.rows(c, "SELECT k.name cat,a.model FROM assets a JOIN categories k ON k.id=a.category_id JOIN employees e ON e.id=a.employee_id WHERE e.name=? ORDER BY a.id", (name,))]

H_A = ["Employee Code", "Name", "Designation", "Location", "Device provided", "Department", "Model", "CPU", "Storage + Memory", "Display", "Mouse Keyboard", "Mousepad", "Headphones", "Laptop Bag", "USB/HDD", "Status"]
H_B = ["Sr", "Name", "Designation", "Device provided", "Department", "Model", "CPU", "Storage + Memory", "Display", "Mouse Keyboard", "Mousepad", "Headphones", "Laptop Bag", "USB/HDD", "Status"]
bookA = ("Sales A", [H_A, ["17", "Mr. Ismail ", "KAM", "", "Laptop", "Sales A Range", "HP Elitebook", "i5", "8 GB RAM", "15'6\"", "No", "No", "No", "Yes", "No", "Active"],
                     ["2187", "Faheem Akram", "ZSM", "Gujranwala", "Laptop", "Sales A Range", "Lenovo T440P", "", "", "", "", "", "", "", "", ""]])
bookB = ("Sales B ", [H_B, ["1", "Abdul Raheem", "ASM", "Laptop", "Sales B Range ", "HP Elitebook", "i5", "8 GB", "15'6\"", "No", "No", "No", "Yes", "No", "Active"],
                      ["3007", "Muhammad Hashim", "ZSM", "Faisalabad", "Sales B Range", "HP Laptop", "", "", "15'6\"", "No", "No", "No", "Yes", "No", "Active"],
                      ["3000", "Mujahid Iqbal", "NSM", "Head Office", "Sales B Range", "", "", "", "", "No", "No", "No", "Yes", "No", "Active"]])
c = fresh(); st = server.import_xlsx(c, book(bookA, bookB)); c.commit()
ok("sheets whose header starts with 'Employee Code' / 'Sr' are read", st["users"] == 5 and set(st["sheets"]) == {"Sales A", "Sales B"})
e = server.one(c, "SELECT e.*, d.name dept FROM employees e LEFT JOIN departments d ON d.id=e.department_id WHERE e.name='Mr. Ismail'")
ok("name, ID, designation and department come from the right columns", e["emp_code"] == "17" and e["designation"] == "KAM" and e["dept"] == "Sales A Range")
ok("department is trimmed ('Sales B Range ' = 'Sales B Range')", [r["name"] for r in server.rows(c, "SELECT name FROM departments ORDER BY name")] == ["Sales A Range", "Sales B Range"])
ok("small 'Sr' numbers are serials, not Employee IDs", server.one(c, "SELECT emp_code FROM employees WHERE name='Abdul Raheem'")["emp_code"] == "")
ok("3+ digit 'Sr' values are Employee IDs", server.one(c, "SELECT emp_code FROM employees WHERE name='Muhammad Hashim'")["emp_code"] == "3007")
ok("Location column is used when the sheet has one", server.one(c, "SELECT location FROM employees WHERE name='Faheem Akram'")["location"] == "Gujranwala")
ok("a place under 'Device provided' becomes the location", server.one(c, "SELECT location FROM employees WHERE name='Muhammad Hashim'")["location"] == "Faisalabad" and st["inferred"] == 2)
ok("...and the device is the sheet's usual one (Laptop), not a 'Faisalabad' category", held(c, "Muhammad Hashim")[0] == ("Laptop", "HP Laptop") and not server.rows(c, "SELECT 1 FROM categories WHERE name IN ('Faisalabad','Head Office')"))
ok("a row with no model still gets its laptop", ("Laptop", "") in held(c, "Mujahid Iqbal"))
ok("Laptop Bag 'Yes' creates a Laptop Bag asset with a BAG tag", [x for x in held(c, "Mr. Ismail") if x[0] == "Laptop Bag"] and server.one(c, "SELECT a.tag FROM assets a JOIN categories k ON k.id=a.category_id WHERE k.name='Laptop Bag' LIMIT 1")["tag"] == "BAG-0001")
ok("'No' or blank creates nothing", not [x for x in held(c, "Faheem Akram") if x[0] == "Laptop Bag"])
ok("display 15'6\" is read as 15.6\"", server.one(c, "SELECT display FROM assets a JOIN employees e ON e.id=a.employee_id WHERE e.name='Mr. Ismail' AND a.display<>''")["display"] == '15.6"')
ok("Laptop Bag category exists with the bag icon", server.one(c, "SELECT icon FROM categories WHERE name='Laptop Bag'")["icon"] == "bag")

# same person on two rows
c = fresh(); st = server.import_xlsx(c, book(("S", [H_B, ["6", "Umar Farooq", "ASM", "Laptop", "Sales B", "HP", "", "", "", "", "", "", "Yes", "", "Active"], ["3018", "Umar Farooq", "ASM", "LHR", "Sales B", "", "", "", "", "", "", "", "Yes", "", "Active"]]))); c.commit()
ok("same name + same designation on two rows = one person (ID and place filled in), counted as merged", st["users"] == 1 and st["merged"] == 1 and server.one(c, "SELECT emp_code,location FROM employees")["emp_code"] == "3018")
c = fresh(); st = server.import_xlsx(c, book(("S", [H_B, ["3008", "Zohaib Hassan", "ZSM", "Laptop", "Sales B", "", "", "", "", "", "", "", "", "", ""], ["7222", "Zohaib Hassan", "ZSM", "Laptop", "Sales C", "", "", "", "", "", "", "", "", "", ""]]))); c.commit()
ok("same name with two different IDs = two people", st["users"] == 2)
c = fresh(); st = server.import_xlsx(c, book(("S", [H_B, ["", "Ali Abbas", "Sr. ASM", "Laptop", "A", "", "", "", "", "", "", "", "", "", ""], ["", "Ali Abbas", "Manager", "Laptop", "C", "", "", "", "", "", "", "", "", "", ""]]))); c.commit()
ok("same name but a different designation = two people", st["users"] == 2)

# original layout still works
legacy = ("Head Office Devices", [["Department", "Name", "Designation", "Device Provided", "MAC Address", "Model", "CPU", "Storage + Memory", "Display", "Mouse Keyboard", "Mousepad", "Headphones", "Mobile", "USB/HDD", "Status"], ["Supply Chain"],
          ["5159", "Muhammad Gulfam", "AM Procurement", "Desktop", "98:90:96:cc:dc:8e", "OptiPlex 9020", "i5", "8 GB", "22\" Dell", "Dell Keyboard Logitech Mouse", "Yes", "No", "No", "", "Active"], ["Total 1"]])
c = fresh(); st = server.import_xlsx(c, book(legacy)); c.commit()
ok("original (banner + Department-first) layout still imports", st["users"] == 1 and server.one(c, "SELECT d.name n, e.location l FROM employees e JOIN departments d ON d.id=e.department_id")["n"] == "Supply Chain")
ok("...with its location from the sheet title and peripherals split", server.one(c, "SELECT location l FROM employees")["l"] == "Head Office" and [x[0] for x in held(c, "Muhammad Gulfam")] == ["Desktop", "Keyboard", "Mouse", "Mousepad"])
ok("the original layout is not given a Laptop Bag", not [x for x in held(c, "Muhammad Gulfam") if x[0] == "Laptop Bag"])

# headers in any order, extra title rows, odd labels
odd = ("Report", [["Device inventory 2026"], [], ["Status", "Laptop Bag", "Device Provided", "Emp. ID", "Employee Name", "Dept", "Mouse / Keyboard"], ["Active", "yes", "Laptop", "812", "Sara Khan", "HR", "Dell Keyboard / HP Mouse"]])
c = fresh(); st = server.import_xlsx(c, book(odd)); c.commit()
ok("title rows above the header, columns in any order, alternative labels", st["users"] == 1 and server.one(c, "SELECT emp_code, department_id FROM employees")["emp_code"] == "812" and sorted(x[0] for x in held(c, "Sara Khan")) == ["Keyboard", "Laptop", "Laptop Bag", "Mouse"])

# failure is explained, not silent
try: server.import_xlsx(fresh(), book(("Notes", [["hello", "world"], ["a", "b"]]))); ok("a file with no usable header is refused", False)
except server.ApiError as e: ok("a file with no usable header is refused with an explanation naming the sheet", e.code == 400 and e.extra.get("sheets") == ["Notes"] and "Name" in str(e))
c = fresh(); st = server.import_xlsx(c, book(("Notes", [["x"]]), bookA)); ok("a stray sheet is skipped and reported, the rest still import", st["users"] == 2 and st["skipped_sheets"] == ["Notes"])

# re-import never duplicates people
c = fresh(); server.import_xlsx(c, book(bookA, bookB)); st = server.import_xlsx(c, book(bookA, bookB)); c.commit()
ok("importing the same file again does not clone the users", st["users"] == 0 and st["existing"] == 5 and c.execute("SELECT COUNT(*) FROM employees").fetchone()[0] == 5)

# Laptop Bag in the issuance sheet and its export
c = fresh(); server.import_xlsx(c, book(bookA, bookB)); c.commit()
iss = {r["name"]: r for r in server.issuance(c, {})}
ok("Issuance Sheet has a Laptop Bag column (Yes / No)", iss["Mr. Ismail"]["laptop_bag"] == "Yes" and iss["Faheem Akram"]["laptop_bag"] == "No")
wb = openpyxl.load_workbook(io.BytesIO(server.export_xlsx(c, "issuance", {}))); ok("Excel export of the Issuance Sheet includes 'Laptop Bag'", "Laptop Bag" in [x.value for x in wb.active[1]])
# existing databases get the category once
p = os.path.join(tempfile.mkdtemp(), "old.db"); server.DB_PATH = p; cc = server.conn(); cc.executescript(server.SCHEMA); cc.executemany("INSERT INTO categories(name,prefix,icon) VALUES (?,?,?)", [x for x in server.DEFAULT_CATS if x[0] != "Laptop Bag"]); cc.commit(); cc.close()
server.init_db(); cc = server.conn(); ok("an existing database gets the Laptop Bag category added", cc.execute("SELECT COUNT(*) FROM categories WHERE name='Laptop Bag'").fetchone()[0] == 1)
cc.execute("DELETE FROM categories WHERE name='Laptop Bag'"); cc.commit(); cc.close(); server.init_db(); cc = server.conn(); ok("...only once (a deleted category is not resurrected)", cc.execute("SELECT COUNT(*) FROM categories WHERE name='Laptop Bag'").fetchone()[0] == 0)
print(f"\n{sum(res)}/{len(res)} checks passed"); sys.exit(0 if all(res) else 1)
