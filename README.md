# MyInventory  `v1.1`
_Created by **Usama Bhatti** · by **UB Labs**_

Modern IT asset management: laptops, desktops, Macs, keyboards, mice, headphones and more — who has what.

**Modules:** Dashboard · Issuance Sheet · Assets · Users · Departments · Activity log · Settings
(add/edit/delete users, departments and equipment categories; issue, transfer and return assets; print issuance forms; Excel import/export; backup/restore; dark mode; Ctrl+K quick search)

## Run from source
```
pip install openpyxl
python main.py
```
## Build the Windows installer
Install Python 3.9+ and [Inno Setup 6](https://jrsoftware.org/isdl.php), then double-click `build_exe.bat`.
Output: `dist\MyInventory_Setup.exe` (installer) and `dist\MyInventory.exe` (portable).

Data lives in `%APPDATA%\MyInventory\myinventory.db` when installed.
