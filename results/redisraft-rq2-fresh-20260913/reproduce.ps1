param(
    [Parameter(Mandatory=$true)][string]$OutputRoot,
    [string]$Python = 'C:/Users/Alexandra/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Set-Location -LiteralPath $projectRoot
if (Test-Path -LiteralPath $OutputRoot) { throw 'Choose a new output directory; previous results are immutable.' }
New-Item -ItemType Directory -Path $OutputRoot | Out-Null
$env:PYTHONPATH = Join-Path $projectRoot '.venv/Lib/site-packages'
$env:GIT_CONFIG_COUNT = '1'
$env:GIT_CONFIG_KEY_0 = 'safe.directory'
$env:GIT_CONFIG_VALUE_0 = $projectRoot.Replace('\','/')
foreach ($file in @('run_capture.py','analyze.py','audit_inputs.py','build_tables.py','verify_scores.py')) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $file) -Destination (Join-Path $OutputRoot $file)
}
# OutputRoot must be an immediate child of results/ so the scripts resolve the repository.
if ((Split-Path (Resolve-Path $OutputRoot).Path -Parent) -ne (Join-Path $projectRoot 'results')) {
    throw 'OutputRoot must be results/<new-run-name>.'
}
foreach ($day in @('08','10')) {
    if ($day -eq '08') {
        $data = 'redisraft/receiver-logging-run-20260908/full-25000'
        $labels = 'results/redisraft-receiver-labels-v2.3-20260912/scenarios.jsonl'
    } else {
        $data = 'redisraft/full-25000-20260910'
        $labels = 'results/redisraft-new-campaign-20260911/labels-v2.3/scenarios.jsonl'
    }
    foreach ($method in @('isolation','pred')) {
        $destination = Join-Path $OutputRoot "sep$day-$method"
        $runArgs = @('-B', (Join-Path $OutputRoot 'run_capture.py'), '--data-dir', "$data/run",
                     '--labels', $labels, '--out', $destination, '--workers', '3')
        if ($method -eq 'isolation') {
            $runArgs += @('--receiver','--receipt-validation',"$data/validation.json")
        } else {
            $runArgs += @('--baseline','--pred-manifest','C:/modelfuzz_artifact/predicate_instrumentation/predicates.json')
        }
        & $Python @runArgs > "$destination.stdout.log" 2> "$destination.stderr.log"
        if ($LASTEXITCODE -ne 0) { throw "Run failed: $destination" }
    }
}
& $Python -B (Join-Path $OutputRoot 'analyze.py') --out (Join-Path $OutputRoot 'analysis')
if ($LASTEXITCODE -ne 0) { throw 'Analysis failed.' }
& $Python -B (Join-Path $OutputRoot 'audit_inputs.py')
if ($LASTEXITCODE -ne 0) { throw 'Input audit failed.' }
& $Python -B (Join-Path $OutputRoot 'build_tables.py')
if ($LASTEXITCODE -ne 0) { throw 'Table generation failed.' }
& $Python -B (Join-Path $OutputRoot 'verify_scores.py')
if ($LASTEXITCODE -ne 0) { throw 'Native score comparison failed.' }
