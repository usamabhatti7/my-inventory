# Changelog

## v2.9 - Equipment by location
- **New Dashboard card, *Equipment by location*:** how many laptops (or any other type, or all equipment) are at **Head office**, at **other locations**, with **no location set**, and **in stock**, as numbers, percentages and a stacked bar, plus a ranked list of each other location. Pick the type with the chips above it (Laptop is selected first). Clicking a tile or a location opens the matching list in Assets.
- **Assets page:** a **Location** filter (Head office, Other locations, each location with its count, No location set, In stock) and a **Location** column. The asset panel shows the location too, and the assets Excel export includes it.
- **How location is decided:** an item is where the person it is issued to works (their *Location* on the Users page). Items not issued to anyone are *In stock*. Retired and lost items are not counted. Spellings are merged ignoring case and spacing (`Head office`, `HEAD  OFFICE`, `HO`, `HQ` and `Head quarters` are all Head office; `Faisalabad` and `faisalabad ` are one place); change a person's location and their equipment moves with them.
- Covered by `tools/test_locations.py` (21 checks).

## v2.8 - Excel import that understands your sheet, and Laptop Bag
- **Fixed: importing the Sales sheets gave "Imported 0 users and 0 assets".** The importer only accepted a header row whose first cell was *Department*, and read the ID, name and designation from fixed positions. It now finds the header row on every sheet by its **column titles** (Employee Code, Name, Designation, Location, Department, Device provided, Model, CPU, Storage + Memory, Display, Mouse Keyboard, Mousepad, Headphones, Laptop Bag, USB/HDD, Status and more) in any order, with title rows above it allowed. The original layout still imports as before.
- **The `Sr` column**: serial numbers (1, 2, 3 ...) are ignored, while values with three or more digits (3007, 7222 ...) are used as Employee IDs, so those people are matched correctly.
- **Place names under "Device provided"** (as on the Sales B sheet): used as the person's location instead of creating a bogus device type such as "Faisalabad", with the device taken as the sheet's usual one (Laptop). The import message says how many rows this applied to.
- **Same person on two rows** (same name and same designation, one row with an ID) becomes one user, and the message tells you how many rows were matched this way. Two people with the same name but different IDs or designations stay separate.
- **Laptop Bag** is now a built-in asset type with its own tags (`BAG-0001` ...) and icon. A *Laptop Bag = Yes* cell creates the asset for that person; existing databases get the category added once on update. The **Issuance Sheet** has a *Laptop bag* column and the Excel export includes it.
- Display values typed as `15'6"` are stored as `15.6"`; department names are trimmed; a leading *Mr / Dr / Engr* is ignored when comparing names.
- **If nothing can be imported you now get an explanation** (which sheets were checked and which columns are needed) instead of a success message with zero users. Sheets with no header are skipped and reported while the others still import.
- Covered by `tools/test_import_layouts.py` (27 checks).

## v2.7 - Date and time format
- **Exact activity times now read `DD:MM:YYYY` with a 12-hour clock and AM/PM**, for example `22:12:2026` above `2:35:08 PM`, instead of `2026-12-22` and `14:35:08`.
- The same format is used in the *History* and *Recent activity* timelines of the user and asset panels and in the hover tooltips, so every timestamp in the app looks the same.

## v2.6 - Exact date and time in activity
- **New switch: *Exact date & time*** on the Dashboard's *Recent activity* and on the Activity page. Off shows the friendly "4 h ago"; on shows the date and the time each action happened (for example `2026-12-22` and `14:35:08` stacked in the right-hand column). Hovering a time always shows the other form.
- The switch is shared by both places and remembered the next time you open the app.

