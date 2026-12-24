# Install-OpenWafTestServer.ps1
# Provisions Windows Server 2025 as an OpenWAF integration test backend:
# IIS, ASP.NET Framework 4.x hosting, ASP.NET Core .NET 10 Hosting Bundle,
# application pools, deployment directories, firewall rules and logging.
#
# Idempotent: detects existing installations and skips completed work.
# Safe to re-run after a reboot. No credentials are embedded.
# Exit codes: 0 = success, 1 = failure (see console output for the failing step).

[CmdletBinding()]
param(
    [string]$DotNetBundleUrl = '',
    [switch]$SkipReboot,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

# --- helpers -----------------------------------------------------------------

function Write-Step { param([string]$Message) Write-Host "[STEP] $Message" -ForegroundColor Cyan }
function Write-Ok   { param([string]$Message) Write-Host "[ OK ] $Message" -ForegroundColor Green }
function Write-Warn { param([string]$Message) Write-Host "[WARN] $Message" -ForegroundColor Yellow }
function Write-Fail { param([string]$Message) Write-Host "[FAIL] $Message" -ForegroundColor Red }

function Test-RebootPending {
    $cbs = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending'
    $wu  = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired'
    return (Test-Path $cbs) -or (Test-Path $wu)
}

function Wait-ForConnectivity {
    param([int]$TimeoutSeconds = 300)
    Write-Step "Waiting for SSH/service connectivity to return..."
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 10
        if (-not (Test-RebootPending)) {
            # services check happens in verification script; here just ensure W3SVC can start
            Write-Ok "Reboot-pending flag cleared."
            return $true
        }
    }
    Write-Warn "Connectivity wait timed out after $TimeoutSeconds s."
    return $false
}

# --- 1. Inspect ---------------------------------------------------------------

Write-Step "Inspecting environment"
$os = Get-CimInstance Win32_OperatingSystem
Write-Host "  OS: $($os.Caption) Build $($os.BuildNumber)"
$cs = Get-CimInstance Win32_ComputerSystem
Write-Host "  RAM: $([math]::Round($cs.TotalPhysicalMemory/1GB,1)) GB"
$disk = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='C:'"
Write-Host "  Free disk: $([math]::Round($disk.FreeSpace/1GB,1)) GB of $([math]::Round($disk.Size/1GB,1)) GB"

if (Test-RebootPending) {
    Write-Warn "A reboot is pending. Continuing; some steps may require a second pass after reboot."
}

# --- 2. Windows features ------------------------------------------------------

Write-Step "Resolving and installing Windows features"

$featureMap = [ordered]@{
    # Web server core
    'Web-Server'          = $true
    'Web-WebServer'       = $true
    'Web-Common-Http'     = $true
    'Web-Default-Doc'     = $true
    'Web-Http-Errors'     = $true
    'Web-Static-Content'  = $true
    'Web-Http-Redirect'   = $true
    # Application development
    'NET-Framework-45-Core'   = $true
    'NET-Framework-45-ASPNET' = $true
    'Web-Net-Ext45'           = $true
    'Web-Asp-Net45'           = $true
    'Web-ISAPI-Ext'           = $true
    'Web-ISAPI-Filter'        = $true
    'Web-WebSockets'          = $true
    # Security
    'Web-Filtering'     = $true
    'Web-Windows-Auth'  = $true
    # Diagnostics
    'Web-Http-Logging'   = $true
    'Web-Log-Libraries'  = $true
    'Web-Request-Monitor'= $true
    'Web-Http-Tracing'   = $true
    # Performance
    'Web-Stat-Compression' = $true
    'Web-Dyn-Compression'  = $true
    # Management
    'Web-Mgmt-Tools'     = $true
    'Web-Mgmt-Console'   = $true
    'Web-Scripting-Tools'= $true
}

# Resolve against the target: only install features that exist and are Available/Removed.
$available = @{}
Get-WindowsFeature | ForEach-Object { $available[$_.Name] = $_ }

$toInstall = @()
foreach ($name in $featureMap.Keys) {
    if (-not $available.ContainsKey($name)) {
        Write-Warn "Feature '$name' not present on this OS; skipping."
        continue
    }
    $f = $available[$name]
    if ($f.Installed) {
        Write-Host "  [skip] $name already installed"
    } elseif ($f.Available -or $f.InstallState -eq 'Available') {
        $toInstall += $name
    } else {
        Write-Warn "Feature '$name' state is '$($f.InstallState)'; skipping."
    }
}

