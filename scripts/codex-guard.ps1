$ErrorActionPreference = "Stop"

$stateDir = ".codex/state"
$task = Join-Path $stateDir "TASK_STATE.md"
$last = Join-Path $stateDir "LAST_RUN.md"
$decisions = Join-Path $stateDir "DECISIONS.md"

New-Item -ItemType Directory -Force -Path $stateDir | Out-Null
foreach ($path in @($task, $last, $decisions)) {
    if (-not (Test-Path $path)) {
        New-Item -ItemType File -Force -Path $path | Out-Null
    }
}

Write-Host "== Codex Guard =="
Write-Host ""

Write-Host "## Git state"
git status --short
Write-Host ""

Write-Host "## Current task"
if ((Get-Item $task).Length -gt 0) {
    Get-Content $task -TotalCount 120
} else {
    Write-Host "No TASK_STATE.md content yet."
}
Write-Host ""

Write-Host "## Last run"
if ((Get-Item $last).Length -gt 0) {
    Get-Content $last -TotalCount 120
} else {
    Write-Host "No LAST_RUN.md content yet."
}
Write-Host ""

Write-Host "## Suggested Codex opening prompt"
@"
Read AGENTS.md, CLAUDE.md, and .codex/state/TASK_STATE.md.
Run git status --short.
Do not edit yet.
Give me:
1. current objective
2. smallest safe next step
3. files likely involved
4. tests/checks to run
5. stop conditions

Proceed autonomously when the task is clear, bounded, and testable.
"@
