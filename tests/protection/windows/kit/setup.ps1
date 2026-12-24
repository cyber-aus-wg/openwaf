# Creates the synthetic origin under IIS on loopback only. Refuses to replace an existing site.
$ErrorActionPreference = 'Stop'
Import-Module WebAdministration
$root = 'C:\owf-test'
$site = 'owf-synthetic-origin'
$pool = 'owf-synthetic-origin'
$port = 18080
$kit = Join-Path $root 'kit'

if (Test-Path "IIS:\Sites\$site") { throw "site already exists: $site" }
New-Item -ItemType Directory -Force -Path "$root\origin\site", "$root\state", "$root\evidence" | Out-Null
Copy-Item (Join-Path $kit 'origin\synthetic-origin.ashx') "$root\origin\site\" -Force

if (-not (Test-Path "IIS:\AppPools\$pool")) { New-WebAppPool -Name $pool | Out-Null }
Set-ItemProperty "IIS:\AppPools\$pool" -Name managedRuntimeVersion -Value 'v4.0'
Set-ItemProperty "IIS:\AppPools\$pool" -Name managedPipelineMode -Value 'Integrated'

New-Website -Name $site -PhysicalPath "$root\origin\site" -ApplicationPool $pool -IPAddress 127.0.0.1 -Port $port -Force | Out-Null

# The IIS first-point record is the default W3C log. Request IDs travel in the query
# string (rid=) so that the default cs-uri-query field carries them.

foreach ($dir in @("$root\origin", "$root\state", "$root\evidence")) {
    icacls $dir /grant "IIS AppPool\${pool}:(OI)(CI)M" | Out-Null
}

Write-Output "site: $(Get-Website -Name $site | Select-Object -ExpandProperty State)"
Write-Output "binding: $((Get-WebBinding -Name $site | Select-Object -ExpandProperty bindingInformation) -join ',')"
Write-Output "app pool: $(Get-WebAppPoolState -Name $pool | Select-Object -ExpandProperty Value)"
Write-Output "log folder: C:\inetpub\logs\LogFiles\W3SVC$((Get-Website -Name $site).id)"
