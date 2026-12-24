# Test-OpenWafTestServer.ps1
# Verifies the OpenWAF Windows test server configuration produced by
# Install-OpenWafTestServer.ps1. Read-only except for temporary smoke-test
# applications, which are removed after verification.
#
# Exit codes: 0 = all checks passed, 1 = one or more checks failed.

[CmdletBinding()]
param(
    [switch]$SkipSmokeTests
)

$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'

$script:Passed = 0
$script:Failed = 0
$script:Results = @()

function Add-Result {
    param([string]$Name, [bool]$Ok, [string]$Detail = '')
    $script:Results += [pscustomobject]@{ Name = $Name; Ok = $Ok; Detail = $Detail }
    if ($Ok) { $script:Passed++; Write-Host "[PASS] $Name" -ForegroundColor Green }
    else     { $script:Failed++; Write-Host "[FAIL] $Name -- $Detail" -ForegroundColor Red }
    if ($Detail) { Write-Host "       $Detail" }
}

function Test-Check {
    param([string]$Name, [scriptblock]$Block)
    try {
        $detail = & $Block
        Add-Result -Name $Name -Ok $true -Detail $detail
    } catch {
        Add-Result -Name $Name -Ok $false -Detail $_.Exception.Message
    }
}

Write-Host "=== OpenWAF Test Server Verification ===" -ForegroundColor Cyan
Write-Host "Host: $env:COMPUTERNAME  Time: $(Get-Date -Format o)"
Write-Host ""

# --- 1. Windows features ------------------------------------------------------

Write-Host "--- Windows Features ---" -ForegroundColor Yellow
$requiredFeatures = @(
    'Web-Server','Web-WebServer','Web-Common-Http','Web-Default-Doc','Web-Http-Errors',
    'Web-Static-Content','Web-Http-Redirect',
    'NET-Framework-45-Core','NET-Framework-45-ASPNET','Web-Net-Ext45','Web-Asp-Net45',
    'Web-ISAPI-Ext','Web-ISAPI-Filter','Web-WebSockets',
    'Web-Filtering','Web-Windows-Auth',
    'Web-Http-Logging','Web-Log-Libraries','Web-Request-Monitor','Web-Http-Tracing',
    'Web-Stat-Compression','Web-Dyn-Compression',
    'Web-Mgmt-Tools','Web-Mgmt-Console','Web-Scripting-Tools'
)
$installed = @{}
Get-WindowsFeature | ForEach-Object { if ($_.Installed) { $installed[$_.Name] = $true } }
$missing = $requiredFeatures | Where-Object { -not $installed.ContainsKey($_) }
if ($missing.Count -eq 0) {
    Add-Result -Name 'All required Windows features installed' -Ok $true -Detail "$($requiredFeatures.Count) features"
} else {
    Add-Result -Name 'All required Windows features installed' -Ok $false -Detail "Missing: $($missing -join ', ')"
}

# --- 2. Services --------------------------------------------------------------

Write-Host "`n--- Services ---" -ForegroundColor Yellow
foreach ($svc in @('WAS','W3SVC')) {
    Test-Check -Name "Service $svc running and Automatic" -Block {
        $s = Get-Service -Name $svc -ErrorAction Stop
        if ($s.Status -ne 'Running') { throw "Status is $($s.Status), expected Running." }
        if ($s.StartType -ne 'Automatic') { throw "StartType is $($s.StartType), expected Automatic." }
        return "Running / Automatic"
    }
}

# --- 3. IIS -------------------------------------------------------------------

Write-Host "`n--- IIS ---" -ForegroundColor Yellow
Import-Module WebAdministration -ErrorAction SilentlyContinue

Test-Check -Name 'IIS configuration valid (appcmd)' -Block {
    $out = & $env:windir\System32\inetsrv\appcmd.exe list config 2>&1
    if ($LASTEXITCODE -ne 0) { throw "appcmd exited $LASTEXITCODE" }
    return 'Configuration lists without error'
}

