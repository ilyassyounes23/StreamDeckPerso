; Inno Setup Script for Stream Deck Perso Companion
#define MyAppName "Stream Deck Perso"
#define MyAppVersion "1.2.3"
#define MyAppPublisher "StreamDeckPerso"
#define MyAppExeName "StreamDeckPerso.exe"

[Setup]
AppId={{9F82C10D-6784-4DF1-A79B-841DC2C650A1}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=d:\StreamDeckPerso\dist_installer
OutputBaseFilename=StreamDeckPerso-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
CloseApplications=force
RestartApplications=no

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "startup"; Description: "Démarrer automatiquement avec Windows"; GroupDescription: "Options de démarrage :"

[Files]
Source: "d:\StreamDeckPerso\dist\StreamDeckPerso\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{userstartup}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Parameters: "--minimized"; Tasks: startup

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
procedure TerminateStreamDeck();
var
  ResultCode: Integer;
begin
  Exec('cmd.exe', '/c taskkill /F /IM StreamDeckPerso.exe /T 2>nul', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Sleep(500);
end;

function InitializeSetup(): Boolean;
begin
  TerminateStreamDeck();
  Result := True;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  TerminateStreamDeck();
  Result := '';
end;

function InitializeUninstall(): Boolean;
begin
  TerminateStreamDeck();
  Result := True;
end;
