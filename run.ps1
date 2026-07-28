Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonExe = Join-Path $projectRoot 'venv\Scripts\python.exe'

if (-not (Test-Path $pythonExe)) {
    throw "venv not found. Run .\install.ps1 first."
}

$env:JAVA_HOME = 'C:\Program Files\Java\jdk-11'
$env:Path = "$env:JAVA_HOME\bin;$env:Path"

& $pythonExe (Join-Path $projectRoot 'app.py')
