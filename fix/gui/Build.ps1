# Windows, Visual Studio Build Tools with .NET Framework 4.8 targeting pack.
# Inputs are from the repository. No NuGet, Steam login or registry imports.
param([switch]$TestPackage)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$zip = Join-Path $root 'packages\IdleMasterExtended-1.10.0-R2-win-x86.zip'
$sha = ((Get-Content -LiteralPath (Join-Path $root 'SHA256SUMS') |
    Where-Object { $_ -match '  packages/IdleMasterExtended-1\.10\.0-R2-win-x86\.zip$' }) -split '  ')[0]
if (!$sha -or (Get-FileHash -LiteralPath $zip).Hash -ne $sha) { throw 'Unexpected application ZIP' }
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$msbuild = & $vswhere -latest -products '*' -requires Microsoft.Component.MSBuild -find 'MSBuild\**\Bin\MSBuild.exe' | Select-Object -First 1
if (!$msbuild) { throw 'MSBuild is required' }
$csc = Join-Path (Split-Path $msbuild) 'Roslyn\csc.exe'
$work = Join-Path ([IO.Path]::GetTempPath()) ('ime-' + [guid]::NewGuid().ToString('N').Substring(0,8))
Add-Type -AssemblyName System.IO.Compression.FileSystem
[IO.Compression.ZipFile]::ExtractToDirectory($zip, $work)
$app = Join-Path $work 'IdleMasterExtended-1.10.0-RU'
$gui = Join-Path $app 'Source\IdleMasterExtended'
if ($TestPackage) {
    $exe = Join-Path $app 'IdleMasterExtended.exe'
    Write-Host 'Testing the executable distributed in the release ZIP'
} else {
    Copy-Item "$PSScriptRoot\frmMain.cs", "$PSScriptRoot\IdleMasterExtended.csproj" -Destination $gui -Force
    Copy-Item "$app\steam-idle.exe", "$app\steam_api.dll" -Destination "$gui\Resources" -Force
    & $msbuild "$gui\IdleMasterExtended.csproj" /noLogo /verbosity:minimal /t:Rebuild /p:Configuration=Release /p:Platform=x86 /p:LangVersion=7.3 /p:DebugType=none /p:DebugSymbols=false /p:Deterministic=true
    if ($LASTEXITCODE) { throw 'GUI build failed' }
    $exe = Join-Path $gui 'bin\x86\Release\IdleMasterExtended.exe'
}
$testDir = (New-Item -ItemType Directory -Path "$work\offline").FullName
Copy-Item $exe, "$app\HtmlAgilityPack.dll", "$app\Steamworks.NET.dll" -Destination $testDir
Copy-Item "$app\IdleMasterExtended.exe.config" -Destination "$testDir\Regression.exe.config"
Push-Location $testDir
try {
    # Never run the Steam helper or the main program entry point during tests.
    & $csc /nologo /target:winexe /platform:x86 /out:steam-idle.exe "$PSScriptRoot\FakeIdle.cs"
    if ($LASTEXITCODE) { throw 'Cannot build test double' }
    & $csc /nologo /target:exe /platform:x86 /reference:IdleMasterExtended.exe /reference:System.Windows.Forms.dll /out:Regression.exe "$PSScriptRoot\Regression.cs"
    if ($LASTEXITCODE) { throw 'Cannot build test' }
    & .\Regression.exe
    if ($LASTEXITCODE) { throw 'GUI regression failure' }
} finally {
    Pop-Location
}
if ($TestPackage) {
    Write-Host ('Packaged GUI SHA256 ' + (Get-FileHash -LiteralPath $exe).Hash)
    return
}
$out = (New-Item -Force -ItemType Directory -Path "$root\build\gui").FullName
Copy-Item -LiteralPath $exe -Destination $out -Force
Write-Host ('GUI SHA256 ' + (Get-FileHash -LiteralPath $exe).Hash)
