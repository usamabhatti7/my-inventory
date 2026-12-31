"""MyInventory backend: SQLite + JSON API (stdlib only, plus openpyxl for Excel)."""
import unicodedata, urllib.parse, hmac, io, json, os, re, secrets, webbrowser, shutil, sqlite3, sys, tempfile, threading, time, datetime, traceback, zipfile
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

APP_NAME = "MyInventory"
VERSION = "2.9"
GITHUB_URL = "https://github.com/usamabhatti7"
MAX_JSON = 2 * 1024 * 1024          # largest accepted JSON request body
MAX_UPLOAD = 64 * 1024 * 1024       # largest accepted Excel import / backup restore
MAX_XLSX_ROWS = 100_000
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
       "font-src 'self' data:; connect-src 'self' https://api.github.com; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")

def resource(*p):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *p)

def data_dir():
    if getattr(sys, "frozen", False):
        d = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "MyInventory")
    else:
        d = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(d, exist_ok=True); return d

DB_PATH = os.environ.get("MYINVENTORY_DB") or os.path.join(data_dir(), "myinventory.db")   # env override is for demos/tests

DEFAULT_CATS = [("Desktop", "DSK", "monitor"), ("Laptop", "LAP", "laptop"), ("Mac", "MAC", "apple"),
                ("Monitor", "MON", "monitor"), ("Keyboard", "KBD", "keyboard"), ("Mouse", "MOU", "mouse"),
                ("Mousepad", "PAD", "square"), ("Headphones", "HPH", "headphones"), ("Mobile", "MOB", "phone"),
                ("USB/HDD", "STR", "drive"), ("Laptop Bag", "BAG", "bag"), ("Printer", "PRN", "printer"), ("Other", "OTH", "box")]
