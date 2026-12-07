param(
    [string]$Timezone = "Asia/Kolkata",
    [string]$SidecarDir = (Join-Path $env:USERPROFILE ".gemini\config\sidecars\daily-job-hunt-digest")
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$RepoSlash = $RepoRoot -replace "\\", "/"
$TemplatePath = Join-Path $RepoRoot "automation\daily-job-hunt-digest.sidecar.template.json"

if (-not (Test-Path $TemplatePath)) {
    throw "Template not found: $TemplatePath"
}

$Raw = Get-Content $TemplatePath -Raw -Encoding UTF8
$Rendered = $Raw.Replace("__REPO_DIR__", $RepoSlash).Replace("__REPO_URI__", $RepoSlash).Replace("__TIMEZONE__", $Timezone)

New-Item -ItemType Directory -Path $SidecarDir -Force | Out-Null
$OutPath = Join-Path $SidecarDir "sidecar.json"
[System.IO.File]::WriteAllText($OutPath, $Rendered, [System.Text.UTF8Encoding]::new($false))

Write-Host "Installed Antigravity scheduled automation to: $OutPath"
Write-Host ""
Write-Host "Pre-flight checks:"
Write-Host (" - .env exists: " + (Test-Path (Join-Path $RepoRoot ".env")))
Write-Host (" - job_hunt/candidate_profile.md exists: " + (Test-Path (Join-Path $RepoRoot "job_hunt\candidate_profile.md")))
Write-Host (" - job_hunt/tracker.md exists: " + (Test-Path (Join-Path $RepoRoot "job_hunt\tracker.md")))
Write-Host ""
Write-Host "Next: Enable 'Daily Job Hunt Digest' in the Antigravity Automations Dashboard."
