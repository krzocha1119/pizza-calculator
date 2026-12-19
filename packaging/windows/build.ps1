# Builds dist\PizzaCalculator-Setup-<version>.exe on Windows.
# Requirements: Python 3.11+ (python.org), Inno Setup 6 (winget install JRSoftware.InnoSetup).
# Usage (from the repo root):  powershell -ExecutionPolicy Bypass -File packaging\windows\build.ps1
$ErrorActionPreference = "Stop"
$Repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Set-Location $Repo

$Version = (Select-String -Path "__init__.py" -Pattern '__version__ = "(.+)"').Matches[0].Groups[1].Value
Write-Host "Building Pizza Calculator $Version"

if (-not (Test-Path ".venv-win")) { python -m venv .venv-win }
& .\.venv-win\Scripts\python.exe -m pip install --upgrade pip
& .\.venv-win\Scripts\python.exe -m pip install -r packaging\windows\requirements-build.txt

& .\.venv-win\Scripts\python.exe -m PyInstaller --noconfirm --clean `
    --distpath dist --workpath build packaging\windows\pizza_calculator.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }

$Iscc = (Get-Command iscc -ErrorAction SilentlyContinue).Source
if (-not $Iscc) {
    $Iscc = @(
        "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
        "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
    ) | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $Iscc) { throw "Inno Setup 6 (ISCC.exe) not found - install it: winget install JRSoftware.InnoSetup" }

& $Iscc "/DAppVersion=$Version" packaging\windows\installer.iss
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed" }
Write-Host "Done: dist\PizzaCalculator-Setup-$Version.exe"
