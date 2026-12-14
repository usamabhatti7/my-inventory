; Inno Setup script - builds dist\MyInventory_Setup.exe
[Setup]
AppName=MyInventory
AppVersion=1.1
AppPublisher=UB Labs
AppCopyright=Created by Usama Bhatti, UB Labs
VersionInfoVersion=1.1.0.0
DefaultDirName={autopf}\MyInventory
DefaultGroupName=MyInventory
OutputDir=dist
OutputBaseFilename=MyInventory_Setup
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\MyInventory.exe
WizardStyle=modern
SetupIconFile=assets\logo.ico

[Files]
Source: "dist\MyInventory.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\MyInventory"; Filename: "{app}\MyInventory.exe"
Name: "{autodesktop}\MyInventory"; Filename: "{app}\MyInventory.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; Flags: unchecked

[Run]
Filename: "{app}\MyInventory.exe"; Description: "Launch MyInventory"; Flags: nowait postinstall skipifsilent
