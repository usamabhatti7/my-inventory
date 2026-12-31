<div align="center">

<img src="assets/banner.svg" alt="MyInventory - modern IT asset management for Windows" width="100%">

<p>
  <b>Track laptops, desktops, Macs, keyboards, mice, monitors, phones and more.</b><br>
  Issue, transfer and return equipment, print signed handover forms,<br>
  and keep your Device Issuance Master Sheet always up to date.
</p>

<a href="https://github.com/usamabhatti7/my-inventory/releases/latest/download/MyInventory_Setup.exe">
  <img src="assets/download.svg" alt="Download for Windows" width="380">
</a>

<sub>Windows 10 / 11 · 64-bit · free · works offline · <a href="https://github.com/usamabhatti7/my-inventory/releases">all releases</a></sub>

<br>

[![Latest release](https://img.shields.io/github/v/release/usamabhatti7/my-inventory?style=flat-square&color=4f46e5&label=release)](https://github.com/usamabhatti7/my-inventory/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/usamabhatti7/my-inventory/total?style=flat-square&color=7c3aed)](https://github.com/usamabhatti7/my-inventory/releases)
[![Build](https://img.shields.io/github/actions/workflow/status/usamabhatti7/my-inventory/build.yml?style=flat-square&label=build)](https://github.com/usamabhatti7/my-inventory/actions)
[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)
[![Security](https://img.shields.io/badge/security-audited%20v2.0-16a34a?style=flat-square)](docs/SECURITY_AUDIT_v2.0.md)
![Platform](https://img.shields.io/badge/platform-Windows-0ea5e9?style=flat-square)
![Made with](https://img.shields.io/badge/made%20with-Python%20%2B%20SQLite-06b6d4?style=flat-square)

</div>

<img src="assets/divider.svg" alt="" width="100%" height="4">

<p align="center">
  <img src="docs/tour.gif" alt="MyInventory animated tour: dashboard, issuance sheet, assets, users, search, themes" width="900"><br>
  <sub>A quick tour: dashboard, issuance sheet, assets, users, type-to-search pickers and themes</sub>
</p>

## ✨ Why MyInventory?

Most IT teams track equipment in an Excel sheet that slowly goes stale. MyInventory turns that sheet into a fast desktop app: every device has an owner, a history and a status, and you can answer *"who has this laptop?"* or *"what does Ali hold?"* in seconds — without losing the familiar spreadsheet view.

- **No server, no subscription, no internet.** Everything lives in one local database file on your PC.
- **Starts from your existing sheet.** Import your Excel master sheet and you are running in a minute.
- **Looks and feels modern** — animated dashboard, dark mode, and a colour editor to match your company branding.

## 📸 Screenshots

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/issuance-sheet.png" alt="Issuance sheet"><br><sub><b>Issuance Sheet</b> — your master sheet, grouped by department, sortable on every column</sub></td>
    <td width="50%"><img src="docs/screenshots/assets.png" alt="Assets"><br><sub><b>Assets</b> — filter by category and status, bulk actions, full history per item</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/user-details.png" alt="User details"><br><sub><b>Users</b> — everything a person holds, issue / return / print their handover form</sub></td>
    <td width="50%"><img src="docs/screenshots/searchable-dropdown.png" alt="Searchable dropdown"><br><sub><b>Type-to-search</b> pickers for long lists of users, assets and departments</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/appearance.png" alt="Appearance settings"><br><sub><b>Appearance</b> — 8 presets plus a colour picker for every part of the UI</sub></td>
    <td width="50%"><img src="docs/screenshots/dark-theme.png" alt="Dark theme"><br><sub><b>Dark mode</b> — or let it follow Windows automatically</sub></td>
  </tr>
</table>

<p align="center"><img src="docs/screenshots/users-select.png" alt="Row numbers and bulk selection" width="760"><br><sub><b>Select &amp; act</b> — numbered rows, select all / shift-click ranges, bulk status, move, export and delete</sub></p>

<p align="center"><img src="docs/screenshots/former-users.png" alt="Former users" width="760"><br><sub><b>Former Users</b> — people who left the company get their own page, with equipment still to collect flagged</sub></p>

<sub>Screenshots use generated demo data — no real people or devices.</sub>

## 🚀 Features

| Module | What you can do |
| --- | --- |
| 📊 **Dashboard** | Live totals, assets by category / status / department, and a **Needs attention** list: duplicate MAC addresses, expiring warranties, users who left but still hold equipment. |
| 📋 **Issuance Sheet** | The classic master sheet — one row per device with specs, MAC, peripherals and status. Group by department, search, filter, sort, export to Excel. |
| 💻 **Assets** | Laptops, desktops, Macs, monitors, keyboards, mice, headphones, phones, USB/HDD, printers… Auto asset tags (`LAP-0001`), serial, MAC, specs, purchase date, warranty, ownership (company / personal). |
| 👥 **Users** | Add, edit and delete the people who receive equipment. See what each person holds, issue or return items, **print a signed issuance form**. Duplicates are blocked (Employee ID) or questioned (same name) as you type, and *Find duplicate users* merges the ones already there. Flip on **Group by department** to see everyone under their department, with a head-count on each banner. |
| 🏢 **Departments** | Add, edit and delete departments. Deleting one that still has people asks where to move them. |
| 🔁 **Issue / Transfer / Return** | One click to hand equipment to someone, move it between people, or return it to stock — every step is recorded. |
| ↩️ **Undo / Redo** | Every change to assets, users, departments and categories can be undone and redone — a returned laptop, a deleted user, a bulk transfer, even *Reset all data*. Use the toolbar buttons, the **Undo** button on the confirmation toast, or <kbd>Ctrl</kbd> + <kbd>Z</kbd> / <kbd>Ctrl</kbd> + <kbd>Y</kbd>. The last 50 steps are kept while the app is open. |
| 📍 **Equipment by location** | See how many laptops (or any equipment) are at Head office, at other locations, unassigned or in stock, on the Dashboard; filter the Assets list by location too. |
| 🎒 **Laptop bags** | Laptop Bag is a built-in asset type (tags `BAG-0001`…), imported from a *Laptop Bag* column and shown in the Issuance Sheet and its Excel export. |
| 🕘 **Activity log** | A full audit trail of who got what and when, shown as "4 h ago" or, with one switch, the exact date and time (DD:MM:YYYY, with AM/PM). Undo and redo are logged too, and nothing in the log is ever erased by an undo. |
| 🎨 **Appearance** | Light / dark / follow Windows, 8 colour presets, custom colours for accents, sidebar and surfaces, corner roundness, animations on/off. Saved with your data. |
| ⚙️ **Settings** | Manage equipment categories, import / export Excel, backup & restore the database. |
| 🔎 **Quick search** | Press <kbd>Ctrl</kbd> + <kbd>K</kbd> to jump to any asset, user, department or page. |

## 📥 Install

1. **[Download `MyInventory_Setup.exe`](https://github.com/usamabhatti7/my-inventory/releases/latest/download/MyInventory_Setup.exe)** (or pick a specific version from [Releases](https://github.com/usamabhatti7/my-inventory/releases)).
2. Run it and follow the wizard. Windows asks for administrator permission because MyInventory installs for all users.
3. Launch **MyInventory** from the Start Menu or the desktop shortcut.

MyInventory appears in **Control Panel → Programs and Features** (and **Settings → Apps**), so you can uninstall it like any other program. Installing a newer version upgrades the old one in place and keeps your data.

> **"Windows protected your PC" (SmartScreen)?** The installer is not yet code-signed, so Windows may show this notice for new, unsigned apps. Click **More info → Run anyway**. You can inspect the full source code in this repository and build the installer yourself (see below).

**Requirements:** Windows 10 or 11 (64-bit). MyInventory opens in its own app window using Microsoft Edge (already included with Windows) or Google Chrome, and falls back to your default browser. No internet connection is needed.

## 🧭 Quick start

1. **Import your sheet** — *Settings → Import Excel* (or the button on the empty dashboard). Departments, users, devices and peripherals are created for you.
   Or start fresh: add **Departments**, then **Users**, then **Assets**.
2. **Issue equipment** — open a user → **Issue asset**, or open an asset → **Issue**. Pick from the searchable list.
3. **Keep it current** — return, transfer or retire items as things change; the dashboard flags anything that needs attention.
4. **Make it yours** — open **Appearance** to pick a theme or set your brand colours.

<details>
<summary><b>Excel import format</b></summary>

MyInventory reads each sheet by its **column titles**, so the order of the columns does not matter and title rows above the header are ignored:

- A header row that contains at least **Name** and **Device provided**.
- Optional columns, used when present: **Employee Code** (or Emp ID), **Designation**, **Location**, **Department**, **Model**, **CPU**, **Storage + Memory**, **Display**, **Mouse Keyboard**, **Mousepad**, **Headphones**, **Mobile**, **Laptop Bag**, **USB/HDD**, **Status**, **MAC Address**.
- A serial-number column (*Sr*) is ignored, except that values with three or more digits (such as `3007`) are taken as Employee IDs.
- If a sheet has no Location column and a *Device provided* cell holds a place name (such as `Faisalabad`), it is used as the person's location and the device is taken as the sheet's usual one (for example, Laptop).
- The original layout (header starting with **Department**, department names as banner rows) still works.

Keyboards, mice, mousepads, headphones, phones, laptop bags and USB drives become separate assets owned by the same person. A *Mouse Keyboard* cell may list both devices however you wrote them (`Dell Keyboard / Logitech Mouse`, two lines in one cell, `Keyboard and Mouse`, or just `Dell Keyboard Logitech Mouse`) and each becomes its own asset. If data was imported with an older version, *Settings → Backup & data → Fix combined keyboard + mouse items* repairs it in one click. Duplicate MAC addresses are left blank and reported. Importing adds to existing data, so use it on an empty database.
</details>

<details>
<summary><b>Where is my data stored?</b></summary>

In a single file: `%APPDATA%\MyInventory\myinventory.db` (also holds your theme). Use **Settings → Backup** to download a copy and **Restore** to load one. Uninstalling asks whether to keep or delete this data.
</details>

## 🛠️ Build from source

You only need this if you want to modify the app or build the installer yourself.

**Run directly** (Python 3.9+):

```bash
pip install openpyxl
python main.py
```

**Try it with demo data** (fake people, great for a first look):

```bash
# Windows (cmd)
set MYINVENTORY_DB=demo.db
python tools\seed_demo.py
python main.py
```

**Build the Windows installer** — install [Python](https://www.python.org/downloads/) and [Inno Setup 6](https://jrsoftware.org/isdl.php), then double-click:

```text
build_exe.bat
```

This produces `dist\MyInventory_Setup_vX.Y.exe` (installer) and `dist\MyInventory.exe` (portable).

**Publish a release on GitHub** — push a version tag and the included workflow builds the installer and attaches it to a new Release (this is what powers the download button above):

```bash
git tag -a v2.9 -m "MyInventory v2.9"
git push origin v2.9
```

<details>
<summary><b>Project layout</b></summary>

```text
main.py          launcher: starts the local server and opens the app window
server.py        SQLite database, JSON API, Excel import/export, backup
web/             the user interface (index.html, app.css, app.js — no frameworks)
assets/          logo (svg / png / ico)
tools/           demo data generator, security check, and tests for undo/redo, keyboard/mouse import, update checks, duplicate users, Excel layouts and locations
docs/            screenshots and the v2.0 security audit report
installer.iss    Inno Setup script (Control Panel entry, Start Menu, shortcuts)
build_exe.bat    one-click build for Windows
.github/         release workflow (pinned actions, SHA-256 checksums)
LICENSE          MIT license
SECURITY.md      security policy and vulnerability reporting
THIRD_PARTY_NOTICES.md   licenses of bundled components
```
</details>

**Built with** Python (standard library + openpyxl and defusedxml), SQLite, and plain HTML / CSS / JavaScript. Packaged with PyInstaller and Inno Setup.

## 🔒 Security

MyInventory v2.0 went through a full security audit covering the local server, the web interface, the installer and the release pipeline. The app listens on `127.0.0.1` only, authenticates the browser window with a one-time launch code and an `HttpOnly` session cookie, serves a strict Content-Security-Policy, and writes Excel exports formula-safe. Every release publishes a `SHA256SUMS.txt` so a downloaded installer can be verified.

The findings, fixes and remaining risks are listed in the [v2.0 audit report](docs/SECURITY_AUDIT_v2.0.md), and vulnerabilities can be reported as described in [SECURITY.md](SECURITY.md).

## 📝 Changelog

See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

## 📄 License

MyInventory is released under the [MIT License](LICENSE) — free to use, copy, modify and distribute, including commercially, with the copyright notice kept. Copyright © 2026 Usama Bhatti (UB Labs).

The Windows installer bundles open-source components that keep their own licenses; they are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## 👤 Author

**Created by [Usama Bhatti](https://github.com/usamabhatti7)** · by **UB Labs**

If MyInventory is useful to you, a ⭐ on the repo is much appreciated.
