; MyInventory installer - built with Inno Setup 6  ->  dist\MyInventory_Setup_v2.0.exe
#define MyAppName "MyInventory"
#define MyAppVersion "2.0"
#define MyAppPublisher "UB Labs"
#define MyAppExe "MyInventory.exe"

[Setup]
; Fixed AppId: lets a newer version upgrade the old one in place and registers ONE entry in Control Panel.
AppId={{15DF5CC6-42A0-427E-AC74-CA7173D9808C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL=https://github.com/usamabhatti7/my-inventory
AppSupportURL=https://github.com/usamabhatti7/my-inventory/issues
AppCopyright=Created by Usama Bhatti, UB Labs
VersionInfoVersion={#MyAppVersion}.0.0
VersionInfoCompany={#MyAppPublisher}
VersionInfoProductName={#MyAppName}
VersionInfoDescription={#MyAppName} Setup
; System-wide install (asks for administrator): appears in Control Panel > Programs and Features
LicenseFile=LICENSE
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64
DefaultDirName={autopf}\{#MyAppName}
DisableProgramGroupPage=yes
OutputDir=dist
OutputBaseFilename=MyInventory_Setup_v{#MyAppVersion}
SetupIconFile=assets\logo.ico
UninstallDisplayIcon={app}\{#MyAppExe}
UninstallDisplayName={#MyAppName}
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Shortcuts:"

[Files]
Source: "dist\{#MyAppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"
Name: "{autoprograms}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExe}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Code]
// Your data lives in %APPDATA%\MyInventory. Keep it by default so reinstalling never loses anything.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if (CurUninstallStep = usPostUninstall) and (not UninstallSilent) then
    if MsgBox('Also delete your MyInventory data (assets, users, departments, theme)?' + #13#10 + #13#10 +
              'Choose No to keep your data for a future reinstall.', mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
      DelTree(ExpandConstant('{userappdata}\MyInventory'), True, True, True);
end;
