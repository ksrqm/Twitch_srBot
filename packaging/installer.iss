; Inno Setup script. Build: ISCC /DAppVersion=0.2.0 packaging\installer.iss  (see build.ps1)
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{B1F0C3E2-6D4A-4B7E-9C1A-5E2D7A9F3C11}
AppName=Wabbitio
AppVersion={#AppVersion}
AppPublisher=ksrqm
; per-user install: no admin rights, the app folder stays writable (settings live there)
DefaultDirName={localappdata}\Programs\Wabbitio
DefaultGroupName=Wabbitio
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=Wabbitio-Setup-{#AppVersion}
SetupIconFile=..\resources\Icons\ICO\Wabbitio ICON.ico
UninstallDisplayIcon={app}\Wabbitio.exe
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
ArchitecturesInstallIn64BitMode=x64compatible

[Files]
Source: "..\dist\Wabbitio\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion createallsubdirs

[Icons]
Name: "{group}\Wabbitio"; Filename: "{app}\Wabbitio.exe"
Name: "{autodesktop}\Wabbitio"; Filename: "{app}\Wabbitio.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Run]
; also runs after a silent (auto-)update, so the app comes back by itself
Filename: "{app}\Wabbitio.exe"; Description: "Start Wabbitio"; Flags: nowait postinstall
