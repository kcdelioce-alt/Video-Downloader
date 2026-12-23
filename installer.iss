#define App "KC DELI Video Downloader"
#define Ver "2.0.0"

[Setup]
AppId={{7C0E4B52-9A1F-4E8B-9C57-2D6B1F3A8E41}
AppName={#App}
AppVersion={#Ver}
AppVerName={#App} {#Ver}
AppPublisher=KC DELI
AppCopyright=© 2026 KC DELI
VersionInfoCompany=KC DELI
VersionInfoProductName={#App}
VersionInfoVersion={#Ver}
DefaultDirName={autopf}\KC DELI\Video Downloader
DisableProgramGroupPage=yes
DisableWelcomePage=no
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=assets\KC_DELI.ico
WizardSmallImageFile=assets\wizard.png
WizardStyle=modern dark
UninstallDisplayIcon={app}\{#App}.exe
UninstallDisplayName={#App}
OutputBaseFilename=KC_DELI_VideoDownloader_Setup
Compression=lzma2/ultra64
SolidCompression=yes
CloseApplications=yes

[Languages]
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked

[Files]
Source: "dist\{#App}\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\{#App}"; Filename: "{app}\{#App}.exe"
Name: "{autodesktop}\{#App}"; Filename: "{app}\{#App}.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\{#App}.exe"; Description: "{cm:LaunchProgram,{#App}}"; Flags: nowait postinstall skipifsilent

[Code]
function HasWebView2: Boolean;
var V, K: String;
begin
  K := 'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';
  Result := (RegQueryStringValue(HKLM32, K, 'pv', V) or RegQueryStringValue(HKCU, K, 'pv', V))
    and (V <> '') and (V <> '0.0.0.0');
end;

procedure CurStepChanged(CurStep: TSetupStep);
var Code: Integer;
begin
  if (CurStep <> ssPostInstall) or HasWebView2 then exit;
  try
    DownloadTemporaryFile('https://go.microsoft.com/fwlink/p/?LinkId=2124703', 'webview2.exe', '', nil);
    Exec(ExpandConstant('{tmp}\webview2.exe'), '/silent /install', '', SW_HIDE, ewWaitUntilTerminated, Code);
  except
    SuppressibleMsgBox('Installez « Microsoft Edge WebView2 Runtime » pour lancer l''application.', mbError, MB_OK, IDOK);
  end;
end;
