@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "IME_BASE=%~dp0"
set "IME_ACTION=run"
if /I "%~1"=="--prepare" set "IME_ACTION=prepare"
if /I "%~1"=="--verify" set "IME_ACTION=verify"
if /I "%~1"=="--folder" set "IME_ACTION=folder"
if not "%~1"=="" if "%IME_ACTION%"=="run" exit /b 2
if not defined LOCALAPPDATA exit /b 1
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -NonInteractive -Command ^
  "$ErrorActionPreference='Stop';" ^
  "$zip=Join-Path $env:IME_BASE 'packages\IdleMasterExtended-1.10.0-R2-win-x86.zip';" ^
  "$sha='2262774b43596b728c5dcaa4b5b6bdd990a3cdd66930610c128c57b0729d6c53';" ^
  "if((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $sha){throw ('Archive mismatch: '+$zip)};" ^
  "Write-Host 'Idle Master Extended archive verified.'; if($env:IME_ACTION -eq 'verify'){exit 0};" ^
  "$dest=Join-Path $env:LOCALAPPDATA 'IdleMasterExtended\1.10.0-r2-2262774b';" ^
  "Add-Type -AssemblyName System.IO.Compression.FileSystem;" ^
  "if(!(Test-Path -LiteralPath $dest)){" ^
  "$stage=$dest+'.tmp-'+[guid]::NewGuid().ToString('N'); [void][IO.Directory]::CreateDirectory($stage);" ^
  "[IO.Compression.ZipFile]::ExtractToDirectory($zip,$stage);" ^
  "[IO.Directory]::Move($stage,$dest)};" ^
  "$archive=[IO.Compression.ZipFile]::OpenRead($zip);" ^
  "try{foreach($entry in $archive.Entries){" ^
  "if(!$entry.Name){continue}; $path=Join-Path $dest $entry.FullName; $stream=$entry.Open();" ^
  "try{$expected=(Get-FileHash -InputStream $stream -Algorithm SHA256).Hash}finally{$stream.Dispose()};" ^
  "if((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $expected){throw ('Local file mismatch. Move the existing installation aside and retry: '+$path)}" ^
  "}}finally{$archive.Dispose()};" ^
  "$app=Join-Path $dest 'IdleMasterExtended-1.10.0-RU';" ^
  "Write-Host ('Idle Master Extended: '+$app);" ^
  "if($env:IME_ACTION -eq 'prepare'){exit 0};" ^
  "if($env:IME_ACTION -eq 'folder'){Invoke-Item -LiteralPath $app; exit 0};" ^
  "if(Get-Process -Name IdleMasterExtended -ErrorAction SilentlyContinue){Write-Host 'Idle Master is already running.'; exit 0};" ^
  "if(!(Get-Process -Name steam -ErrorAction SilentlyContinue)){throw 'Start Steam and sign in first. Then run START.cmd again.'};" ^
  "Start-Process -FilePath (Join-Path $app 'IdleMasterExtended.exe') -WorkingDirectory $app"
if errorlevel 1 (
  echo Idle Master Extended could not start. See the message above.
  if "%IME_ACTION%"=="run" pause
  exit /b 1
)
exit /b 0
