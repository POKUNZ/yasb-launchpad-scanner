#ifndef MyAppVersion
  #define MyAppVersion "0.1.0"
#endif
#define MyAppName "YASB Launchpad Scanner"
#define MyAppPublisher "POKUNZ"
#define MyAppExeName "YASB Launchpad Scanner.exe"

[Setup]
AppId={{A8D4A5C1-93F8-4F5D-9C0B-5B9E1E3A7D42}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppComments=Unofficial community-made companion utility for YASB Launchpad.
DefaultDirName={localappdata}\Programs\YASB Launchpad Scanner
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\release
OutputBaseFilename=YASB-Launchpad-Scanner-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\{#MyAppExeName}
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\dist\YASBLaunchpadScanner\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: postinstall nowait skipifsilent

[Code]
function IsVCRedistInstalled: Boolean;
var
  Installed: Cardinal;
  Version: String;
  InstalledVersion, RequiredVersion: Int64;
begin
  Result :=
    RegQueryDWordValue(
      HKLM64,
      'SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64',
      'Installed',
      Installed
    ) and (Installed = 1);

  if Result then
  begin
    Result := RegQueryStringValue(
      HKLM64,
      'SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64',
      'Version',
      Version
    );
    if Result then
    begin
      if (Length(Version) > 0) and (Version[1] = 'v') then
        Delete(Version, 1, 1);
      Result :=
        StrToVersion(Version, InstalledVersion) and
        StrToVersion('14.44.35211.0', RequiredVersion) and
        (ComparePackedVersion(InstalledVersion, RequiredVersion) >= 0);
    end;
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  RedistPath: String;
  ResultCode: Integer;
begin
  Result := '';

  if IsVCRedistInstalled then
    Exit;

  try
    DownloadTemporaryFile(
      'https://aka.ms/vc14/vc_redist.x64.exe',
      'vc_redist.x64.exe',
      '',
      nil
    );
  except
    Result := 'The Microsoft Visual C++ x64 Runtime is required. Setup could not download it from Microsoft. Check your internet connection and try again.';
    Exit;
  end;

  RedistPath := ExpandConstant('{tmp}\vc_redist.x64.exe');
  if not ShellExec(
    'runas',
    RedistPath,
    '/install /quiet /norestart',
    '',
    SW_SHOW,
    ewWaitUntilTerminated,
    ResultCode
  ) then
  begin
    Result := Format('Setup could not start the Microsoft Visual C++ Redistributable installer: %s', [SysErrorMessage(ResultCode)]);
    Exit;
  end;

  if (ResultCode <> 0) and (ResultCode <> 3010) and (ResultCode <> 1638) then
  begin
    Result := Format('The Microsoft Visual C++ Redistributable installer failed with exit code %d.', [ResultCode]);
    Exit;
  end;

  if ResultCode = 3010 then
  begin
    NeedsRestart := True;
    Result := 'The Microsoft Visual C++ Runtime was installed, but Windows requires a restart. Restart Windows, then run this setup again.';
    Exit;
  end;

  if not IsVCRedistInstalled then
  begin
    Result := 'The Microsoft Visual C++ x64 Runtime could not be verified after installation. Setup cannot continue.';
    Exit;
  end;
end;