Test-Check -Name 'Application pool OpenWAF-Framework exists' -Block {
    $out = & $env:windir\System32\inetsrv\appcmd.exe list apppool OpenWAF-Framework 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Pool not found or appcmd error: $out" }
    return "$out"
}

Test-Check -Name 'Application pool OpenWAF-Core exists' -Block {
    $out = & $env:windir\System32\inetsrv\appcmd.exe list apppool OpenWAF-Core 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Pool not found or appcmd error: $out" }
    return "$out"
}

Test-Check -Name 'Default Web Site running' -Block {
    $site = Get-Website -Name 'Default Web Site' -ErrorAction Stop
    if ($site.State -ne 'Started') { throw "State is $($site.State)" }
    return "State: $($site.State), bindings: $(($site.bindings.Collection | ForEach-Object { $_.protocol + '://' + $_.bindingInformation }) -join ', ')"
}

Test-Check -Name 'HTTP responds locally' -Block {
    $r = Invoke-WebRequest -Uri 'http://127.0.0.1/' -UseBasicParsing -TimeoutSec 15 -ErrorAction Stop
    if ($r.StatusCode -ne 200) { throw "Status $($r.StatusCode)" }
    return "HTTP 200, $($r.RawContentLength) bytes"
}

Test-Check -Name 'Deployment directories exist' -Block {
    foreach ($d in @('C:\inetpub\openwaf','C:\inetpub\openwaf\framework','C:\inetpub\openwaf\core')) {
        if (-not (Test-Path $d)) { throw "Missing $d" }
    }
    return 'All three directories present'
}

Test-Check -Name 'IIS request logs generated' -Block {
    $logDir = 'C:\inetpub\logs\LogFiles\W3SVC1'
    if (-not (Test-Path $logDir)) { throw "Log directory $logDir not found" }
    $latest = Get-ChildItem $logDir -Filter '*.log' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($null -eq $latest) { throw 'No log files present' }
    return "Latest log: $($latest.Name) ($([math]::Round($latest.Length/1KB,1)) KB, $($latest.LastWriteTime))"
}

# --- 4. ASP.NET Framework smoke test -----------------------------------------

if (-not $SkipSmokeTests) {
    Write-Host "`n--- ASP.NET Framework smoke test ---" -ForegroundColor Yellow
    $smokeDir = 'C:\inetpub\openwaf\framework\smoketest'
    $smokeApp = 'C:\inetpub\openwaf\framework\__owaf_smoke'
    try {
        New-Item -ItemType Directory -Path $smokeDir -Force | Out-Null
        $aspx = @'
<%@ Page Language="C#" %>
<%
    Response.ContentType = "text/plain";
    Response.Write("OWAF-SMOKE-FX:" + DateTime.UtcNow.ToString("o") + ":pid=" + System.Diagnostics.Process.GetCurrentProcess().Id);
%>
'@
        Set-Content -Path (Join-Path $smokeDir 'smoke.aspx') -Value $aspx -Encoding UTF8

        # Create a temporary application under the framework pool.
        $existingApp = Get-WebApplication -Site 'Default Web Site' -ErrorAction SilentlyContinue | Where-Object { $_.path -eq '/__owaf_smoke' }
        if ($null -eq $existingApp) {
            New-WebApplication -Name '__owaf_smoke' -Site 'Default Web Site' -PhysicalPath $smokeDir -ApplicationPool 'OpenWAF-Framework' | Out-Null
        }

        $r = Invoke-WebRequest -Uri 'http://127.0.0.1/__owaf_smoke/smoke.aspx' -UseBasicParsing -TimeoutSec 20 -ErrorAction Stop
        if ($r.Content -notmatch 'OWAF-SMOKE-FX:') { throw "Unexpected response: $($r.Content.Substring(0, [Math]::Min(120, $r.Content.Length)))" }
        Add-Result -Name 'ASP.NET Framework executes server-side code' -Ok $true -Detail $r.Content.Trim()
    } catch {
        Add-Result -Name 'ASP.NET Framework executes server-side code' -Ok $false -Detail $_.Exception.Message
    } finally {
        # Remove the temporary application and files.
        try {
            $app = Get-WebApplication -Site 'Default Web Site' -ErrorAction SilentlyContinue | Where-Object { $_.path -eq '/__owaf_smoke' }
            if ($null -ne $app) { Remove-WebApplication -Name '__owaf_smoke' -Site 'Default Web Site' -ErrorAction SilentlyContinue }
            Remove-Item $smokeDir -Recurse -Force -ErrorAction SilentlyContinue
        } catch { Write-Host "       (cleanup warning: $_)" }
    }
}