if ($toInstall.Count -gt 0) {
    Write-Host "  Installing: $($toInstall -join ', ')"
    $result = Install-WindowsFeature -Name $toInstall -IncludeManagementTools -ErrorAction Stop
    if ($result.ExitCode -ne 0 -and $result.Success -ne $true) {
        Write-Fail "Install-WindowsFeature failed with exit code $($result.ExitCode)."
        exit 1
    }
    Write-Ok "Windows features installed."
} else {
    Write-Ok "All required Windows features already installed."
}

# Ensure WAS and W3SVC are set to automatic (they may have been set by the install).
Write-Step "Configuring service start types"
foreach ($svc in @('WAS','W3SVC')) {
    $s = Get-Service -Name $svc -ErrorAction SilentlyContinue
    if ($null -eq $s) { Write-Warn "Service $svc not found."; continue }
    if ($s.StartType -ne 'Automatic') {
        Set-Service -Name $svc -StartupType Automatic
        Write-Ok "$svc set to Automatic."
    } else {
        Write-Host "  [skip] $svc already Automatic."
    }
    if ($s.Status -ne 'Running') {
        Start-Service -Name $svc
        Write-Ok "$svc started."
    } else {
        Write-Host "  [skip] $svc already running."
    }
}

# --- 3. ASP.NET Core Hosting Bundle ------------------------------------------

Write-Step "Checking .NET Hosting Bundle"

$bundleInstalled = $false
$regPaths = @(
    'HKLM:\SOFTWARE\dotnet\Setup\InstalledVersions\x64\sharedfx\Microsoft.AspNetCore.App',
    'HKLM:\SOFTWARE\WOW6432Node\dotnet\Setup\InstalledVersions\x64\sharedfx\Microsoft.AspNetCore.App'
)
foreach ($p in $regPaths) {
    if (Test-Path $p) { $bundleInstalled = $true; break }
}
# Also check via the ANCM module presence as a secondary signal.
if (-not $bundleInstalled) {
    $ancm = 'C:\Program Files\IIS\Asp.Net Core Module\V2\aspnetcorev2.dll'
    if (Test-Path $ancm) { $bundleInstalled = $true }
}

if ($bundleInstalled -and -not $Force) {
    Write-Ok "ASP.NET Core Hosting Bundle already present; skipping download."
} else {
    Write-Step "Downloading .NET 10 LTS Hosting Bundle"
    $installerPath = Join-Path $env:TEMP 'dotnet-hosting-win.exe'

    # Resolve the download URL from Microsoft's official release metadata.
    # The aka.ms short links are unreliable; use the builds.dotnet.microsoft.com API.
    if ($DotNetBundleUrl) {
        $officialUrl = $DotNetBundleUrl
        Write-Host "  Using supplied URL: $officialUrl"
    } else {
        try {
            Write-Host "  Resolving latest .NET 10 Hosting Bundle from release metadata..."
            $meta = Invoke-RestMethod -Uri 'https://builds.dotnet.microsoft.com/dotnet/release-metadata/10.0/releases.json' -UseBasicParsing -ErrorAction Stop
            $latest = $meta.releases | Sort-Object { [version]$_.release-version } -Descending | Select-Object -First 1
            $ver = $latest.release-version
            $hostingFile = $latest.aspnetcore-runtime.files | Where-Object { $_.name -eq 'dotnet-hosting-win.exe' } | Select-Object -First 1
            if (-not $hostingFile) {
                Write-Fail "Could not find dotnet-hosting-win.exe in release metadata for $ver."
                exit 1
            }
            $officialUrl = $hostingFile.url
            Write-Host "  Resolved: .NET $ver Hosting Bundle"
        } catch {
            Write-Fail "Could not resolve download URL from release metadata: $_"
            exit 1
        }
    }

    try {
        Write-Host "  Fetching from: $officialUrl"
        Invoke-WebRequest -Uri $officialUrl -OutFile $installerPath -UseBasicParsing -ErrorAction Stop
    } catch {
        Write-Fail "Download failed: $_"
        exit 1
    }

    # Sanity-check the downloaded file is a PE executable, not an HTML error page.
    $bytes = [System.IO.File]::ReadAllBytes($installerPath)
    if ($bytes.Length -lt 4 -or $bytes[0] -ne 0x4D -or $bytes[1] -ne 0x5A) {
        Write-Fail "Downloaded file is not a Windows executable (first bytes: $($bytes[0..3] -join ','))."
        Remove-Item $installerPath -Force -ErrorAction SilentlyContinue
        exit 1
    }
    Write-Host "  Downloaded $([math]::Round($bytes.Length/1MB,1)) MB installer."

    # Verify Authenticode signature before execution.
    Write-Step "Verifying installer signature"
    $sig = Get-AuthenticodeSignature -FilePath $installerPath
    if ($sig.SignatureType -ne 'Valid' -or $sig.Status -ne 'Ok') {
        Write-Fail "Installer signature invalid: $($sig.Status) / $($sig.SignatureType). Publisher: $($sig.SignerCertificate.Subject)"
        Remove-Item $installerPath -Force -ErrorAction SilentlyContinue
        exit 1
    }
    $publisher = $sig.SignerCertificate.Subject
    Write-Ok "Signature valid. Publisher: $publisher"
    if ($publisher -notmatch 'Microsoft') {
        Write-Fail "Publisher is not Microsoft; aborting."
        exit 1
    }

    Write-Step "Installing Hosting Bundle silently"
    $proc = Start-Process -FilePath $installerPath -ArgumentList '/install','/quiet','/norestart' -Wait -PassThru
    $exitCode = $proc.ExitCode
    Write-Host "  Installer exit code: $exitCode"
    # 0 = success, 3010 = success reboot required, 1641 = reboot initiated
    if ($exitCode -notin @(0, 3010, 1641)) {
        Write-Fail "Hosting Bundle install failed with exit code $exitCode."
        Remove-Item $installerPath -Force -ErrorAction SilentlyContinue
        exit 1
    }
    Write-Ok "Hosting Bundle installed (exit $exitCode)."
    Remove-Item $installerPath -Force -ErrorAction SilentlyContinue

    if ($exitCode -in @(3010, 1641) -and -not $SkipReboot) {
        Write-Warn "Reboot required after Hosting Bundle install."
        Write-Step "Initiating controlled reboot..."
        shutdown /r /t 15 /c "OpenWAF test server: reboot for .NET Hosting Bundle"
        exit 0
    }
}

