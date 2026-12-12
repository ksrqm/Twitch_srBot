; Inno Setup script. Build: ISCC /DAppVersion=0.2.0 packaging\installer.iss  (see build.ps1)
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{B1F0C3E2-6D4A-4B7E-9C1A-5E2D7A9F3C11}
AppName=Song Request Bot
AppVersion={#AppVersion}
AppPublisher=ksrqm
; per-user install: no admin rights, the app folder stays writable (settings live there)
DefaultDirName={localappdata}\Programs\SrBot
DefaultGroupName=Song Request Bot
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=SrBot-Setup-{#AppVersion}
SetupIconFile=..\resources\Icons\ICO\SRBOT ICON.ico
UninstallDisplayIcon={app}\SrBot.exe
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
ArchitecturesInstallIn64BitMode=x64compatible

[Files]
Source: "..\dist\SrBot\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion createallsubdirs

[Icons]
Name: "{group}\Song Request Bot"; Filename: "{app}\SrBot.exe"
Name: "{autodesktop}\Song Request Bot"; Filename: "{app}\SrBot.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Run]
; also runs after a silent (auto-)update, so the app comes back by itself
Filename: "{app}\SrBot.exe"; Description: "Start Song Request Bot"; Flags: nowait postinstall
