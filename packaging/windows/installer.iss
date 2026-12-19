; Inno Setup 6 script — wraps the PyInstaller onedir build into a setup .exe.
; Build: iscc packaging\windows\installer.iss   (after PyInstaller has produced dist\PizzaCalculator)
; Override the version with:  iscc /DAppVersion=1.2.3 packaging\windows\installer.iss

#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#define AppName "Kalkulator Pizzy Neapolitańskiej"
#define AppExe "PizzaCalculator.exe"
; Folder holding PyInstaller's PizzaCalculator\ output; the setup .exe lands there too.
#ifndef DistDir
  #define DistDir "..\..\dist"
#endif

[Setup]
AppId={{6F1C2B9E-6A57-4C1F-9B0E-3D2A8E5C7F41}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Pizza Calculator
DefaultDirName={autopf}\PizzaCalculator
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
; Per-user install by default (no admin needed); user may opt into all-users.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir={#DistDir}
OutputBaseFilename=PizzaCalculator-Setup-{#AppVersion}
SetupIconFile=pizza.ico
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#DistDir}\PizzaCalculator\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\{cm:UninstallProgram,{#AppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
