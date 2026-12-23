<#
.SYNOPSIS
    Commit all changes and push them to GitHub in one step.

.DESCRIPTION
    Safe defaults for this repository:
      * creates the git repo on `main` if it does not exist yet;
      * refuses to stage .work/, build/, run/, .gradle/, libs/*.jar,
        docs/art/ai_chan_ref/, the extracted Iron's assets, __pycache__ and
        GITHUB_UPLOAD_GUIDE.md;
      * refuses files larger than 50 MB;
      * commits, then pushes to origin/main.

    First run, creating a private repository through GitHub CLI:
        .\push.ps1 -Repo yourname/irons-spells-addenda -CreateRepo

    Later runs once origin exists:
        .\push.ps1

    Check only (nothing is staged, committed or pushed):
        .\push.ps1 -DryRun

.PARAMETER Repo
    GitHub repository as owner/name, an HTTPS URL, or an SSH URL.
    Not needed after `origin` has been configured.

.PARAMETER Message
    Commit message. Defaults to "chore: update <date time>".

.PARAMETER Description
    Repository description used by -CreateRepo.

.PARAMETER CreateRepo
    Create the repository with GitHub CLI (`gh repo create`) before pushing.

.PARAMETER Public
    With -CreateRepo, create a public repository instead of a private one.

.PARAMETER SkipChecks
    Skip the forbidden-path and 50 MB checks.

.PARAMETER Force
    If origin/main has diverged, push with --force-with-lease (destructive:
    it replaces the remote branch with the local branch).

.PARAMETER DryRun
    Print what would happen and exit without changing anything.
#>
[CmdletBinding()]
param(
    [string]$Repo = "",
    [string]$Message = "",
    [string]$Description = "Iron's Spells: Addenda - an addon for Iron's Spells 'n Spellbooks on Minecraft 1.21.1 / NeoForge.",
    [switch]$CreateRepo,
    [switch]$Public,
    [switch]$SkipChecks,
    [switch]$Force,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

function Write-Step { param([string]$Text) Write-Host "==> $Text" -ForegroundColor Cyan }
function Write-Ok { param([string]$Text) Write-Host "[ok] $Text" -ForegroundColor Green }
function Fail { param([string]$Text) Write-Host "[x] $Text" -ForegroundColor Red; exit 1 }

function Resolve-RepoUrl {
    param([string]$Value)
    $v = $Value.Trim()
    if ($v -match '^(https?://|git@|ssh://)') { return $v }
    $v = $v -replace '\.git$', ''
    if ($v -match '^[\w.-]+/[\w.-]+$') { return "https://github.com/$v.git" }
    Fail "Invalid -Repo value '$Value'. Use owner/name or a full Git URL."
}

function Resolve-RepoSlug {
    param([string]$Value)
    $v = $Value.Trim()
    if ($v -match '^https?://github\.com/(.+?)(\.git)?/?$') { return $Matches[1] }
    if ($v -match '^git@github\.com:(.+?)(\.git)?$') { return $Matches[1] }
    $v = $v -replace '\.git$', ''
    if ($v -match '^[\w.-]+/[\w.-]+$') { return $v }
    return ""
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Fail "git not found. Install Git for Windows first."
}

if (-not $Message) {
    $Message = "chore: update $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
}

# ---------------------------------------------------------------- repository

if (-not (Test-Path -LiteralPath (Join-Path $PWD '.git'))) {
    Write-Step "Initializing git repository on branch main"
    git init -b main | Out-Null
    if ($LASTEXITCODE -ne 0) { Fail "git init failed." }
    git config core.autocrlf false
    git config core.quotepath false
}

$branch = (git branch --show-current).Trim()
if ($branch -ne 'main') {
    Write-Step "Switching branch to main"
    git branch -M main | Out-Null
    if ($LASTEXITCODE -ne 0) { Fail "Could not switch to branch 'main'." }
}

$userName = (git config user.name 2>$null)
$userEmail = (git config user.email 2>$null)
if (-not $userName -or -not $userEmail) {
    Fail @"
git user.name / user.email are not set. Run:
  git config user.name  "Your Name"
  git config user.email "you@example.com"
"@
}

# ------------------------------------------------------------------- changes

Write-Step "Collecting changes"
$dryLines = @(git add -A --dry-run 2>&1)
$addedPaths = @()
$removedPaths = @()

foreach ($line in $dryLines) {
    if ($line -match "^(add|remove) '(.*)'$") {
        if ($Matches[1] -eq 'add') { $addedPaths += $Matches[2] } else { $removedPaths += $Matches[2] }
    }
    elseif ($line -match '^(add|remove) "(.*)"$') {
        if ($Matches[1] -eq 'add') { $addedPaths += $Matches[2] } else { $removedPaths += $Matches[2] }
    }
}

if (-not $SkipChecks) {
    $bad = @()
    foreach ($p in $addedPaths) {
        if ($p -match '^\.work/' -or
            $p -match '^build/' -or
            $p -match '^run/' -or
            $p -match '^logs/' -or
            $p -match '^\.gradle/' -or
            $p -match '^libs/.+\.jar$' -or
            $p -match '^docs/art/ai_chan_ref/' -or
            $p -match '^docs/art/pure_white_witch_ref/' -or
            $p -match '^docs/irons_staff_models/(models|textures|preview)/' -or
            $p -match '__pycache__' -or
            $p -eq 'GITHUB_UPLOAD_GUIDE.md') {
            $bad += $p
        }
    }
    if ($bad.Count -gt 0) {
        Write-Host "These files must not be committed:" -ForegroundColor Red
        $bad | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }
        Fail "Aborting. Fix .gitignore (or pass -SkipChecks if this is intentional)."
    }

    $large = @()
    foreach ($p in $addedPaths) {
        if (Test-Path -LiteralPath $p) {
            $size = (Get-Item -LiteralPath $p).Length
            if ($size -gt 50MB) {
                $large += ("{0} ({1:N1} MB)" -f $p, ($size / 1MB))
            }
        }
    }
    if ($large.Count -gt 0) {
        Write-Host "These files are larger than 50 MB:" -ForegroundColor Red
        $large | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }
        Fail "Aborting. GitHub rejects files over 100 MB; keep large files out of git."
    }
}
else {
    Write-Host "[warn] checks skipped" -ForegroundColor Yellow
}

# -------------------------------------------------------------------- remote

$originExists = (@(git remote 2>$null) -contains 'origin')
$repoUrl = ""
$repoSlug = ""

if ($originExists) {
    $repoUrl = (git remote get-url origin).Trim()
    $repoSlug = Resolve-RepoSlug $repoUrl
    Write-Step "Using existing origin: $repoUrl"
    if ($Repo) {
        Write-Host "[info] -Repo ignored because origin already exists." -ForegroundColor Yellow
    }
}
elseif ($Repo) {
    $repoUrl = Resolve-RepoUrl $Repo
    $repoSlug = Resolve-RepoSlug $Repo
}
elseif (Get-Command gh -ErrorAction SilentlyContinue) {
    $login = (gh api user --jq .login 2>$null)
    if ($login) {
        $repoSlug = "$login/irons-spells-addenda"
        $repoUrl = "https://github.com/$repoSlug.git"
    }
}

if ($DryRun) {
    Write-Host ""
    Write-Host "Dry run summary"
    Write-Host "  changes : $($addedPaths.Count) added/modified, $($removedPaths.Count) removed"
    Write-Host "  remote  : $(if ($repoUrl) { $repoUrl } else { '<none - pass -Repo>' })"
    Write-Host "  commit  : $Message"
    if ($CreateRepo) {
        Write-Host "  create  : $repoSlug ($(if ($Public) { 'public' } else { 'private' }))"
    }
    Write-Host "Nothing was staged, committed or pushed."
    exit 0
}

if (-not $originExists -and -not $repoUrl) {
    Fail "No origin remote and no -Repo given. Run: .\push.ps1 -Repo yourname/irons-spells-addenda -CreateRepo"
}

# ------------------------------------------------------------------- commit

Write-Step "Staging changes"
git add -A
if ($LASTEXITCODE -ne 0) { Fail "git add failed." }

$staged = @(git diff --cached --name-only)
if ($staged.Count -gt 0) {
    Write-Step "Committing $($staged.Count) file(s)"
    git commit -m $Message
    if ($LASTEXITCODE -ne 0) { Fail "git commit failed." }
    Write-Ok "Committed: $Message"
}
else {
    Write-Host "No changes to commit." -ForegroundColor Yellow
}

git rev-parse --verify HEAD 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) { Fail "There are no commits to push." }

# ---------------------------------------------------------- create / remote

if (-not $originExists) {
    if ($CreateRepo) {
        if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
            Fail "-CreateRepo needs GitHub CLI (gh). Install it and run 'gh auth login' first."
        }
        if (-not $repoSlug) {
            Fail "-CreateRepo needs -Repo owner/name (or an authenticated gh login)."
        }
        $visibility = if ($Public) { '--public' } else { '--private' }
        Write-Step "Creating GitHub repository $repoSlug ($($visibility.Trim('-')))"
        gh repo create $repoSlug $visibility --description $Description --source . --remote origin
        if ($LASTEXITCODE -ne 0) { Fail "gh repo create failed. Does the repository already exist?" }
        $repoUrl = (git remote get-url origin).Trim()
        Write-Ok "Created: $repoUrl"
    }
    else {
        Write-Step "Adding origin: $repoUrl"
        git remote add origin $repoUrl
        if ($LASTEXITCODE -ne 0) { Fail "git remote add failed." }
    }
}

# --------------------------------------------------------------------- push

if ($originExists) {
    Write-Step "Checking origin/main"
    git fetch --quiet origin main 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[warn] Could not fetch origin/main. If the push is rejected, run: git merge origin/main" -ForegroundColor Yellow
    }
    else {
        git rev-parse --verify origin/main 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) {
            git merge-base --is-ancestor origin/main HEAD 2>$null
            if ($LASTEXITCODE -ne 0) {
                $behind = (git rev-list --count HEAD..origin/main).Trim()
                $ahead = (git rev-list --count origin/main..HEAD).Trim()
                if (-not $Force) {
                    Fail "origin/main has $behind newer commit(s); local has $ahead commit(s) not on origin.`nRun: git merge origin/main`nResolve conflicts, then run this script again. Use -Force only if you intend to replace the remote branch."
                }
                Write-Host "[warn] origin/main diverged; pushing with --force-with-lease (-Force)." -ForegroundColor Yellow
            }
        }
    }
}

Write-Step "Pushing to origin/main"
if ($Force) {
    git push --force-with-lease -u origin main
}
else {
    git push -u origin main
}
if ($LASTEXITCODE -ne 0) {
    Fail "git push failed. Check the repository URL and your GitHub credentials. If the repository does not exist yet, re-run with -CreateRepo."
}
Write-Ok "Pushed to $repoUrl"

# ------------------------------------------------------------------ summary

$tracked = @(git ls-files).Count
$head = (git log -1 --format='%h %s').Trim()
Write-Host ""
Write-Host "Repository : $repoUrl"
Write-Host "Branch     : main"
Write-Host "Tracked    : $tracked files"
Write-Host "Commit     : $head"
