; Instalador de SoulDJ (Inno Setup 6). Lo compila GitHub Actions: ver .github/workflows/build.yml
; iscc /DAppVersion=1.2.0 packaging\souldj.iss

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#define AppName "SoulDJ"
#define AppExe "SoulDJ.exe"
#define AppUrl "https://github.com/Rojopelos/souldj"

[Setup]
AppId={{5B2E7C1A-6F4D-4C1E-9D8B-50A1D7C0D11F}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Just a DJ
AppPublisherURL={#AppUrl}
AppSupportURL={#AppUrl}/issues
AppUpdatesURL={#AppUrl}/releases
; Instalación por usuario (sin permisos de administrador). La carpeta tiene que poder escribirse:
; ahí se guardan la configuración, las listas y, por defecto, las descargas.
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\SoulDJ
DisableProgramGroupPage=yes
UsePreviousAppDir=yes
OutputDir=..\Output
OutputBaseFilename=SoulDJ-Setup
SetupIconFile=..\app\static\souldj.ico
UninstallDisplayIcon={app}\{#AppExe}
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos directos:"
Name: "skill"; Description: "Instalar la skill de IA «souldj-listas» en Claude Code (para generar listas de éxitos)"; GroupDescription: "Inteligencia artificial (opcional):"
Name: "claudecode"; Description: "Instalar Claude Code ahora (necesita conexión; requiere cuenta de Claude Pro o Max)"; GroupDescription: "Inteligencia artificial (opcional):"; Flags: unchecked

[Files]
Source: "..\dist\SoulDJ\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\dist_extra\sockseek.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\skill\souldj-listas\*"; DestDir: "{%USERPROFILE}\.claude\skills\souldj-listas"; Tasks: skill; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\ejemplos\*.csv"; DestDir: "{app}\listas"; Flags: onlyifdoesntexist

[Dirs]
Name: "{app}\listas"
Name: "{app}\peticiones"

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; Comment: "Descargas de Soulseek para DJs"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon; Comment: "Descargas de Soulseek para DJs"

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -Command ""irm https://claude.ai/install.ps1 | iex"""; StatusMsg: "Instalando Claude Code…"; Tasks: claudecode; Flags: runhidden waituntilterminated
Filename: "{app}\{#AppExe}"; Description: "Abrir SoulDJ"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{cmd}"; Parameters: "/c taskkill /f /im {#AppExe}"; Flags: runhidden; RunOnceId: "CerrarSoulDJ"

[UninstallDelete]
; Solo lo que se regenera solo. La configuración, las listas, el estado y las descargas se conservan.
Type: filesandordirs; Name: "{app}\app\tmp"
Type: filesandordirs; Name: "{app}\app\logs"

[Registry]
; Protocolo souldj:// (permite que la aplicación instalada en Chrome/Edge arranque SoulDJ)
Root: HKCU; Subkey: "Software\Classes\souldj"; ValueType: string; ValueName: ""; ValueData: "URL:SoulDJ"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\souldj"; ValueType: string; ValueName: "URL Protocol"; ValueData: ""
Root: HKCU; Subkey: "Software\Classes\souldj\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#AppExe}"" ""%1"""
