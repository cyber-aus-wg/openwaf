# Removes the synthetic origin, its app pool, the scheduled session and the test folder.
# Leaves IIS features and the NTP configuration as found.
$ErrorActionPreference = 'Continue'
Import-Module WebAdministration
$site = 'owf-synthetic-origin'
$pool = 'owf-synthetic-origin'
if (Test-Path "IIS:\Sites\$site") { Stop-Website -Name $site; Remove-Website -Name $site; Write-Output "removed site $site" }
if (Test-Path "IIS:\AppPools\$pool") { Stop-WebAppPool -Name $pool; Remove-WebAppPool -Name $pool; Write-Output "removed app pool $pool" }
if (Get-ScheduledTask -TaskName 'owf-test-session' -ErrorAction SilentlyContinue) { Unregister-ScheduledTask -TaskName 'owf-test-session' -Confirm:$false; Write-Output 'removed scheduled task owf-test-session' }
if (Test-Path 'C:\owf-test') { Remove-Item 'C:\owf-test' -Recurse -Force; Write-Output 'removed C:\owf-test' }
Write-Output "site present: $(Test-Path "IIS:\Sites\$site")"
Write-Output "pool present: $(Test-Path "IIS:\AppPools\$pool")"
Write-Output "folder present: $(Test-Path 'C:\owf-test')"