COMPUTING = ("Desktop", "Laptop", "Mac")
STATUSES = ["Assigned", "In Stock", "Repair", "Inactive", "Retired", "Lost"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS departments(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, head TEXT DEFAULT '', notes TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, prefix TEXT NOT NULL, icon TEXT DEFAULT 'box');
CREATE TABLE IF NOT EXISTS employees(id INTEGER PRIMARY KEY, emp_code TEXT DEFAULT '', name TEXT NOT NULL, designation TEXT DEFAULT '',
  department_id INTEGER REFERENCES departments(id), location TEXT DEFAULT '', email TEXT DEFAULT '', phone TEXT DEFAULT '',
  status TEXT DEFAULT 'Active', created TEXT);
CREATE TABLE IF NOT EXISTS assets(id INTEGER PRIMARY KEY, tag TEXT UNIQUE, category_id INTEGER REFERENCES categories(id),
  model TEXT DEFAULT '', serial TEXT DEFAULT '', mac TEXT DEFAULT '', cpu TEXT DEFAULT '', ram_storage TEXT DEFAULT '', display TEXT DEFAULT '',
  purchase_date TEXT DEFAULT '', warranty_until TEXT DEFAULT '', status TEXT DEFAULT 'In Stock', ownership TEXT DEFAULT 'Company',
  notes TEXT DEFAULT '', employee_id INTEGER REFERENCES employees(id), assigned_date TEXT DEFAULT '', created TEXT);
CREATE TABLE IF NOT EXISTS log(id INTEGER PRIMARY KEY, ts TEXT, action TEXT, detail TEXT, asset_id INTEGER, employee_id INTEGER);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE INDEX IF NOT EXISTS ix_assets_emp ON assets(employee_id);
CREATE INDEX IF NOT EXISTS ix_log_asset ON log(asset_id);
"""

def now(): return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
def today(): return datetime.date.today().isoformat()
def clean(v): return re.sub(r"\s+", " ", str(v if v is not None else "").replace("\t", " ")).strip()

class ApiError(Exception):
    def __init__(self, msg, code=400, extra=None): super().__init__(msg); self.code = code; self.extra = extra or {}

def log_error():
    """Keep tracebacks on disk (never sent to the browser)."""
    try:
        p = os.path.join(data_dir(), "error.log")
        if os.path.exists(p) and os.path.getsize(p) > 200_000: os.replace(p, p + ".1")
        with open(p, "a", encoding="utf-8") as f: f.write(f"[{now()}]\n{traceback.format_exc()}\n")
    except Exception: pass

def snapshot(suffix):
    """Consistent copy of the live database next to it (used before destructive actions)."""
    dst_path = DB_PATH + suffix
    src = conn(); dst = sqlite3.connect(dst_path)
    try: src.backup(dst)
    finally: dst.close(); src.close()

def conn():
    c = sqlite3.connect(DB_PATH, timeout=15); c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON"); c.execute("PRAGMA trusted_schema=OFF"); return c

def init_db():
    c = conn(); c.executescript(SCHEMA)
    if not c.execute("SELECT 1 FROM categories").fetchone():
        c.executemany("INSERT INTO categories(name,prefix,icon) VALUES (?,?,?)", DEFAULT_CATS)
    if not c.execute("SELECT 1 FROM settings WHERE key='seeded_laptop_bag'").fetchone():          # v2.8: add the Laptop Bag category to existing databases once
        c.execute("INSERT OR IGNORE INTO categories(name,prefix,icon) VALUES ('Laptop Bag','BAG','bag')"); c.execute("INSERT INTO settings(key,value) VALUES ('seeded_laptop_bag','1')")
    c.commit(); c.close()

def rows(c, sql, a=()): return [dict(r) for r in c.execute(sql, a)]
def one(c, sql, a=()):
    r = c.execute(sql, a).fetchone(); return dict(r) if r else None
def log(c, action, detail, asset_id=None, employee_id=None):
    c.execute("INSERT INTO log(ts,action,detail,asset_id,employee_id) VALUES (?,?,?,?,?)", (now(), action, detail, asset_id, employee_id))

ASSET_SQL = """SELECT a.id,a.tag,a.category_id,c.name AS category,c.icon AS icon,a.model,a.serial,a.mac,a.cpu,a.ram_storage,a.display,
 a.purchase_date,a.warranty_until,a.status,a.ownership,a.notes,a.employee_id,e.name AS employee_name,e.emp_code,e.location AS location,d.name AS department,a.assigned_date
 FROM assets a JOIN categories c ON c.id=a.category_id LEFT JOIN employees e ON e.id=a.employee_id LEFT JOIN departments d ON d.id=e.department_id"""
EMP_SQL = """SELECT e.*, d.name AS department,
 (SELECT COUNT(*) FROM assets a WHERE a.employee_id=e.id) AS asset_count
 FROM employees e LEFT JOIN departments d ON d.id=e.department_id"""

def next_tag(c, cat_id):
    pre = c.execute("SELECT prefix FROM categories WHERE id=?", (cat_id,)).fetchone()
    if not pre: raise ApiError("Unknown category")
    pre = pre[0]; mx = 0
    for (t,) in c.execute("SELECT tag FROM assets WHERE tag LIKE ?", (pre + "-%",)):
        m = re.fullmatch(re.escape(pre) + r"-(\d+)", t or "")
        if m: mx = max(mx, int(m.group(1)))
    return f"{pre}-{mx+1:04d}"

# ---------------------------------------------------------------- handlers
# ---------------------------------------------------------------- locations (v2.9)
def loc_key(s): return " ".join((s or "").casefold().split())
def is_head_office(s): return bool(re.fullmatch(r"head\s*office|head\s*quarters?|h\.?\s*o\.?|hq", loc_key(s)))

def _loc_bucket(employee_id, location):
    """('stock'|'none'|'head'|'location', key, shown spelling) for where an asset physically is: with its holder."""
    if employee_id is None: return "stock", "__stock", ""
    raw = " ".join((location or "").split())
    if not raw: return "none", "__none", ""
    return ("head" if is_head_office(raw) else "location"), loc_key(raw), raw

def location_summary(c):
    """Assets per location (the holder's location) and category. Retired and lost items are not counted."""
    from collections import Counter
    data = rows(c, "SELECT k.name cat, a.employee_id, e.location FROM assets a JOIN categories k ON k.id=a.category_id LEFT JOIN employees e ON e.id=a.employee_id WHERE a.status NOT IN ('Retired','Lost')")
    groups = {}
    for r in data:
        kind, key, raw = _loc_bucket(r["employee_id"], r["location"])
        g = groups.setdefault(key, {"key": key, "kind": kind, "spell": Counter(), "total": 0, "counts": {}})
        if raw: g["spell"][raw] += 1
        g["total"] += 1; g["counts"][r["cat"]] = g["counts"].get(r["cat"], 0) + 1
    out = [{"key": g["key"], "kind": g["kind"], "total": g["total"], "counts": g["counts"],
            "name": {"stock": "In stock (not issued)", "none": "No location set"}.get(g["kind"]) or g["spell"].most_common(1)[0][0]} for g in groups.values()]
    out.sort(key=lambda r: ({"head": 0, "location": 1, "none": 2, "stock": 3}[r["kind"]], -r["total"], r["name"].lower()))
    return {"rows": out, "categories": sorted({r["cat"] for r in data}), "total": len(data)}

def list_assets(c, q):
    sql, a = ASSET_SQL + " WHERE 1=1", []
    g = lambda k: (q.get(k) or [""])[0]
    if g("category"): sql += " AND c.name=?"; a.append(g("category"))
    if g("status"): sql += " AND a.status=?"; a.append(g("status"))
    if g("department"): sql += " AND d.name=?"; a.append(g("department"))
    if g("employee_id"): sql += " AND a.employee_id=?"; a.append(g("employee_id"))
    if g("unassigned") == "1": sql += " AND a.employee_id IS NULL"
    for w in g("q").split():
        cols = ["a.tag", "a.model", "a.serial", "a.mac", "a.cpu", "a.notes", "e.name", "c.name", "d.name", "a.ram_storage"]
        sql += " AND (" + " OR ".join(f"{x} LIKE ?" for x in cols) + ")"; a += [f"%{w}%"] * len(cols)
    out = rows(c, sql + " ORDER BY a.tag", a)
    loc = g("location")
    if loc:                                             # where it is = where its holder is; keys: __head, __other, __stock, __none or a location name
        if not g("status"): out = [r for r in out if r["status"] not in ("Retired", "Lost")]       # same basis as the Dashboard's location counts
        def here(r):
            kind, key, _ = _loc_bucket(r["employee_id"], r["location"])
            return {"__head": kind == "head", "__other": kind == "location", "__stock": kind == "stock", "__none": kind == "none"}.get(loc, key == loc_key(loc))
        out = [r for r in out if here(r)]
    return out

def save_asset(c, data, aid=None):
    d = {k: clean(data.get(k)) for k in ("model", "serial", "mac", "cpu", "ram_storage", "display", "purchase_date",
                                         "warranty_until", "status", "ownership", "notes")}
    d["mac"] = d["mac"].lower()
    cat = int(data.get("category_id") or 0)
    if not cat or not c.execute("SELECT 1 FROM categories WHERE id=?", (cat,)).fetchone(): raise ApiError("Choose a category")
    emp = data.get("employee_id") or None
    emp = int(emp) if emp else None
    if emp and not c.execute("SELECT 1 FROM employees WHERE id=?", (emp,)).fetchone(): raise ApiError("User not found")
    if d["status"] not in STATUSES: d["status"] = "Assigned" if emp else "In Stock"
    if emp and d["status"] == "In Stock": d["status"] = "Assigned"
    if not emp and d["status"] == "Assigned": d["status"] = "In Stock"
    if d["mac"]:
        dup = one(c, "SELECT tag FROM assets WHERE lower(mac)=? AND id IS NOT ?", (d["mac"], aid))
        if dup and not data.get("allow_dup_mac"): raise ApiError(f"MAC address already used by {dup['tag']}", 409)
    if aid is None:
        tag = clean(data.get("tag")) or next_tag(c, cat)
        if one(c, "SELECT 1 x FROM assets WHERE tag=?", (tag,)): raise ApiError(f"Asset tag {tag} already exists", 409)
        cur = c.execute("""INSERT INTO assets(tag,category_id,model,serial,mac,cpu,ram_storage,display,purchase_date,warranty_until,status,ownership,notes,employee_id,assigned_date,created)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (tag, cat, d["model"], d["serial"], d["mac"], d["cpu"], d["ram_storage"], d["display"],
            d["purchase_date"], d["warranty_until"], d["status"], d["ownership"] or "Company", d["notes"], emp, today() if emp else "", now()))
        aid = cur.lastrowid
        log(c, "Asset added", f"{tag} {d['model']}".strip(), aid, emp)
        if emp: log(c, "Issued", f"{tag} issued", aid, emp)
    else:
        old = one(c, "SELECT * FROM assets WHERE id=?", (aid,))
        if not old: raise ApiError("Asset not found", 404)
        tag = clean(data.get("tag")) or old["tag"]
        if tag != old["tag"] and one(c, "SELECT 1 x FROM assets WHERE tag=? AND id<>?", (tag, aid)): raise ApiError(f"Asset tag {tag} already exists", 409)
        ad = old["assigned_date"] if emp == old["employee_id"] else (today() if emp else "")
        c.execute("""UPDATE assets SET tag=?,category_id=?,model=?,serial=?,mac=?,cpu=?,ram_storage=?,display=?,purchase_date=?,warranty_until=?,
            status=?,ownership=?,notes=?,employee_id=?,assigned_date=? WHERE id=?""", (tag, cat, d["model"], d["serial"], d["mac"], d["cpu"], d["ram_storage"],
            d["display"], d["purchase_date"], d["warranty_until"], d["status"], d["ownership"] or "Company", d["notes"], emp, ad, aid))
        log(c, "Asset edited", tag, aid, emp)
        if emp != old["employee_id"]: log(c, "Issued" if emp else "Returned", f"{tag} " + ("issued" if emp else "returned"), aid, emp or old["employee_id"])
    return aid

def assign(c, aid, emp_id):
    a = one(c, "SELECT * FROM assets WHERE id=?", (aid,))
    if not a: raise ApiError("Asset not found", 404)
    e = one(c, "SELECT * FROM employees WHERE id=?", (emp_id,))
    if not e: raise ApiError("User not found", 404)
    if a["employee_id"] and a["employee_id"] != emp_id:
        prev = one(c, "SELECT name FROM employees WHERE id=?", (a["employee_id"],))
        log(c, "Transferred", f"{a['tag']} moved from {prev['name']} to {e['name']}", aid, emp_id)
    else:
        log(c, "Issued", f"{a['tag']} issued to {e['name']}", aid, emp_id)
    c.execute("UPDATE assets SET employee_id=?,status='Assigned',assigned_date=? WHERE id=?", (emp_id, today(), aid))

def release(c, aid, status="In Stock"):
    if status not in STATUSES or status == "Assigned": status = "In Stock"
    a = one(c, "SELECT a.*,e.name en FROM assets a LEFT JOIN employees e ON e.id=a.employee_id WHERE a.id=?", (aid,))
    if not a: raise ApiError("Asset not found", 404)
    c.execute("UPDATE assets SET employee_id=NULL,status=?,assigned_date='' WHERE id=?", (status, aid))
    log(c, "Returned", f"{a['tag']} returned" + (f" by {a['en']}" if a["en"] else ""), aid, a["employee_id"])

# ---------------------------------------------------------------- duplicate users (v2.5)
_MUHAMMAD = {"m", "md", "mohd", "mohammad", "mohammed", "muhammad", "muhammed", "mohamad", "mohamed"}

def norm_name(s):
    """'M. Dawood  Anwar' and 'muhammad dawood anwar' are the same name."""
    s = unicodedata.normalize("NFKC", s or "").casefold()
    toks = re.sub(r"[.,'\u2019`_-]+", " ", s).split()
    if len(toks) > 1 and toks[0] in {"mr", "mrs", "ms", "miss", "dr", "engr", "eng", "sir"}: toks = toks[1:]
    return " ".join("muhammad" if t in _MUHAMMAD else t for t in toks)

def norm_code(s):
    """'04294', ' 4294 ' and '4294' are the same Employee ID."""
    s = re.sub(r"\s+", "", s or "").casefold()
    return str(int(s)) if s.isdigit() else s

def _brief(e):
    return {k: e.get(k) for k in ("id", "name", "emp_code", "department", "designation", "location", "status", "asset_count")}

def user_conflicts(c, name, code, exclude=None):
    """Existing users (active or former) that clash with this name / Employee ID.
    same_code: certain duplicate. same_name: possible duplicate (two people who both have, and differ in, an Employee ID are not)."""
    nn, nc = norm_name(name), norm_code(code); same_code, same_name = [], []
    for e in rows(c, EMP_SQL + " ORDER BY e.id"):
        if e["id"] == exclude: continue
        ec = norm_code(e["emp_code"])
        if nc and ec == nc: same_code.append(e)
        elif nn and norm_name(e["name"]) == nn and not (nc and ec and nc != ec): same_name.append(e)
    return same_code, same_name

def find_duplicate_users(c):
    emps = rows(c, EMP_SQL + " ORDER BY e.id")
    for e in emps: e["_nn"], e["_nc"] = norm_name(e["name"]), norm_code(e["emp_code"])
    groups, used, by_code, by_name = [], set(), {}, {}
    for e in emps:
        if e["_nc"]: by_code.setdefault(e["_nc"], []).append(e)
    for mem in by_code.values():
        if len(mem) > 1: groups.append(("code", f"Same Employee ID {mem[0]['emp_code']}", mem)); used |= {m["id"] for m in mem}
    for e in emps:
        if e["id"] not in used and e["_nn"]: by_name.setdefault(e["_nn"], []).append(e)
    for mem in by_name.values():
        if len(mem) > 1 and len({m["_nc"] for m in mem if m["_nc"]}) <= 1: groups.append(("name", f"Same name: {mem[0]['name']}", mem))
    score = lambda e: (100 if e["_nc"] else 0) + (50 if e["status"] == "Active" else 0) + 5 * sum(bool(e[k]) for k in ("designation", "location", "email", "phone", "department_id")) + e["asset_count"]
    out = [{"kind": k, "label": lbl, "keep": max(mem, key=score)["id"], "users": [_brief(m) for m in mem]} for k, lbl, mem in groups]
    out.sort(key=lambda g: (g["kind"] != "code", g["label"].lower()))
    return {"count": len(out), "groups": out}

def merge_users(c, merges):
    """Fold duplicate users into one record: equipment moves to the kept user, blank fields are filled from the duplicates."""
    all_ids = {r["id"] for r in rows(c, "SELECT id FROM employees")}; seen, plan = set(), []
    for m in merges or []:
        keep, rem = int(m["keep"]), [int(x) for x in m.get("remove", [])]
        if not rem or keep in rem: raise ApiError("Invalid merge request")
        for x in [keep] + rem:
            if x not in all_ids or x in seen: raise ApiError("Invalid merge request")
            seen.add(x)
        plan.append((keep, rem))
    if not plan: raise ApiError("Nothing to merge")
    log(c, "Merge", f"Merged {sum(len(r) for _, r in plan)} duplicate user(s) into {len(plan)} record(s)")
    removed = moved = 0
    for keep, rem in plan:
        k = one(c, "SELECT * FROM employees WHERE id=?", (keep,))
        for rid in rem:
            r = one(c, "SELECT * FROM employees WHERE id=?", (rid,))
            for col in ("emp_code", "designation", "location", "email", "phone", "department_id"):
                if not k[col] and r[col]: c.execute(f"UPDATE employees SET {col}=? WHERE id=?", (r[col], keep)); k[col] = r[col]
            n = c.execute("UPDATE assets SET employee_id=? WHERE employee_id=?", (keep, rid)).rowcount
            c.execute("DELETE FROM employees WHERE id=?", (rid,)); removed += 1; moved += n
            log(c, "Users merged", f"{r['name']} merged into {k['name']} ({n} item(s) moved)", None, keep)
    return {"merged": removed, "moved": moved}

def save_employee(c, data, eid=None):
    name = clean(data.get("name"))
    if not name: raise ApiError("Name is required")
    dep = data.get("department_id") or None
    dep = int(dep) if dep else None
    d = {k: clean(data.get(k)) for k in ("emp_code", "designation", "location", "email", "phone")}
    status = data.get("status") if data.get("status") in ("Active", "Inactive") else "Active"
    old = None
    if eid is not None:
        old = one(c, "SELECT name,emp_code FROM employees WHERE id=?", (eid,))
        if not old: raise ApiError("User not found", 404)
    code_changed = old is None or norm_code(old["emp_code"]) != norm_code(d["emp_code"])
    name_changed = old is None or norm_name(old["name"]) != norm_name(name)
    if code_changed or name_changed:                         # editing an unrelated field of an existing look-alike is never blocked
        same_code, same_name = user_conflicts(c, name, d["emp_code"], eid)
        if same_code and code_changed:
            e = same_code[0]
            raise ApiError(f"Employee ID {d['emp_code']} already belongs to {e['name']}" + (f" ({e['department']})" if e["department"] else "") + (", a former user" if e["status"] == "Inactive" else "") + ".",
                           409, {"duplicate": "code", "matches": [_brief(x) for x in same_code]})
        if same_name and not data.get("force"):
            raise ApiError(f"A user named {same_name[0]['name']} already exists.", 409, {"duplicate": "name", "matches": [_brief(x) for x in same_name]})
    if eid is None:
        cur = c.execute("INSERT INTO employees(emp_code,name,designation,department_id,location,email,phone,status,created) VALUES (?,?,?,?,?,?,?,?,?)",
                        (d["emp_code"], name, d["designation"], dep, d["location"], d["email"], d["phone"], status, now()))
        eid = cur.lastrowid; log(c, "User added", name, None, eid)
    else:
        c.execute("UPDATE employees SET emp_code=?,name=?,designation=?,department_id=?,location=?,email=?,phone=?,status=? WHERE id=?",
                  (d["emp_code"], name, d["designation"], dep, d["location"], d["email"], d["phone"], status, eid))
        log(c, "User edited", name, None, eid)
    return eid

def delete_employee(c, eid, q):
    e = one(c, "SELECT * FROM employees WHERE id=?", (eid,))
    if not e: raise ApiError("User not found", 404)
    n = c.execute("SELECT COUNT(*) FROM assets WHERE employee_id=?", (eid,)).fetchone()[0]
    if n and (q.get("return") or [""])[0] != "1":
        raise ApiError(f"{e['name']} still holds {n} asset(s). Return them first or confirm return-and-delete.", 409)
    for (aid,) in c.execute("SELECT id FROM assets WHERE employee_id=?", (eid,)).fetchall(): release(c, aid)
    c.execute("DELETE FROM employees WHERE id=?", (eid,)); log(c, "User deleted", e["name"])

def save_department(c, data, did=None):
    name = clean(data.get("name"))
    if not name: raise ApiError("Department name is required")
    if one(c, "SELECT 1 x FROM departments WHERE lower(name)=lower(?) AND id IS NOT ?", (name, did)): raise ApiError("Department already exists", 409)
    head, notes = clean(data.get("head")), clean(data.get("notes"))
    if did is None:
        did = c.execute("INSERT INTO departments(name,head,notes) VALUES (?,?,?)", (name, head, notes)).lastrowid
        log(c, "Department added", name)
    else:
        c.execute("UPDATE departments SET name=?,head=?,notes=? WHERE id=?", (name, head, notes, did)); log(c, "Department edited", name)
    return did

def delete_department(c, did, q):
    d = one(c, "SELECT * FROM departments WHERE id=?", (did,))
    if not d: raise ApiError("Department not found", 404)
    n = c.execute("SELECT COUNT(*) FROM employees WHERE department_id=?", (did,)).fetchone()[0]
    if n:
        to = (q.get("reassign") or [""])[0]
        if to == "none": c.execute("UPDATE employees SET department_id=NULL WHERE department_id=?", (did,))
        elif to.isdigit() and int(to) != did: c.execute("UPDATE employees SET department_id=? WHERE department_id=?", (int(to), did))
        else: raise ApiError(f"{n} user(s) belong to {d['name']}. Choose where to move them.", 409)
    c.execute("DELETE FROM departments WHERE id=?", (did,)); log(c, "Department deleted", d["name"])

def save_category(c, data, cid=None):
    name, pre = clean(data.get("name")), re.sub(r"[^A-Za-z0-9]", "", clean(data.get("prefix"))).upper()[:4]
    if not name: raise ApiError("Category name is required")
    pre = pre or name[:3].upper(); icon = clean(data.get("icon")) or "box"
    if one(c, "SELECT 1 x FROM categories WHERE lower(name)=lower(?) AND id IS NOT ?", (name, cid)): raise ApiError("Category already exists", 409)
    if cid is None:
        cid = c.execute("INSERT INTO categories(name,prefix,icon) VALUES (?,?,?)", (name, pre, icon)).lastrowid; log(c, "Category added", name)
    else:
        c.execute("UPDATE categories SET name=?,prefix=?,icon=? WHERE id=?", (name, pre, icon, cid)); log(c, "Category edited", name)
    return cid

def delete_category(c, cid):
    cat = one(c, "SELECT * FROM categories WHERE id=?", (cid,))
    if not cat: raise ApiError("Category not found", 404)
    n = c.execute("SELECT COUNT(*) FROM assets WHERE category_id=?", (cid,)).fetchone()[0]
    if n: raise ApiError(f"{n} asset(s) use the category {cat['name']}. Move or delete them first.", 409)
    c.execute("DELETE FROM categories WHERE id=?", (cid,)); log(c, "Category deleted", cat["name"])

def get_settings(c):
    out = {}
    for r in c.execute("SELECT key,value FROM settings"):
        try: out[r[0]] = json.loads(r[1])
        except Exception: pass
    return out

def put_settings(c, body):
    for k in ("appearance",):
        if k in body:
            if not isinstance(body[k], dict): raise ApiError("Invalid settings")
            v = json.dumps(body[k])
            if len(v) > 8000: raise ApiError("Settings too large")
            c.execute("INSERT INTO settings(key,value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, v))

def bootstrap(c):
    return {"version": VERSION, "settings": get_settings(c), "departments": rows(c, "SELECT d.*,(SELECT COUNT(*) FROM employees e WHERE e.department_id=d.id) AS users,"
            "(SELECT COUNT(*) FROM assets a JOIN employees e ON e.id=a.employee_id WHERE e.department_id=d.id) AS assets FROM departments d ORDER BY d.name"),
            "categories": rows(c, "SELECT c.*,(SELECT COUNT(*) FROM assets a WHERE a.category_id=c.id) AS assets FROM categories c ORDER BY c.id"),
            "statuses": STATUSES, "counts": {"assets": c.execute("SELECT COUNT(*) FROM assets").fetchone()[0],
            "users": c.execute("SELECT COUNT(*) FROM employees WHERE status<>'Inactive'").fetchone()[0],
            "former": c.execute("SELECT COUNT(*) FROM employees WHERE status='Inactive'").fetchone()[0]}}

REPO = "usamabhatti7/my-inventory"

def _vtuple(v):
    t = [int(x) for x in re.findall(r"\d+", str(v))[:3]]
    return tuple(t + [0] * (3 - len(t)))

NET_REASONS = {
    "certificate": "A firewall or proxy on this network is inspecting HTTPS traffic, and the app does not trust its certificate.",
    "tls": "The secure connection to GitHub was cut off, most likely by a firewall or proxy.",
    "timeout": "GitHub did not answer in time. The network may be slow, or a proxy may be holding the request.",
    "dns": "This computer could not look up GitHub's address (DNS).",
    "blocked": "The connection to GitHub was refused or reset, most likely by a firewall or proxy.",
    "rate": "GitHub is limiting requests from this network. Try again later.",
    "network": "The app could not connect to GitHub.",
}

def _net_reason(e):
    """Turn a low-level network error into a short, actionable category."""
    import ssl, socket, urllib.error
    r = getattr(e, "reason", e)
    if isinstance(e, urllib.error.HTTPError): return "rate" if e.code in (403, 429) else "network"
    if isinstance(r, ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(r): return "certificate"
    if isinstance(r, (socket.timeout, TimeoutError)) or "timed out" in str(r).lower(): return "timeout"
    if isinstance(r, socket.gaierror): return "dns"
    if isinstance(r, ssl.SSLError): return "tls"
    if isinstance(r, (ConnectionRefusedError, ConnectionResetError, ConnectionAbortedError)): return "blocked"
    return "network"

def check_update():
    """Ask GitHub for the newest release (API first, then the github.com redirect) and compare with this version."""
    import urllib.request, urllib.error
    url = (not getattr(sys, "frozen", False) and os.environ.get("MYINVENTORY_UPDATE_URL")) or f"https://api.github.com/repos/{REPO}/releases/latest"
    out = {"current": VERSION, "page": f"https://github.com/{REPO}/releases/latest",
           "download": f"https://github.com/{REPO}/releases/latest/download/MyInventory_Setup.exe"}
    if not url.startswith("https://"): return {**out, "error": "Update check is disabled for this URL."}
    hdr = {"User-Agent": "MyInventory/" + VERSION, "Accept": "application/vnd.github+json"}
    d, reason = None, None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=8) as r: d = json.loads(r.read(500_000).decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404: return {**out, "latest": VERSION, "up_to_date": True, "note": "No release published yet"}
        reason = _net_reason(e)
    except Exception as e: reason = _net_reason(e)
    if d is None and url.startswith("https://api.github.com/"):          # second route: github.com itself, which proxies often allow when the API host is filtered
        try:
            with urllib.request.urlopen(urllib.request.Request(out["page"], method="HEAD", headers=hdr), timeout=8) as r: final = r.geturl()
            m = re.search(r"/releases/tag/([^/?#]+)", final)
            if m: d = {"tag_name": urllib.parse.unquote(m.group(1))}
        except Exception: pass
    if d is None: return {**out, "error": NET_REASONS.get(reason, NET_REASONS["network"]), "reason": reason or "network"}
    latest = str(d.get("tag_name") or "").lstrip("vV") or VERSION
    return {**out, "latest": latest, "up_to_date": _vtuple(latest) <= _vtuple(VERSION), "name": d.get("name") or "",
            "published": (d.get("published_at") or "")[:10], "notes": (d.get("body") or "")[:600]}

def dashboard(c):
    s = lambda sql: c.execute(sql).fetchone()[0]
    out = {"assets": s("SELECT COUNT(*) FROM assets"), "assigned": s("SELECT COUNT(*) FROM assets WHERE employee_id IS NOT NULL"),
           "in_stock": s("SELECT COUNT(*) FROM assets WHERE status='In Stock'"), "repair": s("SELECT COUNT(*) FROM assets WHERE status='Repair'"),
           "users": s("SELECT COUNT(*) FROM employees"), "departments": s("SELECT COUNT(*) FROM departments")}
    out["by_category"] = rows(c, "SELECT c.name,c.icon,COUNT(a.id) n,SUM(a.employee_id IS NOT NULL) assigned FROM categories c LEFT JOIN assets a ON a.category_id=c.id GROUP BY c.id HAVING n>0 ORDER BY n DESC")
    out["by_status"] = rows(c, "SELECT status name,COUNT(*) n FROM assets GROUP BY status ORDER BY n DESC")
    out["by_department"] = rows(c, "SELECT COALESCE(d.name,'No department') name,COUNT(a.id) n FROM assets a JOIN employees e ON e.id=a.employee_id LEFT JOIN departments d ON d.id=e.department_id GROUP BY d.id ORDER BY n DESC LIMIT 8")
    soon = (datetime.date.today() + datetime.timedelta(days=60)).isoformat()
    out["alerts"] = {
        "duplicate_macs": rows(c, "SELECT lower(mac) mac,GROUP_CONCAT(tag,', ') tags FROM assets WHERE mac<>'' GROUP BY lower(mac) HAVING COUNT(*)>1"),
        "warranty": rows(c, "SELECT id,tag,model,warranty_until FROM assets WHERE warranty_until<>'' AND warranty_until<=? AND status NOT IN ('Retired','Lost') ORDER BY warranty_until LIMIT 20", (soon,)),
        "inactive_holders": rows(c, "SELECT e.id,e.name,COUNT(a.id) n FROM employees e JOIN assets a ON a.employee_id=e.id WHERE e.status='Inactive' GROUP BY e.id"),
        "no_devices": s("SELECT COUNT(*) FROM employees e WHERE e.status='Active' AND NOT EXISTS (SELECT 1 FROM assets a WHERE a.employee_id=e.id)")}
    out["recent"] = rows(c, "SELECT * FROM log ORDER BY id DESC LIMIT 8")
    out["locations"] = location_summary(c)
    return out

def issuance(c, q):
    g = lambda k: (q.get(k) or [""])[0]
    sql, a = EMP_SQL + " WHERE 1=1", []
    if g("department"): sql += " AND d.name=?"; a.append(g("department"))
    emps = rows(c, sql + " ORDER BY d.name, e.name", a)
    by = {}
    for x in rows(c, ASSET_SQL + " WHERE a.employee_id IS NOT NULL ORDER BY a.tag"): by.setdefault(x["employee_id"], []).append(x)
    out = []
    for e in emps:
        items = by.get(e["id"], [])
        mains = [x for x in items if x["category"] in COMPUTING] or [None]
        rest = [x for x in items if x["category"] not in COMPUTING]
        txt = lambda cats: " / ".join(f"{x['model']}" if x["model"] else x["category"] for x in rest if x["category"] in cats)
        yn = lambda cat: "Yes" if any(x["category"] == cat for x in rest) else "No"
        for i, m in enumerate(mains):
            first = i == 0
            out.append({"employee_id": e["id"], "emp_code": e["emp_code"], "name": e["name"], "designation": e["designation"],
                "department": e["department"] or "No department", "location": e["location"], "emp_status": e["status"],
                "asset_id": m["id"] if m else None, "tag": m["tag"] if m else "", "device": m["category"] if m else "",
                "model": m["model"] if m else "", "mac": m["mac"] if m else "", "cpu": m["cpu"] if m else "",
                "ram_storage": m["ram_storage"] if m else "", "display": m["display"] if m else "",
                "kb_mouse": txt(("Keyboard", "Mouse")) if first else "", "mousepad": yn("Mousepad") if first else "",
                "headphones": yn("Headphones") if first else "", "mobile": yn("Mobile") if first else "", "laptop_bag": yn("Laptop Bag") if first else "",
                "usb_hdd": txt(("USB/HDD",)) if first else "", "status": (m["status"] if m else ("No device" if not items else e["status"])),
                "ownership": m["ownership"] if m else ""})
    ql = g("q").lower().split()
    if ql: out = [r for r in out if all(any(w in str(v).lower() for v in r.values()) for w in ql)]
    if g("device"): out = [r for r in out if r["device"] == g("device")]
    if g("status"): out = [r for r in out if r["status"] == g("status")]
    return out

def search(c, text):
    w = f"%{text}%"
    return {"assets": rows(c, ASSET_SQL + " WHERE a.tag LIKE ? OR a.model LIKE ? OR a.serial LIKE ? OR a.mac LIKE ? OR e.name LIKE ? ORDER BY a.tag LIMIT 6", (w,) * 5),
            "users": rows(c, EMP_SQL + " WHERE e.name LIKE ? OR e.emp_code LIKE ? OR e.designation LIKE ? ORDER BY e.name LIMIT 6", (w,) * 3),
            "departments": rows(c, "SELECT * FROM departments WHERE name LIKE ? LIMIT 4", (w,))}

# ---------------------------------------------------------------- keyboard / mouse splitting (v2.2)
_SEP = re.compile(r"\s*(?:/|\+|,|&|;|\||\band\b|[\r\n]+)\s*", re.I)
_KB = re.compile(r"\b(?:keyboards?|key\s*boards?)\b", re.I)
_MS = re.compile(r"\b(?:mouse|mice)\b", re.I)                 # \b keeps "Mousepad" out
_KW = re.compile(r"\b(?:keyboards?|key\s*boards?|mouse|mice)\b", re.I)

def periph_kind(text):
    """'Keyboard', 'Mouse', or None when the text names neither device."""
    return "Keyboard" if _KB.search(text or "") else "Mouse" if _MS.search(text or "") else None

def split_peripherals(text):
    """One cell often lists several devices. 'Dell Keyboard Logitech Mouse' -> ['Dell Keyboard', 'Logitech Mouse'];
    separators (/ + , & ; | and, line breaks) are honoured and devices written with no separator are split at the device words."""
    out = []
    for part in _SEP.split(text or ""):
        part = part.strip()
        if not part: continue
        kws = list(_KW.finditer(part))
        if len(kws) < 2: out.append(part); continue
        if kws[0].start() == 0:                                  # keyword first: "Keyboard Dell Mouse Logitech"
            idx = [m.start() for m in kws] + [len(part)]
            out += [part[idx[i]:idx[i + 1]].strip() for i in range(len(kws))]
        else:                                                    # brand first: "Dell Keyboard Logitech Mouse"
            start = 0
            for m in kws: out.append(part[start:m.end()].strip()); start = m.end()
            if part[start:].strip(): out[-1] += " " + part[start:].strip()
    return out

def _periph_plan(c):
    """Keyboard / Mouse assets whose model text actually holds both a keyboard and a mouse."""
    plan = []
    for a in rows(c, "SELECT a.id,a.tag,a.model,c.name cat,a.employee_id,a.status,a.ownership,a.assigned_date FROM assets a JOIN categories c ON c.id=a.category_id WHERE c.name IN ('Keyboard','Mouse') ORDER BY a.tag"):
        parts = [(periph_kind(p), p) for p in split_peripherals(a["model"])]
        if len(parts) >= 2 and all(k for k, _ in parts) and {k for k, _ in parts} == {"Keyboard", "Mouse"}:
            keep = next(i for i, (k, _) in enumerate(parts) if k == a["cat"])           # the original asset keeps the part that matches its own tag
            plan.append({**a, "keep": keep, "to": [{"category": k, "model": p} for k, p in parts]})
    return plan

def repair_peripherals(c, apply=False):
    plan = _periph_plan(c)
    out = {"count": len(plan), "new_assets": sum(len(p["to"]) - 1 for p in plan),
           "items": [{"tag": p["tag"], "model": p["model"], "to": p["to"]} for p in plan[:100]]}
    if not apply or not plan: return out
    cats = {r["name"]: r["id"] for r in rows(c, "SELECT id,name FROM categories")}
    def cat_id(n):
        if n not in cats: cats[n] = c.execute("INSERT INTO categories(name,prefix,icon) VALUES (?,?,?)", (n, "KBD" if n == "Keyboard" else "MOU", n.lower())).lastrowid
        return cats[n]
    log(c, "Repair", f"Split {len(plan)} combined keyboard + mouse item(s) into {out['new_assets']} new asset(s)")
    for p in plan:
        c.execute("UPDATE assets SET model=? WHERE id=?", (p["to"][p["keep"]]["model"], p["id"]))
        log(c, "Asset edited", f"{p['tag']} now {p['to'][p['keep']]['model']}", p["id"], p["employee_id"])
        for i, t in enumerate(p["to"]):
            if i == p["keep"]: continue
            cid = cat_id(t["category"]); tag = next_tag(c, cid)
            aid = c.execute("""INSERT INTO assets(tag,category_id,model,status,ownership,employee_id,assigned_date,created) VALUES (?,?,?,?,?,?,?,?)""",
                            (tag, cid, t["model"], p["status"], p["ownership"], p["employee_id"], p["assigned_date"], now())).lastrowid
            log(c, "Asset added", f"{tag} {t['model']} (split from {p['tag']})", aid, p["employee_id"])
    return {**out, "split": len(plan), "created": out["new_assets"]}

# ---------------------------------------------------------------- Excel
def _norm_type(t):
    l = t.lower()
    if "mac" in l: return "Mac", "Company"
    if "laptop" in l: return "Laptop", ("Personal" if "personal" in l else "Company")
    if "desktop" in l: return "Desktop", "Company"
    return (t.strip().title() or "Other"), "Company"

def _check_xlsx(raw):
    try: z = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile: raise ApiError("That is not a valid Excel file")
    infos = z.infolist()
    if len(infos) > 2000 or sum(i.file_size for i in infos) > 200_000_000:
        raise ApiError("That Excel file is unusually large and was rejected")

_HDR_ALIASES = {
    "code": {"employee code", "emp code", "emp id", "employee id", "emp no", "employee no", "emp number", "employee number", "staff id", "staff code", "code"},
    "serial": {"sr", "sr no", "s no", "sno", "serial", "serial no", "serial number"},
    "name": {"name", "employee name", "full name", "user", "user name", "employee"},
    "desig": {"designation", "job title", "title", "position"},
    "loc": {"location", "site", "branch", "city"},
    "dept": {"department", "dept", "dept name", "department name"},
    "device": {"device provided", "devices provided", "device", "device type", "type of device", "asset type"},
    "mac": {"mac address", "mac"}, "model": {"model", "device model"}, "cpu": {"cpu", "processor"},
    "ram": {"storage memory", "storage and memory", "memory storage", "ram storage", "storage ram", "ram rom", "rom ram", "ram", "memory"},
    "display": {"display", "screen", "monitor"},
    "kbm": {"mouse keyboard", "keyboard mouse", "mouse and keyboard", "keyboard and mouse", "keyboard", "mouse", "kbm"},
    "pad": {"mousepad", "mouse pad"}, "hp": {"headphones", "headphone", "headset"}, "mob": {"mobile", "mobile phone", "phone"},
    "bag": {"laptop bag", "laptop bags", "bag", "carry bag", "laptop case"},
    "usb": {"usb hdd", "usb", "hdd", "usb drive", "external storage"}, "status": {"status"},
}
_HDR = {a: f for f, al in _HDR_ALIASES.items() for a in al}
_hk = lambda s: re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()
_DEVICE_WORD = re.compile(r"\b(laptops?|notebooks?|desktops?|pcs?|computers?|workstations?|macs?|macbooks?|imacs?|ipads?|tablets?|printers?|servers?|monitors?|aio|all in one|thin clients?)\b", re.I)
_YES = {"yes", "y", "true", "1", "\u2713", "\u2714"}
_NO = {"", "no", "none", "n/a", "na", "nil", "-", "\u2014"}
CAT_PREFIX = {"Laptop Bag": "BAG"}

def _sheet_header(data):
    """The first of the top rows that names a Name column and a Device column. Returns (row index, column map, old-layout flag) or None."""
    for i, row in enumerate(data[:25]):
        cells = [clean(v) for v in row]
        legacy = bool(cells) and _hk(cells[0]) == "department" and any("device" in _hk(x) for x in cells)      # the original layout: first column = Emp ID under department banner rows
        m = {}
        for j, x in enumerate(cells):
            f = _HDR.get(_hk(x))
            if f and f not in m: m[f] = j
        if legacy: m.pop("dept", None); m["code"] = 0; m.setdefault("name", 1); m.setdefault("desig", 2)
        if "device" in m and "name" in m: return i, m, legacy
    return None

def import_xlsx(c, raw):
    import openpyxl
    from collections import Counter
    _check_xlsx(raw)
    wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True)
    cats = {r["name"]: r["id"] for r in rows(c, "SELECT id,name FROM categories")}
    def cat_id(n):
        if n not in cats: cats[n] = c.execute("INSERT INTO categories(name,prefix,icon) VALUES (?,?,?)", (n, CAT_PREFIX.get(n) or re.sub(r"[^A-Z0-9]", "", n.upper())[:3] or "OTH", "bag" if n == "Laptop Bag" else "box")).lastrowid
        return cats[n]
    stats = {"users": 0, "assets": 0, "skipped": 0, "duplicates": 0, "existing": 0, "inferred": 0, "merged": 0, "sheets": [], "skipped_sheets": []}
    depts = {r["name"].lower(): r["id"] for r in rows(c, "SELECT id,name FROM departments")}
    people = rows(c, "SELECT id,emp_code,name,designation FROM employees"); pre_existing = {p["id"] for p in people}; reused = set()
    by_code, by_name, code_of, desig_of = {}, {}, {}, {}
    def register(eid, code, name, desig):
        code_of[eid] = norm_code(code); desig_of[eid] = _hk(desig)
        if code_of[eid]: by_code.setdefault(code_of[eid], eid)
        by_name.setdefault(norm_name(name), []).append(eid)
    for p in people: register(p["id"], p["emp_code"], p["name"], p["designation"])
    macs = {r[0] for r in c.execute("SELECT lower(mac) FROM assets WHERE mac<>''")}
    def add_asset(cat, emp, model="", status="Assigned", own="Company", **kw):
        cid = cat_id(cat)
        c.execute("""INSERT INTO assets(tag,category_id,model,mac,cpu,ram_storage,display,status,ownership,employee_id,assigned_date,created)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", (next_tag(c, cid), cid, model, kw.get("mac", ""), kw.get("cpu", ""), kw.get("ram", ""), kw.get("display", ""),
           status, own, emp, today(), now())); stats["assets"] += 1
    def dept_id(name):
        if not name: return None
        if name.lower() not in depts: depts[name.lower()] = c.execute("INSERT INTO departments(name) VALUES (?)", (name,)).lastrowid
        return depts[name.lower()]
    for ws in wb.worksheets:
        data = list(ws.iter_rows(values_only=True))
        if len(data) > MAX_XLSX_ROWS: raise ApiError("Worksheet has too many rows")
        hdr = _sheet_header(data)
        if not hdr: stats["skipped_sheets"].append(ws.title.strip()); continue
        hi, cmap, legacy = hdr; stats["sheets"].append(ws.title.strip())
        loc_default = re.sub(r"(?i)\s*devices$", "", ws.title).strip() if legacy else ""
        body = data[hi + 1:]
        seen = Counter(clean(r[cmap["device"]]) for r in body if cmap["device"] < len(r) and clean(r[cmap["device"]]))
        kinds = Counter(_norm_type(v)[0] for v, n in seen.items() for _ in range(n) if _DEVICE_WORD.search(v))
        default_dev = kinds.most_common(1)[0][0] if kinds else None            # what this sheet is mostly about (Laptop, Desktop...)
        dept = ""
        for row in body:
            cells = [clean(v) for v in row]
            if not any(cells): continue
            if "dept" not in cmap and cells[0] and not any(cells[1:]):         # department banner row (original layout)
                dept = cells[0]; dept_id(dept); continue
            g = lambda k: (lambda v: "" if v in ("-", "\u2014") else v)(cells[cmap[k]] if k in cmap and cmap[k] < len(cells) else "")
            name, dev = g("name"), g("device")
            if not name or dev.lower().startswith("total") or (legacy and (not dev or dev.lower().startswith("head office"))): stats["skipped"] += 1; continue
            place = ""
            if dev and not legacy and "loc" not in cmap and default_dev and not _DEVICE_WORD.search(dev):
                place, dev = dev, ""; stats["inferred"] += 1                    # a place name typed under "Device provided": it is the location, and the device is the sheet's usual one
            loc, code, desig = g("loc") or place or loc_default, g("code"), g("desig")
            if not code and re.fullmatch(r"\d{3,}", g("serial")): code = g("serial")        # a "Sr" column often mixes serial numbers (1, 2, 3...) with real Employee IDs (3007, 7222...)
            did = dept_id(g("dept") or dept)
            inactive = g("status").lower() == "inactive"
            nc, nd = norm_code(code), _hk(desig); eid = by_code.get(nc) if nc else None          # same Employee ID = same person
            if eid is None:                                                       # else same name, unless the IDs or the designations differ
                eid = next((i for i in by_name.get(norm_name(name), []) if not (nc and code_of[i] and code_of[i] != nc) and not (nd and desig_of[i] and desig_of[i] != nd)), None)
                if eid is not None and nc and not code_of[eid]:
                    c.execute("UPDATE employees SET emp_code=? WHERE id=?", (code, eid)); code_of[eid] = nc; by_code.setdefault(nc, eid)
            if eid is None:
                eid = c.execute("INSERT INTO employees(emp_code,name,designation,department_id,location,status,created) VALUES (?,?,?,?,?,?,?)",
                    (code, name, desig, did, loc, "Inactive" if inactive else "Active", now())).lastrowid
                register(eid, code, name, desig); stats["users"] += 1
            else:
                if eid in pre_existing: reused.add(eid)
                else: stats["merged"] += 1                                  # another row for someone created earlier in this same import
                c.execute("UPDATE employees SET designation=COALESCE(NULLIF(designation,''),?), location=COALESCE(NULLIF(location,''),?), department_id=COALESCE(department_id,?) WHERE id=?", (desig, loc, did, eid))
                if inactive: c.execute("UPDATE employees SET status='Inactive' WHERE id=?", (eid,))
            st = "Inactive" if inactive else "Assigned"
            if dev: cat, own = _norm_type(dev)
            elif (place or any(g(k) for k in ("model", "cpu", "ram", "mac"))) and default_dev: cat, own = default_dev, "Company"
            else: cat = None
            if cat:
                mac = g("mac").lower()
                if mac and mac in macs: stats["duplicates"] += 1; mac = ""
                elif mac: macs.add(mac)
                disp = "" if g("display").lower() == "no" else re.sub(r"""^(\d{1,2})'(\d)"?$""", r'\1.\2"', g("display"))          # 15'6" -> 15.6"
                add_asset(cat, eid, g("model"), st, own, mac=mac, cpu=g("cpu"), ram=g("ram"), display=disp)
            kb = ""
            if "kbm" in cmap and cmap["kbm"] < len(row) and row[cmap["kbm"]] is not None:     # raw cell: clean() would flatten line breaks
                kb = clean(re.sub(r"[\r\n]+", " / ", str(row[cmap["kbm"]])))
                if kb in ("-", "\u2014"): kb = ""
            for part in split_peripherals(kb):
                pl = part.lower()
                if not part or pl in _NO or "personal" in pl: continue
                k = periph_kind(part)
                if k: add_asset(k, eid, part, st)
            for k, key2 in (("Mousepad", "pad"), ("Headphones", "hp"), ("Mobile", "mob"), ("Laptop Bag", "bag")):
                if g(key2).lower() in _YES: add_asset(k, eid, "", st)
            u = g("usb")
            if u.lower() in _YES: add_asset("USB/HDD", eid, "", st)
            elif u.lower() not in _NO: add_asset("USB/HDD", eid, u, st)
    if not stats["sheets"]:
        raise ApiError("Nothing could be imported: no sheet has a header row with a Name column and a Device provided column.", 400, {"sheets": stats["skipped_sheets"]})
    stats["existing"] = len(reused)
    log(c, "Import", f"Excel import: {stats['users']} users, {stats['assets']} assets" + (f"; {stats['existing']} user(s) already existed and were reused" if reused else ""))
    return stats

def export_xlsx(c, kind, q):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    wb = openpyxl.Workbook(); ws = wb.active
    if kind == "assets":
        ws.title = "Assets"; data = list_assets(c, q)
        ids = {int(x) for x in (q.get("ids") or [""])[0].split(",") if x.strip().isdigit()}
        if ids: data = [r for r in data if r["id"] in ids]
        cols = [("tag", "Asset Tag"), ("category", "Category"), ("model", "Model"), ("serial", "Serial"), ("mac", "MAC"), ("cpu", "CPU"),
                ("ram_storage", "Storage + Memory"), ("display", "Display"), ("status", "Status"), ("ownership", "Ownership"), ("employee_name", "Assigned To"),
                ("location", "Location"), ("department", "Department"), ("assigned_date", "Issued On"), ("purchase_date", "Purchased"), ("warranty_until", "Warranty Until"), ("notes", "Notes")]
    elif kind == "users":
        ws.title = "Users"; data = rows(c, EMP_SQL + " ORDER BY d.name,e.name")
        ids = {int(x) for x in (q.get("ids") or [""])[0].split(",") if x.strip().isdigit()}
        if ids: data = [r for r in data if r["id"] in ids]
        cols = [("emp_code", "Emp ID"), ("name", "Name"), ("designation", "Designation"), ("department", "Department"), ("location", "Location"),
                ("email", "Email"), ("phone", "Phone"), ("status", "Status"), ("asset_count", "Assets")]
    else:
        ws.title = "Issuance Master"; data = issuance(c, q)
        cols = [("emp_code", "Emp ID"), ("name", "Name"), ("designation", "Designation"), ("department", "Department"), ("device", "Device provided"),
                ("tag", "Asset Tag"), ("mac", "MAC Address"), ("model", "Model"), ("cpu", "CPU"), ("ram_storage", "Storage + Memory"), ("display", "Display"),
                ("kb_mouse", "Mouse / Keyboard"), ("mousepad", "Mousepad"), ("headphones", "Headphones"), ("mobile", "Mobile"), ("laptop_bag", "Laptop Bag"), ("usb_hdd", "USB/HDD"), ("status", "Status")]
    ws.append([x[1] for x in cols])
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="3B3FD8"); cell.alignment = Alignment(horizontal="center")
    for r in data: ws.append([r.get(k, "") for k, _ in cols])
    for row in ws.iter_rows(min_row=2):          # text that starts with = + - @ must never become a live formula
        for cell in row:
            if isinstance(cell.value, str): cell.data_type = "s"
    for i, (k, _) in enumerate(cols, 1):
        w = max([len(str(r.get(k, ""))) for r in data[:200]] + [len(cols[i-1][1])]); ws.column_dimensions[get_column_letter(i)].width = min(45, w + 3)
    ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions
    b = io.BytesIO(); wb.save(b); return b.getvalue()

