param(
    [string]$TargetWorkspace = ""
)

$ErrorActionPreference = "Stop"
$KitRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "=== Antigravity WorkSpace Kit Installer ===" -ForegroundColor Cyan

# 1. Install Global Skills
$GlobalDest = Join-Path $HOME ".gemini\config\skills"
New-Item -ItemType Directory -Force -Path $GlobalDest | Out-Null

$GlobalSrc = Join-Path $KitRoot "global\skills"
if (Test-Path $GlobalSrc) {
    $skills = Get-ChildItem -Directory $GlobalSrc
    foreach ($s in $skills) {
        $destPath = Join-Path $GlobalDest $s.Name
        if (Test-Path $destPath) {
            $bakPath = "$destPath.bak"
            if (Test-Path $bakPath) { Remove-Item -Recurse -Force $bakPath }
            Rename-Item -Path $destPath -NewName "$($s.Name).bak"
        }
        Copy-Item -Recurse -Force $s.FullName $destPath
    }
    Write-Host "[OK] Installed $($skills.Count) global skills to $GlobalDest" -ForegroundColor Green
}

# 2. Install Workspace Rules & Skills (if TargetWorkspace is provided)
if ($TargetWorkspace -ne "") {
    if (-not (Test-Path $TargetWorkspace)) {
        New-Item -ItemType Directory -Force -Path $TargetWorkspace | Out-Null
    }
    $WsSrc = Join-Path $KitRoot "workspace"

    foreach ($ruleFile in @("AGENTS.md", "GEMINI.md")) {
        $srcFile = Join-Path $WsSrc $ruleFile
        if (Test-Path $srcFile) {
            $destFile = Join-Path $TargetWorkspace $ruleFile
            if (Test-Path $destFile) {
                Copy-Item -Force $destFile "$destFile.bak"
            }
            Copy-Item -Force $srcFile $destFile
        }
    }

    $constSrc = Join-Path $WsSrc ".specify\memory\constitution.md"
    if (Test-Path $constSrc) {
        $constDestDir = Join-Path $TargetWorkspace ".specify\memory"
        New-Item -ItemType Directory -Force -Path $constDestDir | Out-Null
        $constDest = Join-Path $constDestDir "constitution.md"
        if (Test-Path $constDest) { Copy-Item -Force $constDest "$constDest.bak" }
        Copy-Item -Force $constSrc $constDest
    }

    $wsSkillsSrc = Join-Path $WsSrc ".agents\skills"
    $wsSkillsDest = Join-Path $TargetWorkspace ".agents\skills"
    New-Item -ItemType Directory -Force -Path $wsSkillsDest | Out-Null
    $wsSkills = Get-ChildItem -Directory $wsSkillsSrc
    foreach ($s in $wsSkills) {
        $destPath = Join-Path $wsSkillsDest $s.Name
        if (Test-Path $destPath) {
            $bakPath = "$destPath.bak"
            if (Test-Path $bakPath) { Remove-Item -Recurse -Force $bakPath }
            Rename-Item -Path $destPath -NewName "$($s.Name).bak"
        }
        Copy-Item -Recurse -Force $s.FullName $destPath
    }
    Write-Host "[OK] Installed workspace rules & $($wsSkills.Count) workspace skills to $TargetWorkspace" -ForegroundColor Green
} else {
    Write-Host "[INFO] -TargetWorkspace not specified. Skipped workspace rules & skills." -ForegroundColor Yellow
}

# 3. Print Plugins & MCP Manifest
$ManifestPath = Join-Path $KitRoot "plugins_manifest.json"
if (Test-Path $ManifestPath) {
    $manifest = Get-Content $ManifestPath -Raw | ConvertFrom-Json
    Write-Host "`n=== Plugins to verify/install via Antigravity Marketplace ===" -ForegroundColor Cyan
    $manifest.plugins | ForEach-Object { Write-Host "  - $_" }
    Write-Host "`n=== MCP Servers to configure/sign in ===" -ForegroundColor Cyan
    $manifest.mcp_servers | ForEach-Object { Write-Host "  - $($_.name): $($_.note)" }
}

Write-Host "`nDone!" -ForegroundColor Green
