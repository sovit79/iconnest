$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$repoRoot = Split-Path -Parent $PSScriptRoot
try {
    Add-AppxPackage (Join-Path $repoRoot 'build\IconNest_1.0.0.1_x64.msix') -ErrorAction Stop
    Write-Output "ADDED"
} catch {
    Write-Output ("MSG: " + $_.Exception.Message)
}
Write-Output "---existing IconNest packages---"
Get-AppxPackage *IconNest* | ForEach-Object { $_.PackageFullName + " @ " + $_.InstallLocation }
Write-Output "---verify cert trusted---"
Get-ChildItem Cert:\CurrentUser\Root | Where-Object { $_.Subject -match 'IconNest' } | ForEach-Object { 'Root: ' + $_.Thumbprint }
Get-ChildItem Cert:\CurrentUser\TrustedPeople | Where-Object { $_.Subject -match 'IconNest' } | ForEach-Object { 'TP: ' + $_.Thumbprint }
Write-Output "---signtool verify---"
& "C:\Program Files (x86)\Windows Kits\10\bin\10.0.22621.0\x64\signtool.exe" verify /pa (Join-Path $repoRoot 'build\IconNest_1.0.0.1_x64.msix') 2>&1 | Select-Object -First 6