## v2.5 - No duplicate users
- **Employee ID is now unique.** Adding or editing a user with an ID that already belongs to someone (active or former, ignoring spaces and leading zeros, so `4294`, ` 4294 ` and `04294` match) is refused and tells you who has it.
- **Same name asks first.** Creating or renaming a user to a name that already exists (`umair  shoaib` = `Umair Shoaib`, and `M. Dawood Anwar` = `Muhammad Dawood Anwar`) shows a *Possible duplicate user* box with the existing person's details; you can cancel, or continue if they really are different people. Two people with the same name who each have a different Employee ID are never flagged. Editing other details of someone who already looks like a duplicate is not blocked.
- **Excel import no longer clones people.** A row is matched to an existing user by Employee ID, or by name when either side has no ID, and a blank-ID row followed by the same person with an ID becomes one user with the ID filled in. The import message tells you how many existing users were reused. (Importing still adds the sheet's equipment, so use it on new people or an empty database.)
- **Find and merge the duplicates you already have:** a banner on the Users page and *Settings → Backup & data → Find duplicate users*. Groups with the same Employee ID are ticked as *Certain*; same-name groups are *Possible* and unticked. Pick the record to keep (the most complete one is pre-selected); its equipment stays, the other records' equipment moves to it, blank details are filled in, and the whole merge is one **Undo** step.
- Covered by `tools/test_duplicates.py` (34 checks).

## v2.4 - Group users by department
- **Group by department on Users and Former Users**, the same switch the Issuance Sheet has. Each department gets a banner with its name and head-count (e.g. *Accounts & Finance · 12 users*). Departments run A to Z with people who have none at the end, and clicking a column header sorts the people inside each department. It is on by default; switch it off for the flat list.
- Search, the department filter, *No equipment*, select-all, shift-click range selection and bulk actions all work with the grouped view.

## v2.3 - Update check that works behind firewalls
- **Fixed: "Could not reach GitHub. Check your internet connection." on office networks.** That one message hid the real cause. The app's own connection (unlike a browser) does not use a proxy auto-config script, sign-in or every certificate your network pushes to browsers, so a firewall or proxy that inspects HTTPS, filters `api.github.com`, or holds the request makes the check fail even though GitHub opens fine in a browser.
- **Second route.** If the GitHub API is blocked, the app asks `github.com` itself for the latest release tag, which web filters usually allow.
- **Browser route.** If the app's connection still cannot get through, the check is repeated from the app window, which uses the same network path as your browser.
- **Honest errors.** When nothing works you now see why: untrusted certificate (a firewall inspecting HTTPS), connection cut off, DNS failure, timeout or rate limit, with an **Open releases page** button so you can still download the update.
- Security: the page's Content-Security-Policy now also allows connections to `https://api.github.com`, and nothing else beyond the app itself. The request carries no cookies and no referrer.
- Covered by `tools/test_update_check.py` (12 checks).

## v2.2 - Keyboard and mouse import fix
- **Fixed: a keyboard and mouse typed in one Excel cell were imported as a single asset.** The importer only recognised a `/`, `+`, `,` or `&` between the two. A line break inside the cell, a plain space (`Dell Keyboard Logitech Mouse`), `and`, `|`, `;`, or writing the device word first (`Keyboard Dell Mouse Logitech`) all produced one *Keyboard* asset with the whole text as its model. Every one of these now creates a separate Keyboard and Mouse asset for the same user.
- **Fixed: "Mousepad" is no longer mistaken for a mouse** when the importer reads the Mouse Keyboard column.
- **New repair tool for data already imported:** *Settings → Backup & data → Fix combined keyboard + mouse items*. It shows exactly what will change, then splits each combined entry: the original asset keeps its tag, user, status and issue date and becomes the keyboard (or mouse, for a MOU tag), and a new asset with its own tag is created for the other device. Items that are already correct are never touched, and the whole repair is one **Undo** step.
- Covered by `tools/test_peripherals.py` (21 checks).

## v2.1 - Undo / Redo
- **Undo and Redo for every data change.** Returned a laptop by mistake? Press **Undo**. Works for issue, return, transfer, edit, delete, bulk actions, Excel import and even *Reset all data*, and each action is one step (a transfer of 12 items undoes in one go).
- **Three ways to use it**: the new ↶ ↷ buttons in the top bar (the tooltip names the exact action, e.g. *Undo: Returned — LAP-0020 returned by Muhammad Ahmad*), an **Undo** button on the confirmation toast, and the shortcuts <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd> (also <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd>). Shortcuts are ignored while you type in a text box, so normal text undo still works.
- **The audit trail is never rewritten.** An undo adds an *Undo* entry (and a redo adds a *Redo* entry) to the Activity log and to the history of the affected asset or user, so you can always see what happened.
- Item and user IDs, asset tags and issue dates come back exactly as they were. Making a new change after an undo clears the redo list, as in any editor.
- Keeps the last 50 steps for the session. History is held in memory only, is cleared when the app closes or when a backup is restored, and appearance settings are not part of undo.
- Covered by a new automated test, `tools/test_undo.py` (26 checks).

## v2.0 - Security release
Full security audit of the app, installer and release pipeline (report: `docs/SECURITY_AUDIT_v2.0.md`). No features were removed and your data is untouched; upgrading in place keeps everything.
- **Session security rebuilt.** The old session token was embedded in the page served to anyone who could reach the local port. The app now opens with a one-time launch code that is swapped for an `HttpOnly`, `SameSite=Strict` session cookie. Nothing secret is ever present in page HTML or JavaScript, and every request is checked in constant time.
- **DNS-rebinding and cross-site protection.** Requests whose `Host` or `Origin` is not the local app are refused.
- **Strict Content-Security-Policy** and hardening headers (`nosniff`, `X-Frame-Options: DENY`, `no-referrer`, same-origin resource policy). The page runs no inline script.
- **Excel export is formula-safe.** Cells that start with `=`, `+`, `-` or `@` are written as plain text, so spreadsheet formula injection through asset notes or models is no longer possible.
- **Safer backup restore.** Backups are integrity-checked and rejected if they contain triggers or views; a `.before_restore` copy is still kept.
- **Safer Excel import.** File size, archive-expansion and row limits; `defusedxml` is bundled to block XML attacks.
- **Request limits**: 2 MB for normal requests, 64 MB for imports/restores.
- **Reset now takes a snapshot first** (`myinventory.db.before_reset`).
- **Input validation**: unknown statuses are rejected, bad numbers return a clean error, and server errors no longer expose internal details (they go to `error.log` in the data folder).
- **Stricter link and update handling**: only `https://github.com/usamabhatti7/...` links open; the update-URL override is ignored in the installed app.
- **Licensing**: the project is now under the MIT License (`LICENSE`), with `THIRD_PARTY_NOTICES.md` for bundled components. The installer shows the license on its first page and installs both files. README gains License and Security sections.
- **Release pipeline**: GitHub Actions pinned to commit SHAs, read-only permissions for the build job (write access only for the release step), pinned build dependencies, and a `SHA256SUMS.txt` published with every installer.

## v1.10
- **Transfer equipment directly to another employee** instead of returning it to stock. Open a user and press **Transfer all** (or tick individual items first and it becomes **Transfer N selected**), then search and pick the new employee. Everything moves in one step, keeps its history (logged as *Transferred*) and gets a new issue date.
- On **Former Users**, a row icon transfers all of a leaver's equipment to someone else in one click.

## v1.9
- **Richer user details**: clicking a user now shows summary tiles (items held, computers, holding since), full contact details (department, designation, location, clickable email and phone, date added) and a **Recent activity** timeline.
- **Equipment cards with specs**: every item a user holds shows its Processor, **RAM**, **ROM / Storage** and Display, plus serial, MAC, issue date, warranty and ownership. Click an item to open the full asset.
- The free-text *Storage + Memory* field is split automatically into RAM and ROM, understanding formats like `16 GB RAM | 512 GB SSD`, `8GB/256GB`, `256GB SSD / 8GB RAM` and `RAM 8GB, SSD 256GB`. The asset details panel shows the same split.

## v1.8
- **Former Users section** (sidebar): everyone marked *Inactive / left company* moves out of Users into their own page, with a live count. History is kept; anyone who still holds equipment is flagged "Holds N", with a "Still holding equipment" filter to chase returns.
- Quick actions: **Mark as left** (row icon or bulk) and **Reinstate** to bring someone back. Bulk bar on Former Users also supports move, export and delete.
- Users now lists active people only; the dashboard alert for leavers with equipment links straight to Former Users.
- **Check for updates**: small refresh icon next to the creator's name (and a button in Settings > About). Asks GitHub for the latest release, tells you if you are up to date, or offers a one-click download of the new installer. An amber dot appears when an update is waiting. Needs internet only for this check.

## v1.7
- **Row numbers** (#) on Users, Assets and Issuance Sheet tables, always counting from 1 in the current sort/filter order.
- **Select users**: checkbox on every row plus a select-all box in the header (shows a dash when only some rows are ticked). Shift-click selects a range.
- **Bulk bar for Users**: set status (Active / Inactive), move to a department, export only the selected rows to Excel, or delete (assets they hold are returned to stock after confirmation). "Select all N" and "Clear" shortcuts.
- Assets bulk bar gains **Export selected**.

## v1.6
- **Animated README**: animated banner (floating logo, drifting colour glow, rotating taglines), pulsing shine-sweep download button, animated divider and an auto-playing app tour GIF.
- Screenshots refreshed.

## v1.5
- **README rebuilt** in standard GitHub style: logo, badges, one-click **Download for Windows** button, screenshots, feature table, install guide, build guide.
- Releases now also publish a fixed-name `MyInventory_Setup.exe` so the download button always points at the newest installer.
- New `tools/seed_demo.py` to try the app with fake demo data.
- Quieter server (no error noise when a window closes mid-request).

## v1.4
- **Searchable dropdowns**: asset and user pickers (Issue asset, Issue to, Assigned to), department, category and "move users to" lists now have a type-to-search box with a live "n of N" count, keyboard support (arrows, Enter, Esc) and mouse selection. Long lists open above the field when there is no room below.
- Required dropdowns now show a clear "Please choose..." message if left empty.

## v1.3
- **Sortable tables**: click any column header on Assets, Users and Issuance Sheet to sort ascending, click again for descending (arrow shows direction; numbers and IDs sort naturally, blanks go last). Selection is kept while sorting.
- Issuance Sheet: new "Group by department" switch - turn it off to sort across the whole sheet.
- **GitHub icon** next to the creator's name (sidebar and Settings > About) opens github.com/usamabhatti7 in your default browser.

## v1.2
- **New: Appearance section** - 8 colour presets, custom colour pickers for accents, sidebar and surfaces, Light / Dark / Match Windows, corner roundness, animations on/off, live preview, reset. Saved with your data (and included in backups).
- **Installer rebuilt**: system-wide install that registers in Control Panel > Programs and Features (and Settings > Apps), Start Menu + Uninstall shortcuts, desktop shortcut, in-place upgrades, optional data removal on uninstall. Output is `MyInventory_Setup_v1.2.exe`.
- Logo and all UI colours follow the chosen theme.
- Fix: theme choice is no longer forgotten between launches.

## v1.1
- Added "Created by Usama Bhatti - UB Labs" credit, About card, publisher info.

## v1.0
- Modular IT asset manager: Dashboard, Issuance Sheet, Assets, Users, Departments, Activity, Settings; Excel import/export; backup/restore; dark mode; Ctrl+K search; installer.