def backup_bytes():
    tmp = os.path.join(tempfile.gettempdir(), f"mi_backup_{os.getpid()}.db")
    if os.path.exists(tmp): os.remove(tmp)
    src = conn(); dst = sqlite3.connect(tmp); src.backup(dst); dst.close(); src.close()
    with open(tmp, "rb") as f: data = f.read()
    os.remove(tmp); return data

def restore_bytes(raw):
    bad = ApiError("That is not a valid MyInventory backup file")
    if len(raw) > MAX_UPLOAD or not raw.startswith(b"SQLite format 3\x00"): raise bad
    tmp = DB_PATH + ".restore"
    with open(tmp, "wb") as f: f.write(raw)
    try:
        t = sqlite3.connect(tmp)
        try:
            t.execute("PRAGMA trusted_schema=OFF")
            if t.execute("PRAGMA integrity_check").fetchone()[0] != "ok": raise bad
            objs = t.execute("SELECT type,name FROM sqlite_master").fetchall()
            if any(ty in ("trigger", "view") for ty, _ in objs): raise ApiError("Backup contains unexpected database objects and was rejected")
            if not {r[1] for r in objs if r[0] == "table"} >= {"assets", "employees", "departments", "categories"}: raise bad
        except sqlite3.DatabaseError: raise bad
        finally: t.close()
    except Exception:
        if os.path.exists(tmp): os.remove(tmp)
        raise
    shutil.copyfile(DB_PATH, DB_PATH + ".before_restore"); os.replace(tmp, DB_PATH)
    for ext in ("-wal", "-shm"):
        if os.path.exists(DB_PATH + ext): os.remove(DB_PATH + ext)
    init_db()