# --- 4. IIS configuration -----------------------------------------------------

Write-Step "Configuring IIS application pools and directories"

Import-Module WebAdministration -ErrorAction Stop

$poolDefs = @(
    @{ Name = 'OpenWAF-Framework'; Runtime = 'v4.0';        Pipeline = 'Integrated'; Dir = 'C:\inetpub\openwaf\framework' },
    @{ Name = 'OpenWAF-Core';      Runtime = 'No Managed Code'; Pipeline = 'Integrated'; Dir = 'C:\inetpub\openwaf\core' }
)

foreach ($pool in $poolDefs) {
    $existing = Get-WebAppPool -Name $pool.Name -ErrorAction SilentlyContinue
    if ($null -eq $existing) {
        New-WebAppPool -Name $pool.Name | Out-Null
        Write-Ok "Created application pool '$($pool.Name)'."
    } else {
        Write-Host "  [skip] Application pool '$($pool.Name)' already exists."
    }
    # Enforce desired settings (idempotent).
    Set-ItemProperty "IIS:\AppPools\$($pool.Name)" -Name managedRuntimeVersion -Value $pool.Runtime
    Set-ItemProperty "IIS:\AppPools\$($pool.Name)" -Name managedPipelineMode   -Value $pool.Pipeline
    Set-ItemProperty "IIS:\AppPools\$($pool.Name)" -Name processModel.identityType -Value 'ApplicationPoolIdentity'
    Set-ItemProperty "IIS:\AppPools\$($pool.Name)" -Name enable32BitAppOnWin64 -Value $false
    Write-Ok "Pool '$($pool.Name)': runtime=$($pool.Runtime), pipeline=$($pool.Pipeline), identity=ApplicationPoolIdentity, 32bit=False."
}

# Deployment directories.
$dirs = @(
    'C:\inetpub\openwaf',
    'C:\inetpub\openwaf\framework',
    'C:\inetpub\openwaf\core'
)
foreach ($d in $dirs) {
    if (-not (Test-Path $d)) {
        New-Item -ItemType Directory -Path $d -Force | Out-Null
        Write-Ok "Created directory $d."
    } else {
        Write-Host "  [skip] Directory $d already exists."
    }
}

