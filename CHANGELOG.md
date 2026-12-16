# Changelog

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
