# Control sequence run by the scheduled, isolated session (SYSTEM, loopback only).
# Origin-only: no OpenWAF path and no Goat. Writes session-result.json into the run folder.
param([Parameter(Mandatory = $true)][string]$RunId)
$ErrorActionPreference = 'Stop'
$root = 'C:\owf-test'
$site = 'owf-synthetic-origin'
$base = 'http://127.0.0.1:18080/synthetic-origin.ashx'
$runDir = Join-Path $root "evidence\$RunId"
$receipts = Join-Path $root 'evidence\origin-record.jsonl'
New-Item -ItemType Directory -Force -Path $runDir | Out-Null
$steps = New-Object System.Collections.ArrayList

function Invoke-Origin([string]$Step, [string]$Op, [string]$Method, [string]$RequestId, [string]$Marker = '') {
    $headers = @{ 'X-Request-Id' = $RequestId }
    if ($Marker) { $headers['X-Owf-Marker'] = $Marker }
    $sent = (Get-Date).ToUniversalTime().ToString('o')
    try {
        $r = Invoke-WebRequest -UseBasicParsing -Uri "$base`?op=$Op&run_id=$RunId&rid=$RequestId" -Method $Method -Headers $headers -TimeoutSec 20
        $status = [int]$r.StatusCode; $body = $r.Content
    } catch {
        $resp = $_.Exception.Response
        if ($null -eq $resp) { throw }
        $status = [int]$resp.StatusCode
        $reader = New-Object System.IO.StreamReader($resp.GetResponseStream())
        $body = $reader.ReadToEnd()
    }
    $entry = [pscustomobject]@{ step = $Step; request_id = $RequestId; op = $Op; method = $Method; marker = [bool]$Marker; sent_utc = $sent; status = $status; body = $body }
    [void]$steps.Add($entry)
    return $entry
}

# Clock evidence: local clock, HTTP Date from the origin, and time service state.
$clock = [ordered]@{}
$clock.local_utc = (Get-Date).ToUniversalTime().ToString('o')
$clock.time_service = (w32tm /query /status | Out-String).Trim()
$clock.offset_sample = (w32tm /stripchart /computer:time.windows.com /samples:1 /dataonly | Out-String).Trim()
$clock | ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $runDir 'clock.json')

$s1 = Invoke-Origin 'control-state-before' 'state' 'GET' "$RunId-01"
$s2 = Invoke-Origin 'reset-1' 'reset' 'POST' "$RunId-02"
$s3 = Invoke-Origin 'marked-eat' 'eat' 'POST' "$RunId-03" 'synthetic-marker-001'
$s4 = Invoke-Origin 'state-after-marked' 'state' 'GET' "$RunId-04"
$s5 = Invoke-Origin 'reset-2' 'reset' 'POST' "$RunId-05"
$s6 = Invoke-Origin 'unmarked-eat' 'eat' 'POST' "$RunId-06"
$s7 = Invoke-Origin 'state-after-unmarked' 'state' 'GET' "$RunId-07"
$s8 = Invoke-Origin 'reset-final' 'reset' 'POST' "$RunId-08"

# Wait for the origin's own receipts (file written synchronously) and count them per request.
$receiptLines = @()
if (Test-Path $receipts) { $receiptLines = Get-Content $receipts | Where-Object { $_.Trim() } | ForEach-Object { $_ | ConvertFrom-Json } }
function Count-Receipts([string]$RequestId) { @($receiptLines | Where-Object { $_.request_id -eq $RequestId }).Count }

# IIS first-point records: poll the site log until every step has appeared (max 180 s), recording the delay.
Import-Module WebAdministration
$siteId = (Get-Website -Name $site).id
$logDir = Get-Item "C:\inetpub\logs\LogFiles\W3SVC$siteId"
$iisDelay = $null
$started = Get-Date
$allIds = @($s1, $s2, $s3, $s4, $s5, $s6, $s7, $s8) | ForEach-Object { $_.request_id }
$iisLines = @()
while (((Get-Date) - $started).TotalSeconds -lt 180) {
    $logFile = Get-ChildItem $logDir.FullName -Filter 'u_ex*.log' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    $iisLines = @(Get-Content $logFile.FullName | Where-Object { $_ -notlike '#*' })
    $missing = @($allIds | Where-Object { $id = $_; -not ($iisLines | Where-Object { $_ -like "*$id*" }) })
    if ($missing.Count -eq 0) { $iisDelay = [int]((Get-Date) - $started).TotalSeconds; break }
    Start-Sleep -Seconds 5
}
Copy-Item $logFile.FullName (Join-Path $runDir 'iis-w3c-log.txt') -Force

$assertions = New-Object System.Collections.ArrayList
function Assert-Check([string]$Name, [bool]$Ok, [string]$Detail) {
    [void]$assertions.Add([pscustomobject]@{ name = $Name; passed = $Ok; detail = $Detail })
}
Assert-Check 'control-state-readable' ($s1.status -eq 200) "status $($s1.status)"
Assert-Check 'marked-eat-accepted-once' ($s3.status -eq 200 -and (Count-Receipts $s3.request_id) -eq 1) "status $($s3.status), origin receipts $(Count-Receipts $s3.request_id)"
Assert-Check 'unmarked-eat-accepted-once' ($s6.status -eq 200 -and (Count-Receipts $s6.request_id) -eq 1) "status $($s6.status), origin receipts $(Count-Receipts $s6.request_id)"
Assert-Check 'state-eaten-after-marked' (($s4.body | ConvertFrom-Json).state -eq 'Eaten') "state $(($s4.body | ConvertFrom-Json).state)"
Assert-Check 'state-eaten-after-unmarked' (($s7.body | ConvertFrom-Json).state -eq 'Eaten') "state $(($s7.body | ConvertFrom-Json).state)"
Assert-Check 'reset-returns-alive' (($s8.body | ConvertFrom-Json).state -eq 'Alive') "state $(($s8.body | ConvertFrom-Json).state)"
Assert-Check 'iis-records-every-step' ($null -ne $iisDelay) "all step IDs in IIS log after $iisDelay s"

$result = [ordered]@{
    run_id = $RunId
    site = $site
    base = 'loopback origin (not Goat, not OpenWAF)'
    finished_utc = (Get-Date).ToUniversalTime().ToString('o')
    iis_log_delay_seconds = $iisDelay
    steps = $steps
    origin_receipts_for_run = @($receiptLines | Where-Object { $_.request_id -like "$RunId-*" })
    assertions = $assertions
    passed = (@($assertions | Where-Object { -not $_.passed }).Count -eq 0)
}
$result | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 (Join-Path $runDir 'session-result.json')
Copy-Item $receipts (Join-Path $runDir 'origin-record.jsonl') -Force
if ($result.passed) { exit 0 } else { exit 1 }