# Grant each pool identity read+execute on its directory.
# ApplicationPoolIdentity accounts are "IIS AppPools\<poolname>".
$poolDirMap = @{
    'OpenWAF-Framework' = 'C:\inetpub\openwaf\framework'
    'OpenWAF-Core'      = 'C:\inetpub\openwaf\core'
}
foreach ($poolName in $poolDirMap.Keys) {
    $dir = $poolDirMap[$poolName]
    $identity = "IIS AppPools\$poolName"
    $acl = Get-Acl -Path $dir
    $rule = New-Object System.Security.AccessControl.FileSystemAccessRule(
        $identity,
        [System.Security.AccessControl.FileSystemRights]::ReadAndExecute,
        [System.Security.AccessControl.ContainerInheritance]::ContainerInherit,
        [System.Security.AccessControl.PropagationFlags]::None,
        [System.Security.AccessControl.AccessControlType]::Allow
    )
    # Avoid duplicate ACEs on re-run.
    $existingRule = $acl.Access | Where-Object { $_.IdentityReference -eq $identity -and $_.FileSystemRights -band [System.Security.AccessControl.FileSystemRights]::ReadAndExecute }
    if ($null -eq $existingRule) {
        $acl.AddAccessRule($rule)
        Set-Acl -Path $dir -AclObject $acl
        Write-Ok "Granted ReadAndExecute on $dir to $identity."
    } else {
        Write-Host "  [skip] $identity already has access to $dir."
    }
}

# --- 5. Firewall --------------------------------------------------------------

Write-Step "Configuring firewall rules for HTTP/HTTPS from test network"

$subnet = '10.11.22.0/24'

# Remove any pre-existing broad IIS rules that would expose beyond the test subnet,
# then add scoped rules.
$broadRules = Get-NetFirewallRule -ErrorAction SilentlyContinue | Where-Object {
    $_.DisplayName -like '*World Wide Web Services*' -or $_.DisplayName -like '*IIS*'
}
foreach ($r in $broadRules) {
    # Only touch rules that are not already scoped to our subnet.
    $addrFilter = $r | Get-NetFirewallAddressFilter
    if ($addrFilter.RemoteAddress -contains 'Any' -or $addrFilter.RemoteAddress -contains 'LocalSubnet') {
        Write-Host "  [info] Disabling broad rule '$($r.DisplayName)' (was Any/LocalSubnet)."
        Set-NetFirewallRule -Name $r.Name -Enabled False
    }
}

$fwRules = @(
    @{ Name = 'OpenWAF HTTP (10.11.22.0/24)';  Port = 80;  Protocol = 'TCP' },
    @{ Name = 'OpenWAF HTTPS (10.11.22.0/24)'; Port = 443; Protocol = 'TCP' }
)
foreach ($fw in $fwRules) {
    $existing = Get-NetFirewallRule -DisplayName $fw.Name -ErrorAction SilentlyContinue
    if ($null -ne $existing) {
        Write-Host "  [skip] Firewall rule '$($fw.Name)' already exists."
        continue
    }
    New-NetFirewallRule -DisplayName $fw.Name `
        -Direction Inbound -Action Allow `
        -Protocol $fw.Protocol -LocalPort $fw.Port `
        -RemoteAddress $subnet `
        -Profile Domain,Private `
        -Description "OpenWAF integration test: allow $($fw.Port) from test network" | Out-Null
    Write-Ok "Created firewall rule '$($fw.Name)' for TCP $($fw.Port) from $subnet."
}

# --- 6. Diagnostics / logging -------------------------------------------------

Write-Step "Configuring IIS logging"

# Ensure W3C logging fields on Default Web Site.
$logFields = 'date time c-ip cs-username s-ip s-port cs-method cs-uri-stem cs-uri-query sc-status sc-substatus sc-win32-status cs(User-Agent) time-taken cs(Host)'
try {
    Set-WebConfigurationProperty -Filter 'system.applicationHost/sites/site[@name="Default Web Site"]/logFile' `
        -Name 'logExtFileFlags' -Value $logFields -ErrorAction Stop
    Write-Ok "W3C log fields configured on Default Web Site."
} catch {
    Write-Warn "Could not set log fields (may need IIS reset): $_"
}

# Ensure logging is enabled.
try {
    Set-WebConfigurationProperty -Filter 'system.applicationHost/sites/site[@name="Default Web Site"]/logFile' `
        -Name 'enabled' -Value $true -ErrorAction Stop
    Write-Ok "Logging enabled on Default Web Site."
} catch {
    Write-Warn "Could not enable logging: $_"
}

Write-Host "  IIS logs directory: C:\inetpub\logs\LogFiles"
Write-Host "  Windows event logs: Event Viewer > Windows Logs > System / Application"

# --- 7. Finalise --------------------------------------------------------------

Write-Step "Restarting IIS"
& iisreset /restart 2>&1 | Out-Null
Write-Ok "IIS restarted."

if (Test-RebootPending) {
    Write-Warn "System still reports reboot pending after configuration."
}

Write-Host ""
Write-Ok "Provisioning complete. Run Test-OpenWafTestServer.ps1 to verify."
exit 0