# --- 5. ASP.NET Core ----------------------------------------------------------

Write-Host "`n--- ASP.NET Core ---" -ForegroundColor Yellow
Test-Check -Name 'dotnet --list-runtimes reports runtimes' -Block {
    $dotnet = 'C:\Program Files\dotnet\dotnet.exe'
    if (-not (Test-Path $dotnet)) { throw 'dotnet.exe not found' }
    $out = & $dotnet --list-runtimes 2>&1
    if ($LASTEXITCODE -ne 0) { throw "dotnet exited $LASTEXITCODE" }
    $lines = $out | Where-Object { $_ -match '\S' }
    if (-not $lines) { throw 'No runtimes listed' }
    return ($lines -join ' | ')
}

Test-Check -Name 'AspNetCoreModuleV2 registered with IIS' -Block {
    $mod = Get-WebGlobalModule -Name 'AspNetCoreModuleV2' -ErrorAction Stop
    if (-not $mod) { throw 'Module not registered' }
    return "Registered: $($mod.name)"
}

Test-Check -Name 'ASP.NET Core Module V2 exists on disk' -Block {
    $dll = 'C:\Program Files\IIS\Asp.Net Core Module\V2\aspnetcorev2.dll'
    if (-not (Test-Path $dll)) { throw "$dll not found" }
    $vi = (Get-Item $dll).VersionInfo
    return "Version $($vi.FileVersion)"
}

if (-not $SkipSmokeTests) {
    Write-Host "`n--- ASP.NET Core smoke test ---" -ForegroundColor Yellow
    # Build a minimal app if the dotnet SDK is available on this machine; otherwise skip.
    $dotnet = 'C:\Program Files\dotnet\dotnet.exe'
    $sdkAvailable = $false
    if (Test-Path $dotnet) {
        $sdks = & $dotnet --list-sdks 2>&1
        if ($LASTEXITCODE -eq 0 -and $sdks) { $sdkAvailable = $true }
    }
    if (-not $sdkAvailable) {
        Add-Result -Name 'ASP.NET Core app served by IIS' -Ok $true -Detail 'SKIPPED: no .NET SDK on target; publish externally and deploy manually.'
    } else {
        try {
            $work = Join-Path $env:TEMP 'owaf-core-smoke'
            if (Test-Path $work) { Remove-Item $work -Recurse -Force }
            New-Item -ItemType Directory -Path $work -Force | Out-Null
            Push-Location $work
            & $dotnet new web -n SmokeApp --force 2>&1 | Out-Null
            if ($LASTEXITCODE -ne 0) { throw 'dotnet new failed' }
            Set-Location (Join-Path $work 'SmokeApp')
            # Replace Program.cs with a minimal handler returning a known marker.
            $prog = @'
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();
app.MapGet("/", () => "OWAF-SMOKE-CORE:ok");
app.Run();
'@
            Set-Content -Path 'Program.cs' -Value $prog -Encoding UTF8
            $publishDir = Join-Path $work 'publish'
            & $dotnet publish -c Release -o $publishDir 2>&1 | Out-Null
            if ($LASTEXITCODE -ne 0) { throw 'dotnet publish failed' }

            $targetDir = 'C:\inetpub\openwaf\core\__owaf_smoke'
            if (Test-Path $targetDir) { Remove-Item $targetDir -Recurse -Force }
            Copy-Item $publishDir $targetDir -Recurse

            $existingApp = Get-WebApplication -ErrorAction SilentlyContinue | Where-Object { $_.path -eq '/__owaf_core_smoke' }
            if ($null -eq $existingApp) {
                New-WebApplication -Site 'Default Web Site' -Path '/__owaf_core_smoke' -PhysicalPath $targetDir -ApplicationPool 'OpenWAF-Core' | Out-Null
            }

            $r = Invoke-WebRequest -Uri 'http://127.0.0.1/__owaf_core_smoke/' -UseBasicParsing -TimeoutSec 30 -ErrorAction Stop
            if ($r.Content -notmatch 'OWAF-SMOKE-CORE:ok') { throw "Unexpected response: $($r.Content.Substring(0, [Math]::Min(120, $r.Content.Length)))" }
            Add-Result -Name 'ASP.NET Core app served by IIS' -Ok $true -Detail $r.Content.Trim()
        } catch {
            Add-Result -Name 'ASP.NET Core app served by IIS' -Ok $false -Detail $_.Exception.Message
        } finally {
            Pop-Location -ErrorAction SilentlyContinue
            try {
                $app = Get-WebApplication -ErrorAction SilentlyContinue | Where-Object { $_.path -eq '/__owaf_core_smoke' }
                if ($null -ne $app) { Remove-WebApplication -Name '/__owaf_core_smoke' -Site 'Default Web Site' -ErrorAction SilentlyContinue }
                Remove-Item 'C:\inetpub\openwaf\core\__owaf_smoke' -Recurse -Force -ErrorAction SilentlyContinue
                Remove-Item $work -Recurse -Force -ErrorAction SilentlyContinue
            } catch { Write-Host "       (cleanup warning: $_)" }
        }
    }
}