def reset_all(c):
    for t in ("log", "assets", "employees", "departments"): c.execute(f"DELETE FROM {t}")
    log(c, "Reset", "All data cleared")

# ---------------------------------------------------------------- undo / redo (v2.1)
UNDO_TABLES = ("departments", "categories", "employees", "assets")      # parents first; the activity log is never rolled back
MAX_UNDO, MAX_UNDO_ROWS = 50, 300_000
UNTRACKED = {"/api/undo", "/api/redo", "/api/restore", "/api/settings", "/api/open-url", "/api/open-github", "/api/check-update"}
FALLBACK_LABEL = {"/api/reset": "Reset all data"}

class History:
    """Snapshot-based undo/redo of inventory data. Lives in memory for the session; the Activity log stays append-only."""
    def __init__(self): self.lock = threading.RLock(); self.undo = []; self.redo = []
    def clear(self):
        with self.lock: self.undo.clear(); self.redo.clear()
    @staticmethod
    def capture(c):
        out = []
        for t in UNDO_TABLES:
            cur = c.execute(f"SELECT * FROM {t} ORDER BY id")
            out.append((t, tuple(d[0] for d in cur.description), tuple(tuple(r) for r in cur.fetchall())))
        return tuple(out)
    @staticmethod
    def apply(c, snap):
        for t in reversed(UNDO_TABLES): c.execute(f"DELETE FROM {t}")                 # children first
        for t, cols, data in snap:
            if data: c.executemany(f"INSERT INTO {t}({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", data)
    @staticmethod
    def describe(c, mark, path):
        new = c.execute("SELECT action,detail,asset_id,employee_id FROM log WHERE id>? ORDER BY id", (mark,)).fetchall()
        if not new: return FALLBACK_LABEL.get(path, "Change"), None
        label = f"{new[0]['action']} \u2014 {new[0]['detail']}" + (f" (+{len(new) - 1} more)" if len(new) > 1 else "")
        ref = next(((r["asset_id"], r["employee_id"]) for r in new if r["asset_id"] or r["employee_id"]), None)
        return label, ref
    def push(self, snap, label, ref):
        with self.lock:
            self.undo.append({"snap": snap, "label": label, "ref": ref}); self.redo.clear()
            while len(self.undo) > MAX_UNDO or (len(self.undo) > 1 and sum(len(r) for e in self.undo for _, _, r in e["snap"]) > MAX_UNDO_ROWS): self.undo.pop(0)
    def step(self, c, which):
        with self.lock:
            src, dst = (self.undo, self.redo) if which == "undo" else (self.redo, self.undo)
            if not src: raise ApiError(f"Nothing to {which}", 409)
            e = src[-1]; current = self.capture(c)
            self.apply(c, e["snap"])
            a, emp = e["ref"] or (None, None)
            log(c, "Undo" if which == "undo" else "Redo", ("Undid: " if which == "undo" else "Redid: ") + e["label"], a, emp)
            src.pop(); dst.append({"snap": current, "label": e["label"], "ref": e["ref"]})
            return {"ok": True, "label": e["label"], **self.status()}
    def status(self):
        with self.lock:
            return {"undo": self.undo[-1]["label"] if self.undo else None, "redo": self.redo[-1]["label"] if self.redo else None,
                    "undo_count": len(self.undo), "redo_count": len(self.redo)}

