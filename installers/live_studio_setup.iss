; Live Studio - Instalador oficial para Windows 10/11 (Inno Setup 6)
#ifndef AppVersion
  #define AppVersion "2.1.0"
#endif

[Setup]
AppId={{B7F4E2C1-89A3-4D6E-91B5-3C8A1F7D2E90}
AppName=Live Studio
AppVersion={#AppVersion}
AppVerName=Live Studio {#AppVersion}
AppPublisher=CopperChain
AppPublisherURL=https://copperchain-labs.github.io/
AppSupportURL=https://github.com/copperchain-labs/Live-Studio
AppUpdatesURL=https://copperchain-labs.github.io/
DefaultDirName={autopf}\Live Studio
DefaultGroupName=Live Studio
AllowNoIcons=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=Live-Studio-Windows-Setup
SetupIconFile=live_studio.ico
UninstallDisplayIcon={app}\LiveStudio.exe
UninstallDisplayName=Live Studio
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "portuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\LiveStudio\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
#if FileExists("..\dist\MicrosoftEdgeWebview2Setup.exe")
Source: "..\dist\MicrosoftEdgeWebview2Setup.exe"; DestDir: "{tmp}"; Flags: deleteafterinstall; Check: NeedsWebView2
#endif

[Icons]
Name: "{group}\Live Studio"; Filename: "{app}\LiveStudio.exe"; IconFilename: "{app}\LiveStudio.exe"; Comment: "Live Studio"
Name: "{group}\Desinstalar Live Studio"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Live Studio"; Filename: "{app}\LiveStudio.exe"; IconFilename: "{app}\LiveStudio.exe"; Tasks: desktopicon; Comment: "Live Studio"

[Run]
Filename: "{app}\LiveStudio.exe"; Description: "{cm:LaunchProgram,Live Studio}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\LiveStudio.exe"; Flags: nowait skipifnotsilent

[Code]
function HasWebView2ExecutableInDir(const BaseDir: String): Boolean;
var
  FindRec: TFindRec;
  AppDir: String;
begin
  Result := False;
  if BaseDir = '' then Exit;
  AppDir := AddBackslash(BaseDir) + 'Microsoft\EdgeWebView\Application';
  if not DirExists(AppDir) then Exit;
  if FindFirst(AppDir + '\*', FindRec) then
  begin
    try
      repeat
        if (FindRec.Attributes and FILE_ATTRIBUTE_DIRECTORY) <> 0 then
        begin
          if (FindRec.Name <> '.') and (FindRec.Name <> '..') then
          begin
            if FileExists(AppDir + '\' + FindRec.Name + '\msedgewebview2.exe') then
            begin
              Result := True;
              Exit;
            end;
          end;
        end;
      until not FindNext(FindRec);
    finally
      FindClose(FindRec);
    end;
  end;
end;

function IsWebView2VersionOk(const Ver: String): Boolean;
var
  DotPos, Major: Integer;
begin
  Result := False;
  if (Ver = '') or (Ver = '0.0.0.0') then Exit;
  DotPos := Pos('.', Ver);
  if DotPos <= 1 then Exit;
  Major := StrToIntDef(Copy(Ver, 1, DotPos - 1), 0);
  // pywebview 6.2+ requires ICoreWebView2Environment10 (WebView2 >= 102.0.1245); require >= 110 for full modern CSS/JS
  Result := Major >= 110;
end;

function HasWebView2Registry(): Boolean;
var
  Ver: String;
begin
  Result := False;
  if RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Ver) then
    if IsWebView2VersionOk(Ver) then begin Result := True; Exit; end;
  if RegQueryStringValue(HKLM, 'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Ver) then
    if IsWebView2VersionOk(Ver) then begin Result := True; Exit; end;
  if RegQueryStringValue(HKCU, 'Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Ver) then
    if IsWebView2VersionOk(Ver) then begin Result := True; Exit; end;
end;

function HasWebView2Installed(): Boolean;
begin
  Result := False;
  if not HasWebView2Registry() then Exit;
  if HasWebView2ExecutableInDir(ExpandConstant('{commonpf32}')) then begin Result := True; Exit; end;
  if HasWebView2ExecutableInDir(ExpandConstant('{commonpf64}')) then begin Result := True; Exit; end;
  if HasWebView2ExecutableInDir(ExpandConstant('{localappdata}')) then begin Result := True; Exit; end;
end;

function NeedsWebView2(): Boolean;
begin
  Result := not HasWebView2Installed();
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Bootstrapper, FixCmd: String;
  ResultCode: Integer;
begin
  if CurStep = ssPostInstall then
  begin
    Bootstrapper := ExpandConstant('{tmp}\MicrosoftEdgeWebview2Setup.exe');
    if NeedsWebView2() and FileExists(Bootstrapper) then
    begin
      WizardForm.StatusLabel.Caption := 'Instalando/actualizando Microsoft Edge WebView2 Runtime (ventana nativa)...';
      WizardForm.ProgressGauge.Style := npbstMarquee;
      try
        // 1. Try silent install/upgrade first
        Exec(Bootstrapper, '/silent /install', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
        // 2. If still missing or outdated (< 110), run elevated with Microsoft's official progress dialog
        if NeedsWebView2() and (not WizardSilent()) then
        begin
          WizardForm.StatusLabel.Caption := 'Actualizando Microsoft Edge WebView2 Runtime...';
          if not ShellExec('runas', Bootstrapper, '/install', '', SW_SHOWNORMAL, ewWaitUntilTerminated, ResultCode) then
          begin
            Exec(Bootstrapper, '/install', '', SW_SHOWNORMAL, ewWaitUntilTerminated, ResultCode);
          end;
        end;
        // 3. If a stripped Windows build (e.g. Tiny11) left a stale <110 HKLM pv entry that caused
        //    MicrosoftEdgeWebview2Setup.exe to exit with "already installed", clear the obsolete key and retry elevated.
        if NeedsWebView2() and (not WizardSilent()) then
        begin
          WizardForm.StatusLabel.Caption := 'Reparando instalación previa de WebView2...';
          FixCmd := '/C "reg delete "HKLM\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}" /f >nul 2>&1 & reg delete "HKLM\SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}" /f >nul 2>&1 & "' + Bootstrapper + '" /install"';
          ShellExec('runas', ExpandConstant('{sys}\cmd.exe'), FixCmd, '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
        end;
      finally
        WizardForm.ProgressGauge.Style := npbstNormal;
      end;
    end;
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  ResultCode: Integer;
begin
  // Gracefully terminate any running background LiveStudio.exe server before overwriting DLLs
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM LiveStudio.exe', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Sleep(300);
  Result := '';
end;
