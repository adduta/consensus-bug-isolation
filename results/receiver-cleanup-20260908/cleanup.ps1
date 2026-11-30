param([switch]$Delete)
$ErrorActionPreference = 'Stop'
$runRoot = 'C:\thesis\consensus-bug-isolation\redisraft\receiver-logging-run-20260908\full-25000'
$loggerIds = @(317,318,319,1179,1475,2035,2235,2239,2303,2493,2497,2511,2524,2525,2578,2788,3124,3191,3593,3605,4243,4406,4418,4648,4855,5234,5249,5455,5593,6107,6272,6359,6390,6430,6564,7079,7252,7255,7256,7335,7970,8344,8345,8554,8555,8692,8705,8716,8763,8764,9786,9972,9984,10266,10384,10410,10646,10681,11396,11431,11709,11951,12100,12101,12327,12329,12542,12757,13439,13929,14007,14116,14263,14481,15006,15616,15677,15877,15879,15885,15889,15910,15976,15979,16226,16434,16502,16705,16847,16910,16975,16979,17020,17083,17084,17087,17212,17225,17250,17266,17268,17274,17473,17590,17682,17734,17796,18289,18332,19233,19397,19515,19733,19822,20182,20233,20292,20545,20919,20920,21036,21120,21916,21990,22138,22281,22425,22589,23150,23216,23427,23475,23494,23567,23697,24107,24189,24326,24523)
$startupIds = @(320,322,324,330,345,347,349,1062,1072,1205,1206,1479,1759,3822,4859,4885,5898,5952,6980,6981,7918,7971,7972,8484,8834,9657,9797,11094,11731,14169,14170,15229,15817,16238,16239,17296,18008,18165,18304,18305,18993,19340,20235,20376,20377,20889,21013,21439,21530,21727,22811,23497,23633)
$excluded = @($loggerIds + $startupIds | Sort-Object -Unique)
if ($loggerIds.Count -ne 139 -or $startupIds.Count -ne 53 -or $excluded.Count -ne 192) { throw 'Invalid exclusion inventory' }
$summary = Get-Content -LiteralPath "$runRoot\validation-summary.json" -Raw | ConvertFrom-Json
if (@(Compare-Object ($loggerIds | Sort-Object) ($summary.measurement_failures.iteration | Sort-Object)).Count) { throw 'Logger exclusion mismatch' }
$resolvedRoot = (Resolve-Path -LiteralPath $runRoot).Path
if ($resolvedRoot -ne $runRoot) { throw 'Unexpected root' }
foreach ($ancestor in @($runRoot, "$runRoot\run", "$runRoot\run\0", "$runRoot\run\tlc_traces")) {
    if ((Get-Item -LiteralPath $ancestor).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Linked root: $ancestor" }
}
$targets = @()
foreach ($scenarioId in $excluded) {
    $statusPath = "$runRoot\run\0\tlc_$scenarioId.status.json"
    $status = Get-Content -LiteralPath $statusPath -Raw | ConvertFrom-Json
    if ($status.iter -ne $scenarioId) { throw "Status identity mismatch: $scenarioId" }
    if ($startupIds -contains $scenarioId -and ($status.success -ne $false -or $status.error -notmatch 'failed to (initialize|join cluster)')) { throw "Startup classification mismatch: $scenarioId" }
    foreach ($suffix in @('status.json','messages.json','log','receipts')) {
        $candidate = "$runRoot\run\0\tlc_$scenarioId.$suffix"
        if (Test-Path -LiteralPath $candidate) { $targets += Get-Item -LiteralPath $candidate }
    }
    $tracePath = "$runRoot\run\tlc_traces\tlc_$scenarioId.json"
    if (Test-Path -LiteralPath $tracePath) { $targets += Get-Item -LiteralPath $tracePath }
}
foreach ($target in $targets) {
    $resolved = (Resolve-Path -LiteralPath $target.FullName).Path
    if (-not $resolved.StartsWith($runRoot + '\', [StringComparison]::OrdinalIgnoreCase)) { throw "Outside run: $resolved" }
    if ($target.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Linked target: $resolved" }
    if ($target.PSIsContainer) {
        if (@(Get-ChildItem -LiteralPath $resolved -Recurse -Force | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint }).Count) { throw "Linked descendant: $resolved" }
    }
}
$protectedPaths = @('config.json','validation.json','validation-summary.json','tlc.log','run\_run.log')
$protectedHashes = @{}
foreach ($relative in $protectedPaths) {
    if (Test-Path -LiteralPath "$runRoot\$relative") { $protectedHashes[$relative] = (Get-FileHash -LiteralPath "$runRoot\$relative").Hash }
}
$beforeStatuses = @(Get-ChildItem -LiteralPath "$runRoot\run\0" -Filter '*.status.json').Count
[pscustomobject]@{ mode = $(if ($Delete) {'delete'} else {'dry-run'}); excluded = $excluded.Count; targets = $targets.Count; directories = @($targets | Where-Object PSIsContainer).Count; statuses_before = $beforeStatuses } | ConvertTo-Json
if (-not $Delete) { exit 0 }
foreach ($target in $targets) { Remove-Item -LiteralPath $target.FullName -Recurse -Force }
foreach ($target in $targets) { if (Test-Path -LiteralPath $target.FullName) { throw "Deletion failed: $($target.FullName)" } }
$remaining = @(Get-ChildItem -LiteralPath "$runRoot\run\0" -Filter '*.status.json')
if ($remaining.Count -ne 24808) { throw "Unexpected remaining count: $($remaining.Count)" }
foreach ($item in $remaining) {
    if ($item.Name -notmatch '^tlc_(\d+)\.status\.json$' -or $excluded -contains [int]$Matches[1]) { throw "Unexpected survivor: $($item.Name)" }
}
foreach ($relative in $protectedHashes.Keys) {
    if ((Get-FileHash -LiteralPath "$runRoot\$relative").Hash -ne $protectedHashes[$relative]) { throw "Protected report changed: $relative" }
}
'Verified: targets absent, 24808 scenario statuses remain, run-level report hashes unchanged.'