HISTORY = History()

# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    token = ""; boot_code = None; boot_exp = 0; port = 0
    last_ping = time.time(); pinged = False; bye_at = None
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass

    # -- security helpers: the server only trusts a browser holding the session cookie
    @classmethod
    def cookie_name(cls): return f"mi_{cls.port}"          # per-port so two running copies never clash
    def _host_ok(self):                                     # blocks DNS-rebinding (a hostile site resolving to 127.0.0.1)
        return (self.headers.get("Host") or "").lower() in (f"127.0.0.1:{Handler.port}", f"localhost:{Handler.port}")
    def _origin_ok(self):                                   # blocks cross-site writes
        o = self.headers.get("Origin")
        return not o or o.lower() in (f"http://127.0.0.1:{Handler.port}", f"http://localhost:{Handler.port}")
    def _authed(self):
        try: m = SimpleCookie(self.headers.get("Cookie") or "").get(Handler.cookie_name())
        except Exception: return False
        return bool(m and Handler.token and hmac.compare_digest(m.value, Handler.token))
    def _redeem(self, code):                                # launcher URL carries a one-time code -> HttpOnly session cookie
        ok = bool(Handler.boot_code) and time.time() < Handler.boot_exp and hmac.compare_digest(code, Handler.boot_code)
        if not ok: return self._send(403, "This link has expired. Open MyInventory from its shortcut.", "text/plain; charset=utf-8")
        Handler.boot_code = None
        self._send(302, b"", "text/plain", {"Location": "/", "Set-Cookie": f"{Handler.cookie_name()}={Handler.token}; Path=/; HttpOnly; SameSite=Strict"})

    def _send(self, code, body, ctype="application/json", extra=None):
        if isinstance(body, (dict, list)): body = json.dumps(body).encode()
        elif isinstance(body, str): body = body.encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", CSP); self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY"); self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        if self.close_connection: self.send_header("Connection", "close")
        for k, v in (extra or {}).items(): self.send_header(k, v)
        try: self.end_headers(); self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): pass   # browser navigated away mid-response

    def _body(self, limit):
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = -1
        if n < 0 or n > limit: self.close_connection = True; raise ApiError("Request too large", 413)
        return self.rfile.read(n) if n else b""

    def do_GET(self): self._route("GET")
    def do_POST(self): self._route("POST")
    def do_PUT(self): self._route("PUT")
    def do_DELETE(self): self._route("DELETE")

    def _route(self, method):
        u = urlparse(self.path); path, q = u.path, parse_qs(u.query)
        try:
            if not self._host_ok() or (method != "GET" and not self._origin_ok()): return self._send(403, {"error": "Forbidden"})
            if method == "GET" and path in ("/", "/index.html") and q.get("k"): return self._redeem(q["k"][0])
            if not self._authed():
                return self._send(403, "Open MyInventory from its Start Menu or desktop shortcut.", "text/plain; charset=utf-8")
            if method == "GET" and not path.startswith("/api/"):
                return self._static(path)
            Handler.last_ping = time.time()
            if path == "/api/ping": Handler.pinged = True; Handler.bye_at = None; return self._send(200, {"ok": True})
            if path == "/api/bye": Handler.bye_at = time.time() + 5; return self._send(200, {"ok": True})
            raw = self._body(MAX_UPLOAD if path in ("/api/import", "/api/restore") else MAX_JSON) if method in ("POST", "PUT") else b""
            body = {}
            if raw and raw[:1] in (b"{", b"[") and "json" in (self.headers.get("Content-Type") or ""): body = json.loads(raw)
            c = conn(); track = method != "GET" and path not in UNTRACKED
            try:
                with HISTORY.lock:
                    before = HISTORY.capture(c) if track else None
                    mark = c.execute("SELECT COALESCE(MAX(id),0) FROM log").fetchone()[0] if track else 0
                    res = self._api(c, method, path, q, body, raw)
                    entry = None
                    if track and HISTORY.capture(c) != before: entry = (before,) + HISTORY.describe(c, mark, path)
                    try: c.commit()
                    except sqlite3.ProgrammingError: pass
                    if entry: HISTORY.push(*entry)
            except Exception:
                try: c.rollback()
                except sqlite3.ProgrammingError: pass
                raise
            finally: c.close()
            if isinstance(res, tuple): return self._send(200, res[0], res[1], res[2])
            self._send(200, res if res is not None else {"ok": True})
        except ApiError as e: self._send(e.code, {"error": str(e), **e.extra})
        except sqlite3.IntegrityError: self._send(409, {"error": "That value conflicts with an existing record."})
        except (ValueError, TypeError, KeyError): log_error(); self._send(400, {"error": "Invalid input."})
        except Exception: log_error(); self._send(500, {"error": "Something went wrong. Details were saved to error.log in the MyInventory data folder."})

    def _static(self, path):
        if path in ("/", "/index.html"):
            with open(resource("web", "index.html"), encoding="utf-8") as f: html = f.read()
            return self._send(200, html, "text/html; charset=utf-8")
        safe = os.path.normpath(path.lstrip("/")).replace("\\", "/")
        if safe.startswith(("assets/", "web/")) and ".." not in safe:
            f = os.path.realpath(resource(*safe.split("/")))
            if f.startswith(os.path.realpath(resource("")) + os.sep) and os.path.isfile(f):
                ct = {"svg": "image/svg+xml", "png": "image/png", "ico": "image/x-icon", "js": "text/javascript", "css": "text/css"}.get(f.rsplit(".", 1)[-1], "application/octet-stream")
                with open(f, "rb") as fh: return self._send(200, fh.read(), ct)
        self._send(404, {"error": "Not found"})

    def _api(self, c, m, path, q, body, raw):
        p = path[5:].strip("/").split("/")
        r, i = p[0], (int(p[1]) if len(p) > 1 and p[1].isdigit() else None)
        sub = p[2] if len(p) > 2 else (p[1] if len(p) > 1 and i is None else "")
        if r == "bootstrap": return bootstrap(c)
        if r == "settings":
            if m == "PUT": put_settings(c, body); return {"ok": True}
            return get_settings(c)
        if r == "check-update": return check_update()
        if r == "history" and m == "GET": return HISTORY.status()
        if r == "locations" and m == "GET": return location_summary(c)
        if r == "repair" and sub == "peripherals": return repair_peripherals(c, apply=(m == "POST"))
        if r == "repair" and sub == "duplicate-users": return find_duplicate_users(c) if m == "GET" else merge_users(c, body.get("merges"))
        if r in ("undo", "redo") and m == "POST": return HISTORY.step(c, r)
        if r == "open-url" and m == "POST":
            pu = urlparse(str(body.get("url", "")))
            if not (pu.scheme == "https" and pu.hostname == "github.com" and not pu.username and pu.path.startswith("/usamabhatti7/") and ".." not in pu.path):
                raise ApiError("Link not allowed")
            webbrowser.open(pu.geturl()); return {"ok": True}
        if r == "open-github" and m == "POST":
            webbrowser.open(GITHUB_URL); return {"ok": True}
        if r == "dashboard": return dashboard(c)
        if r == "issuance": return issuance(c, q)
        if r == "search": return search(c, (q.get("q") or [""])[0])
        if r == "log":
            sql, a = "SELECT * FROM log WHERE 1=1", []
            if q.get("asset_id"): sql += " AND asset_id=?"; a.append(q["asset_id"][0])
            if q.get("employee_id"): sql += " AND employee_id=?"; a.append(q["employee_id"][0])
            return rows(c, sql + " ORDER BY id DESC LIMIT ?", a + [max(1, min(int((q.get("limit") or ["200"])[0]), 1000))])
        if r == "assets":
            if m == "GET" and i is None: return list_assets(c, q)
            if m == "GET": return one(c, ASSET_SQL + " WHERE a.id=?", (i,)) or (_ for _ in ()).throw(ApiError("Not found", 404))
            if m == "POST" and i is None: return {"id": save_asset(c, body)}
            if m == "PUT" and sub == "": return {"id": save_asset(c, body, i)}
            if m == "POST" and sub == "assign": assign(c, i, int(body.get("employee_id"))); return {"ok": True}
            if m == "POST" and sub == "return": release(c, i, body.get("status") or "In Stock"); return {"ok": True}
            if m == "POST" and i is None and False: pass
            if m == "DELETE":
                ids = [i] if i else [int(x) for x in (q.get("ids") or [""])[0].split(",") if x]
                for x in ids:
                    a = one(c, "SELECT tag FROM assets WHERE id=?", (x,))
                    if a: c.execute("DELETE FROM assets WHERE id=?", (x,)); log(c, "Asset deleted", a["tag"])
                return {"deleted": len(ids)}
        if r == "bulk" and m == "POST":
            ids = [int(x) for x in body.get("ids", [])]
            for x in ids:
                if body.get("action") == "status":
                    if body.get("status") not in STATUSES: raise ApiError("Unknown status")
                    c.execute("UPDATE assets SET status=? WHERE id=?", (body["status"], x)); log(c, "Status changed", f"→ {body['status']}", x)
                elif body.get("action") == "return": release(c, x)
            return {"ok": True}
        if r == "bulk-users" and m == "POST":
            ids = [int(x) for x in body.get("ids", [])]; act = body.get("action"); n = 0
            if act == "status" and body.get("status") in ("Active", "Inactive"):
                for x in ids:
                    e = one(c, "SELECT name FROM employees WHERE id=?", (x,))
                    if e: c.execute("UPDATE employees SET status=? WHERE id=?", (body["status"], x)); log(c, "User edited", f"{e['name']} → {body['status']}", None, x); n += 1
            elif act == "department":
                did = body.get("department_id"); did = int(did) if str(did or "").isdigit() else None
                if did and not one(c, "SELECT 1 x FROM departments WHERE id=?", (did,)): raise ApiError("Department not found")
                for x in ids:
                    e = one(c, "SELECT name FROM employees WHERE id=?", (x,))
                    if e: c.execute("UPDATE employees SET department_id=? WHERE id=?", (did, x)); log(c, "User edited", f"{e['name']} moved", None, x); n += 1
            elif act == "delete":
                held = [e["name"] for e in rows(c, "SELECT e.name FROM employees e WHERE e.id IN (%s) AND EXISTS (SELECT 1 FROM assets a WHERE a.employee_id=e.id)" % ",".join("?" * len(ids)), ids)] if ids else []
                if held and not body.get("return"): raise ApiError(f"{len(held)} selected user(s) still hold equipment.", 409)
                for x in ids:
                    if one(c, "SELECT 1 x FROM employees WHERE id=?", (x,)): delete_employee(c, x, {"return": ["1"]}); n += 1
            else: raise ApiError("Unknown action")
            return {"ok": True, "n": n}
        if r == "employees":
            if m == "GET" and i is None:
                sql, a = EMP_SQL + " WHERE 1=1", []
                if q.get("department"): sql += " AND d.name=?"; a.append(q["department"][0])
                if q.get("status") and q["status"][0] in ("Active", "Inactive"): sql += " AND e.status=?"; a.append(q["status"][0])
                for w in (q.get("q") or [""])[0].split():
                    sql += " AND (e.name LIKE ? OR e.emp_code LIKE ? OR e.designation LIKE ? OR d.name LIKE ? OR e.location LIKE ?)"; a += [f"%{w}%"] * 5
                return rows(c, sql + " ORDER BY e.name", a)
            if m == "GET": return {**(one(c, EMP_SQL + " WHERE e.id=?", (i,)) or (_ for _ in ()).throw(ApiError("Not found", 404))),
                                   "assets": rows(c, ASSET_SQL + " WHERE a.employee_id=? ORDER BY c.name,a.tag", (i,))}
            if m == "POST" and sub == "transfer":
                to = int(body.get("to") or 0)
                if to == int(i): raise ApiError("Choose a different employee")
                dest = one(c, "SELECT id,name FROM employees WHERE id=?", (to,))
                if not dest: raise ApiError("Employee not found", 404)
                src = one(c, "SELECT name FROM employees WHERE id=?", (i,))
                if not src: raise ApiError("Employee not found", 404)
                ids = [int(x) for x in body.get("asset_ids") or []]
                held = rows(c, "SELECT id FROM assets WHERE employee_id=?", (i,))
                todo = [h["id"] for h in held if not ids or h["id"] in ids]
                for aid in todo: assign(c, aid, to)
                return {"ok": True, "n": len(todo), "to": dest["name"]}
            if m == "POST": return {"id": save_employee(c, body)}
            if m == "PUT": return {"id": save_employee(c, body, i)}
            if m == "DELETE": delete_employee(c, i, q); return {"ok": True}
        if r == "departments":
            if m == "POST": return {"id": save_department(c, body)}
            if m == "PUT": return {"id": save_department(c, body, i)}
            if m == "DELETE": delete_department(c, i, q); return {"ok": True}
        if r == "categories":
            if m == "POST": return {"id": save_category(c, body)}
            if m == "PUT": return {"id": save_category(c, body, i)}
            if m == "DELETE": delete_category(c, i); return {"ok": True}
        if r == "import" and m == "POST": return import_xlsx(c, raw)
        if r == "export": 
            kind = p[1] if len(p) > 1 else "assets"
            return (export_xlsx(c, kind, q), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", {})
        if r == "backup": return (backup_bytes(), "application/octet-stream", {})
        if r == "restore" and m == "POST": c.close(); restore_bytes(raw); HISTORY.clear(); return {"ok": True}
        if r == "reset" and m == "POST":
            if body.get("confirm") != "RESET": raise ApiError("Type RESET to confirm")
            snapshot(".before_reset"); reset_all(c); return {"ok": True}
        raise ApiError("Unknown endpoint", 404)

def make_server(port=0, token=None, boot=None):
    """token = session secret (cookie value); boot = one-time code the launcher puts in the first URL."""
    init_db()
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    Handler.port = srv.server_address[1]; Handler.token = token or secrets.token_urlsafe(32)
    Handler.boot_code = boot; Handler.boot_exp = time.time() + 180
    return srv
