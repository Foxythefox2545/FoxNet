; FoxNet Studio per-user Windows installer
#define MyAppName "FoxNet Studio"
#define MyAppVersion "0.1.0"
#define MyAppPublisher "FoxNet"
#define MyAppExeName "FoxNet-Studio.exe"

[Setup]
AppId={{7A3D8A2F-1C8B-4D6E-9A51-4F584E455401}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\FoxNet Studio
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=Output
OutputBaseFilename=FoxNet-Studio-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesInstallIn64BitMode=x64
SetupLogging=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\\tabs\\*.py"; DestDir: "{app}\\tabs"; Flags: ignoreversion createallsubdirs
Source: "..\..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\FoxNet Studio"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\FoxNet Studio"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch FoxNet Studio"; Flags: postinstall nowait skipifsilent
