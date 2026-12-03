# Motion-Skill Portable Windows Installer
# Usage:
#   .\install.ps1                  -> Syncs all 65 Motion & VFX skills + global rules + checks tooling
#   .\install.ps1 -InstallTools    -> ALSO clones & installs upstream GitHub repos (rea-video, moodreel, open-design, claude-animation-skills), hyperframes, and zero-popup Chrome!

param(
    [switch]$InstallTools
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

$GeminiSkills = Join-Path $env:USERPROFILE ".gemini\config\skills"
$ClaudeSkills = Join-Path $env:USERPROFILE ".claude\skills"
$GeminiRules  = Join-Path $env:USERPROFILE ".gemini\config\rules"
$GeminiMd     = Join-Path $env:USERPROFILE ".gemini\GEMINI.md"

New-Item -ItemType Directory -Force -Path $GeminiSkills, $ClaudeSkills, $GeminiRules | Out-Null

Write-Host "=== 1. Syncing Motion & VFX Skills to .gemini & .claude ===" -ForegroundColor Cyan
$skillDirs = Get-ChildItem (Join-Path $RepoRoot "skills") -Directory
$count = 0
foreach ($dir in $skillDirs) {
    $dstG = Join-Path $GeminiSkills $dir.Name
    $dstC = Join-Path $ClaudeSkills $dir.Name
    if (Test-Path $dstG) { Remove-Item $dstG -Recurse -Force }
    if (Test-Path $dstC) { Remove-Item $dstC -Recurse -Force }
    Copy-Item $dir.FullName $dstG -Recurse -Force
    Copy-Item $dir.FullName $dstC -Recurse -Force
    $count++
}
Write-Host "Synced $count skills to BOTH $GeminiSkills and $ClaudeSkills" -ForegroundColor Green

Write-Host "=== 2. Syncing Global Rules ===" -ForegroundColor Cyan
Get-ChildItem (Join-Path $RepoRoot "rules") -Filter "*.md" | Where-Object { $_.Name -ne "GEMINI_MOTION_RULES.md" } | ForEach-Object {
    Copy-Item $_.FullName (Join-Path $GeminiRules $_.Name) -Force
    Write-Host "  Installed rule: $($_.Name)"
}

$motionRulesSrc = Join-Path $RepoRoot "rules\GEMINI_MOTION_RULES.md"
if (Test-Path $motionRulesSrc) {
    $rulesText = Get-Content $motionRulesSrc -Raw
    if (-not (Test-Path $GeminiMd)) {
        Set-Content -Path $GeminiMd -Value $rulesText -Encoding UTF8
        Write-Host "  Created $GeminiMd with Motion Production Rules."
    } elseif (-not ((Get-Content $GeminiMd -Raw) -match "Mandatory `rea-video`")) {
        Add-Content -Path $GeminiMd -Value "`n`n$rulesText" -Encoding UTF8
        Write-Host "  Appended Motion Production Rules to $GeminiMd."
    } else {
        Write-Host "  Motion Production Rules already present in $GeminiMd."
    }
}

if ($InstallTools) {
    Write-Host "`n=== 3. Installing Upstream GitHub Repos & Core CLIs (-InstallTools) ===" -ForegroundColor Cyan
    $agentRepos = Join-Path $env:USERPROFILE ".agent_repos"
    New-Item -ItemType Directory -Force -Path $agentRepos | Out-Null

    $repos = @(
        @{ Url="https://github.com/JuneYaooo/rea-video.git"; Dest=(Join-Path $env:USERPROFILE ".rea-video") },
        @{ Url="https://github.com/gnipbao/moodreel.git"; Dest=(Join-Path $env:USERPROFILE ".moodreel") },
        @{ Url="https://github.com/nexu-io/open-design.git"; Dest=(Join-Path $agentRepos "open-design") },
        @{ Url="https://github.com/artemnovitckii/claude-animation-skills.git"; Dest=(Join-Path $agentRepos "claude-animation-skills") }
    )
    foreach ($r in $repos) {
        if (-not (Test-Path $r.Dest)) {
            Write-Host "  Cloning $($r.Url) -> $($r.Dest)"
            git clone $r.Url $r.Dest
        } else {
            Write-Host "  [OK] Already cloned: $($r.Dest)" -ForegroundColor Green
        }
    }

    if (Get-Command npm -ErrorAction SilentlyContinue) {
        Write-Host "  Installing global hyperframes + pnpm + Zero-Popup GUI Chrome..."
        npm install -g hyperframes pnpm
        npx @puppeteer/browsers install chrome@stable
    } else {
        Write-Host "  [WARN] npm not found. Install Node.js LTS first: winget install OpenJS.NodeJS.LTS" -ForegroundColor Yellow
    }

    if (Get-Command python -ErrorAction SilentlyContinue) {
        Write-Host "  Setting up Python virtual environments for rea-video & moodreel..."
        $reaVenv = Join-Path $env:USERPROFILE ".rea-video\.venv"
        if (-not (Test-Path $reaVenv)) {
            python -m venv $reaVenv
            & "$reaVenv\Scripts\pip.exe" install -e (Join-Path $env:USERPROFILE ".rea-video") opencv-python pillow numpy
        }
        $mrVenv = Join-Path $env:USERPROFILE ".moodreel\.venv"
        if (-not (Test-Path $mrVenv)) {
            python -m venv $mrVenv
            & "$mrVenv\Scripts\pip.exe" install -e (Join-Path $env:USERPROFILE ".moodreel")
        }
    } else {
        Write-Host "  [WARN] python not found. Install Python 3.12 first: winget install Python.Python.3.12" -ForegroundColor Yellow
    }
}

Write-Host "`n=== 4. Local Tooling Status Check ===" -ForegroundColor Cyan
$tools = @(
    @{ Name="git"; Hint="winget install Git.Git" },
    @{ Name="ffmpeg"; Hint="winget install Gyan.FFmpeg" },
    @{ Name="node"; Hint="winget install OpenJS.NodeJS.LTS" },
    @{ Name="python"; Hint="winget install Python.Python.3.12" }
)
foreach ($t in $tools) {
    if (Get-Command $t.Name -ErrorAction SilentlyContinue) {
        Write-Host "  [OK] $($t.Name)" -ForegroundColor Green
    } else {
        Write-Host "  [MISSING] $($t.Name) -> $($t.Hint)" -ForegroundColor Yellow
    }
}

$checks = @(
    @{ Label="rea-video (JuneYaooo/rea-video)"; Path=(Join-Path $env:USERPROFILE ".rea-video\.venv\Scripts\rea-video.exe") },
    @{ Label="moodreel (gnipbao/moodreel)"; Path=(Join-Path $env:USERPROFILE ".moodreel\.venv\Scripts\moodreel.exe") },
    @{ Label="open-design (nexu-io/open-design)"; Path=(Join-Path $env:USERPROFILE ".agent_repos\open-design") },
    @{ Label="Storytold Craft Suite (.storytold/bin)"; Path=(Join-Path $env:USERPROFILE ".storytold\bin") }
)
foreach ($c in $checks) {
    if (Test-Path $c.Path) {
        Write-Host "  [OK] $($c.Label)" -ForegroundColor Green
    } else {
        Write-Host "  [NOT INSTALLED] $($c.Label) -> see TOOLS_MANIFEST.md or run .\install.ps1 -InstallTools" -ForegroundColor Yellow
    }
}

$chromeGui = Get-ChildItem (Join-Path $env:USERPROFILE ".cache\puppeteer\chrome") -Recurse -Filter "chrome.exe" -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
if ($chromeGui) {
    Write-Host "  [OK] Zero-Popup GUI Chrome: $chromeGui" -ForegroundColor Green
} else {
    Write-Host "  [TIP] Run 'npx @puppeteer/browsers install chrome@stable' for zero-popup Windows headless renders." -ForegroundColor Yellow
}

Write-Host "`nDONE! All $count Motion & VFX skills are installed and ready. See TOOLS_MANIFEST.md & BOOTSTRAP_PROMPT.md for full details." -ForegroundColor Cyan
