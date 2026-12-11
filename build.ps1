param([switch]$SkipTests)
$ErrorActionPreference='Stop'
$maven=(Get-Command mvn -ErrorAction SilentlyContinue).Source
if (!$maven) { $maven='C:\Program Files\Apache NetBeans\java\maven\bin\mvn.cmd' }
if (!(Test-Path -LiteralPath $maven)) { throw 'Install Maven 3.9+ or add mvn to PATH.' }
Push-Location $PSScriptRoot
try {
    $arguments=@("-Dmaven.repo.local=$PSScriptRoot\.m2",'package')
    if($SkipTests){$arguments+='-DskipTests'}
    & $maven @arguments
    if($LASTEXITCODE -ne 0){throw 'Maven build failed.'}
} finally {Pop-Location}
