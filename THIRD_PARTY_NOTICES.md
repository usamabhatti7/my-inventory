# Third-Party Notices

MyInventory's own code is released under the [MIT License](LICENSE). The packaged Windows installer (`MyInventory.exe`) also bundles the open-source components below, each under its own license.

| Component | Purpose | License |
|-----------|---------|---------|
| [Python](https://www.python.org/) | Runtime embedded in the executable | Python Software Foundation License |
| [openpyxl](https://foss.heptapod.net/openpyxl/openpyxl) | Excel import and export | MIT |
| [defusedxml](https://github.com/tiran/defusedxml) | Safe XML parsing for Excel files | Python Software Foundation License |
| [PyInstaller](https://pyinstaller.org/) | Packages the app into a single executable | GPL-2.0-or-later with a bootloader exception that permits distributing the resulting executable under any license |

SQLite is in the public domain.

Exact versions used for each build are pinned in [`requirements-build.txt`](requirements-build.txt). Full license texts are included with each package and are available from the project pages above.
