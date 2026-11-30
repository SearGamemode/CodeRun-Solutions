
$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$main = Join-Path $root "main.py"
$inputsDir = Join-Path $root "inputs"
$answersDir = Join-Path $root "answers"

$testFiles = @(Get-ChildItem $inputsDir -Filter "test_*.txt" -File | Sort-Object Name)

if ($testFiles.Count -eq 0) {
    Write-Host "Tests not found" -ForegroundColor Red
    exit 1
}

$passed = 0
$failed = 0

foreach ($file in $testFiles) {
    $answerPath = Join-Path $answersDir $file.Name

    Write-Host "Testing $($file.Name)..." -NoNewline

    if (!(Test-Path $answerPath)) {
        Write-Host " FAIL: answer file not found" -ForegroundColor Red
        $failed++
        continue
    }

    $output = @(Get-Content -LiteralPath $file.FullName | & python $main)
    $exitCode = $LASTEXITCODE

    if ($exitCode -ne 0) {
        Write-Host " FAIL: program exited with code $exitCode" -ForegroundColor Red
        $failed++
        continue
    }

    $actual = ($output -join "`n").TrimEnd("`n")
    $expected = [System.IO.File]::ReadAllText($answerPath) -replace "`r`n", "`n"
    $expected = $expected.TrimEnd("`n")

    if ($actual -ceq $expected) {
        Write-Host " PASS" -ForegroundColor Green
        $passed++
    }
    else {
        Write-Host " FAIL" -ForegroundColor Red
        Write-Host "--- Expected ---"
        Write-Host $expected
        Write-Host "--- Actual ---"
        Write-Host $actual
        $failed++
    }
}

Write-Host "`n========================"
Write-Host "Passed: $passed" -ForegroundColor Green
Write-Host "Failed: $failed" -ForegroundColor Red
Write-Host "Total:  $($passed + $failed)"
Write-Host "========================"

if ($failed -gt 0) {
    exit 1
}