# --- 6. Network ---------------------------------------------------------------

Write-Host "`n--- Network ---" -ForegroundColor Yellow
Test-Check -Name 'Port 80 listening' -Block {
    $l = Get-NetTCPConnection -LocalPort 80 -State Listen -ErrorAction Stop
    if (-not $l) { throw 'Nothing listening on 80' }
    return "Listening on $(($l | Select-Object -ExpandProperty LocalAddress -Unique) -join ', ')"
}

Test-Check -Name 'Firewall rules scoped to 10.11.22.0/24' -Block {
    $rules = Get-NetFirewallRule -DisplayName 'OpenWAF *' -ErrorAction Stop
    if (-not $rules) { throw 'No OpenWAF firewall rules found' }
    foreach ($r in $rules) {
        $af = $r | Get-NetFirewallAddressFilter
        # Accept either CIDR notation or subnet mask notation for 10.11.22.0/24
        if (($af.RemoteAddress -notcontains '10.11.22.0/24') -and ($af.RemoteAddress -notcontains '10.11.22.0/255.255.255.0')) {
            throw "Rule '$($r.DisplayName)' allows from $($af.RemoteAddress -join ',')"
        }
    }
    return "$($rules.Count) rules, all scoped to 10.11.22.0/24"
}

Test-Check -Name 'SSH connectivity preserved (sshd running)' -Block {
    $s = Get-Service -Name sshd -ErrorAction Stop
    if ($s.Status -ne 'Running') { throw "sshd is $($s.Status)" }
    return 'sshd Running'
}

Test-Check -Name 'Defender Firewall enabled on all profiles' -Block {
    $profiles = Get-NetFirewallProfile
    $disabled = $profiles | Where-Object { -not $_.Enabled }
    if ($disabled) { throw "Disabled: $($disabled.Name -join ', ')" }
    return 'Domain, Private, Public all enabled'
}

# --- Summary ------------------------------------------------------------------

Write-Host "`n=== Summary ===" -ForegroundColor Cyan
Write-Host "Passed: $script:Passed   Failed: $script:Failed"
Write-Host ""
$script:Results | Format-Table -AutoSize Name, Ok, Detail

if ($script:Failed -gt 0) { exit 1 }
exit 0