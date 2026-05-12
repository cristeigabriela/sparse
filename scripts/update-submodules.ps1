<#
.SYNOPSIS
  Update every submodule to the latest commit on its tracked branch.

.DESCRIPTION
  Runs 'git submodule update --remote' for each registered submodule, then
  prints a short summary of what moved (old SHA to new SHA, with commit-count
  diff). Does NOT commit the resulting submodule pointer bumps -- review with
  'git diff' and commit yourself.

.PARAMETER Submodule
  Optional: name of a single submodule to update. Omit to update all.

.EXAMPLE
  ./scripts/update-submodules.ps1

.EXAMPLE
  ./scripts/update-submodules.ps1 -Submodule windows-driver-docs-ddi
#>
[CmdletBinding()]
param(
    [string]$Submodule
)

$ErrorActionPreference = "Stop"
$repoRoot = (& git rev-parse --show-toplevel).Trim()
Set-Location $repoRoot

$paths = & git config --file .gitmodules --get-regexp 'submodule\..*\.path' |
    ForEach-Object { ($_ -split ' ', 2)[1] }

if ($Submodule) {
    $paths = $paths | Where-Object { $_ -eq $Submodule }
    if (-not $paths) {
        Write-Error "No submodule named '$Submodule' (check .gitmodules)"
        exit 1
    }
}

$results = @()
foreach ($p in $paths) {
    $branch = & git config --file .gitmodules --get "submodule.$p.branch"
    if (-not $branch) { $branch = '(default)' }

    $before = (& git -C $p rev-parse HEAD).Trim()
    Write-Host ("[{0}] tracking {1} -- current: {2}" -f $p, $branch, $before) -ForegroundColor Cyan

    & git submodule update --remote $p
    if ($LASTEXITCODE -ne 0) {
        Write-Warning ("[{0}] update failed (exit {1})" -f $p, $LASTEXITCODE)
        continue
    }

    $after = (& git -C $p rev-parse HEAD).Trim()
    if ($before -eq $after) {
        Write-Host ("[{0}] no change" -f $p) -ForegroundColor DarkGray
    } else {
        $count = (& git -C $p rev-list "$before..$after" --count).Trim()
        Write-Host ("[{0}] {1} -> {2} ({3} new commits)" -f $p, $before, $after, $count) -ForegroundColor Green
        $log = & git -C $p log --oneline "$before..$after"
        foreach ($line in $log) { Write-Host ("    {0}" -f $line) }
    }

    $results += [pscustomobject]@{
        Path    = $p
        Branch  = $branch
        Before  = $before.Substring(0, 10)
        After   = $after.Substring(0, 10)
        Changed = ($before -ne $after)
    }
}

Write-Host ""
Write-Host "Summary:"
$results | Format-Table -AutoSize

if ($results | Where-Object { $_.Changed }) {
    Write-Host ""
    Write-Host "Review changes with: git diff --submodule=log" -ForegroundColor Yellow
    Write-Host "Commit pointer bumps with: git add SUBMODULE_PATH ; git commit" -ForegroundColor Yellow
}
