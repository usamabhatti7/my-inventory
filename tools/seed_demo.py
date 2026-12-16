"""Fill a database with FAKE demo data (no real people) - handy for trying the app or taking screenshots.

    Windows:   set MYINVENTORY_DB=demo.db && python tools\\seed_demo.py && python main.py
    Linux/Mac: MYINVENTORY_DB=demo.db python tools/seed_demo.py && MYINVENTORY_DB=demo.db python main.py
"""
import os, random, sys, datetime
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import server as S

random.seed(7)
DEPTS = {"IT & Systems": ["IT Manager", "Systems Administrator", "Network Engineer", "Support Engineer"],
         "Finance": ["Finance Manager", "Accountant", "Accounts Officer", "Auditor"],
         "Human Resources": ["HR Manager", "HR Executive", "Recruiter"],
         "Sales": ["Sales Manager", "Sales Executive", "Account Manager", "Business Developer"],
         "Marketing": ["Marketing Lead", "Content Writer", "Graphic Designer", "SEO Analyst"],
         "Operations": ["Operations Manager", "Logistics Officer", "Coordinator"],
         "Procurement": ["Procurement Manager", "Buyer", "Vendor Coordinator"],
         "Customer Support": ["Support Lead", "Support Agent", "Quality Analyst"],
         "Production": ["Plant Manager", "Production Supervisor", "Data Entry Operator"],
         "Quality Assurance": ["QA Manager", "QA Engineer", "Lab Analyst"]}
FIRST = "Ayesha Bilal Hamza Sara Omar Zainab Hassan Mariam Faisal Noor Imran Hira Daniyal Sana Talha Iqra Usman Laiba Ahsan Rabia Saad Maha Kamran Anum Waleed Fatima Rizwan Zara Adeel Mehwish".split()
LAST = "Khan Ahmed Malik Sheikh Qureshi Raza Siddiqui Butt Chaudhry Mirza Farooq Hussain Anwar Javed Rehman Aslam".split()
LOCS = ["Head Office"] * 6 + ["Lahore Branch", "Karachi Branch"]
DESK = [("Dell OptiPlex 7090", "Intel Core i5-11500 @ 2.7 GHz", "16 GB RAM | 512 GB SSD"), ("HP EliteDesk 800 G6", "Intel Core i7-10700 @ 2.9 GHz", "16 GB RAM | 512 GB SSD"),
        ("Lenovo ThinkCentre M70s", "Intel Core i5-10400 @ 2.9 GHz", "8 GB RAM | 256 GB SSD")]
LAP = [("Lenovo ThinkPad T14 Gen 3", "Intel Core i7-1255U", "16 GB RAM | 512 GB SSD"), ("HP ProBook 450 G9", "Intel Core i5-1235U", "8 GB RAM | 512 GB SSD"),
       ("Dell Latitude 5430", "Intel Core i5-1245U", "16 GB RAM | 256 GB SSD")]
MAC = [("MacBook Air M2", "Apple M2", "16 GB RAM | 512 GB SSD")]
KB = ["Dell KB216 Keyboard", "Logitech K120 Keyboard", "HP 125 Keyboard"]; MOUSE = ["Logitech M90 Mouse", "Dell MS116 Mouse", "A4Tech OP-720 Mouse"]
mac = lambda: ":".join(f"{random.randint(0, 255):02x}" for _ in range(6))
today = datetime.date.today()

def main():
    S.init_db(); c = S.conn()
    if c.execute("SELECT COUNT(*) FROM employees").fetchone()[0]:
        sys.exit("Database already has data - use a fresh MYINVENTORY_DB file for the demo.")
    cat = {r["name"]: r["id"] for r in S.rows(c, "SELECT id,name FROM categories")}
    dep = {d: S.save_department(c, {"name": d, "head": f"{random.choice(FIRST)} {random.choice(LAST)}"}) for d in DEPTS}
    code, users = 1001, []
    names = set()
    while len(users) < 64:
        n = f"{random.choice(FIRST)} {random.choice(LAST)}"
        if n in names: continue
        names.add(n); d = random.choice(list(DEPTS))
        eid = S.save_employee(c, {"name": n, "emp_code": str(code), "designation": random.choice(DEPTS[d]), "department_id": dep[d],
                                  "location": random.choice(LOCS), "email": n.lower().replace(" ", ".") + "@example.com", "status": "Active"})
        users.append(eid); code += 1
    def asset(category, model, emp, status="Assigned", spec=("", ""), years=None, **kw):
        py = today.year - (years if years is not None else random.randint(0, 4)); pd = datetime.date(py, random.randint(1, 12), random.randint(1, 28))
        w = pd.replace(year=pd.year + 3)
        S.save_asset(c, {"category_id": cat[category], "model": model, "cpu": spec[0], "ram_storage": spec[1], "mac": kw.get("mac", ""), "status": status,
                         "employee_id": emp, "purchase_date": pd.isoformat(), "warranty_until": w.isoformat(), "allow_dup_mac": 1})
    for i, eid in enumerate(users):
        r = random.random(); kind = "Desktop" if r < .55 else "Laptop" if r < .93 else "Mac"
        m, cpu, ram = random.choice({"Desktop": DESK, "Laptop": LAP, "Mac": MAC}[kind])
        asset(kind, m, eid, spec=(cpu, ram), mac=mac())
        if kind == "Desktop":
            asset("Monitor", random.choice(["Dell P2422H 24\"", "HP P24h G4 24\"", "Philips 243V7 24\""]), eid)
            asset("Keyboard", random.choice(KB), eid); asset("Mouse", random.choice(MOUSE), eid)
        elif random.random() < .7: asset("Mouse", random.choice(MOUSE), eid)
        if random.random() < .35: asset("Headphones", random.choice(["Jabra Evolve 20", "Logitech H390", "HP H1000"]), eid)
        if random.random() < .15: asset("Mobile", random.choice(["Samsung Galaxy A54", "iPhone 13"]), eid)
        if random.random() < .12: asset("USB/HDD", "WD Elements 1 TB External HDD", eid)
    for _ in range(5): m, cpu, ram = random.choice(LAP); asset("Laptop", m, None, "In Stock", (cpu, ram), 0, mac=mac())
    for _ in range(6): asset("Mouse", random.choice(MOUSE), None, "In Stock", years=0)
    for _ in range(4): asset("Keyboard", random.choice(KB), None, "In Stock", years=0)
    for _ in range(3): m, cpu, ram = random.choice(DESK); asset("Desktop", m, random.choice(users), "Repair", (cpu, ram), 3, mac=mac())
    for _ in range(2): m, cpu, ram = random.choice(DESK); asset("Desktop", m, None, "Retired", (cpu, ram), 5, mac=mac())
    # a couple of "needs attention" examples: expiring warranty, duplicate MAC, user who left but still holds a laptop
    c.execute("UPDATE assets SET warranty_until=? WHERE id IN (SELECT id FROM assets WHERE category_id=? AND employee_id IS NOT NULL LIMIT 3)", ((today + datetime.timedelta(days=24)).isoformat(), cat["Laptop"]))
    dup = mac(); c.execute("UPDATE assets SET mac=? WHERE id IN (SELECT id FROM assets WHERE category_id=? AND mac<>'' LIMIT 2)", (dup, cat["Desktop"]))
    c.execute("UPDATE employees SET status='Inactive' WHERE id=?", (users[5],))
    c.commit(); c.close()
    print("Demo data created:", S.DB_PATH)

if __name__ == "__main__":
    main()
