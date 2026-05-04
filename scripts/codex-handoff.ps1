$ErrorActionPreference = "Stop"

$stateDir = ".codex/state"
New-Item -ItemType Directory -Force -Path $stateDir | Out-Null

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$out = Join-Path $stateDir "HANDOFF_$timestamp.md"

$branch = git branch --show-current 2>$null
if (-not $branch) {
    $branch = "unknown"
}

$dirty = git status --short 2>$null
$commits = git log --oneline -5 2>$null

$taskPath = Join-Path $stateDir "TASK_STATE.md"
$lastPath = Join-Path $stateDir "LAST_RUN.md"

$taskState = if (Test-Path $taskPath) { Get-Content $taskPath -TotalCount 80 } else { "Not recorded." }
$lastRun = if (Test-Path $lastPath) { Get-Content $lastPath -TotalCount 160 } else { "Not recorded." }

$content = @(
    "# Agent Handoff"
    ""
    "## Current objective"
    $taskState
    ""
    "## Repo state"
    ""
    "Branch: $branch"
    ""
    "Dirty files:"
    if ($dirty) { $dirty } else { "None" }
    ""
    "## Recent commits"
    if ($commits) { $commits } else { "None" }
    ""
    "## Last run"
    $lastRun
    ""
    "## Next safe step"
    "- Fill this before handing off."
    ""
    "## Stop conditions"
    "- Usage is low."
    "- Tests fail twice for unclear reasons."
    "- Product or architecture decision is needed."
    "- Unrelated dirty files affect the task."
)

$content | Set-Content -Path $out -Encoding UTF8
Write-Host "Wrote $out"
