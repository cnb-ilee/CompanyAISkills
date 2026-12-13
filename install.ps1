<#
.SYNOPSIS
    Links all skills in ./skills/ to both ~/.agents/skills (Antigravity / cross-agent)
    and ~/.claude/skills (Claude Code) using directory junctions.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$RepoRoot = $PSScriptRoot
$SkillsSource = Join-Path $RepoRoot "skills"

$Targets = @(
    (Join-Path $env:USERPROFILE ".agents\skills"),
    (Join-Path $env:USERPROFILE ".claude\skills")
)

foreach ($TargetBase in $Targets) {
    if (-not (Test-Path $TargetBase)) {
        New-Item -ItemType Directory -Path $TargetBase -Force | Out-Null
    }
}

$SkillDirs = Get-ChildItem -Path $SkillsSource -Directory
foreach ($Skill in $SkillDirs) {
    foreach ($TargetBase in $Targets) {
        $LinkPath = Join-Path $TargetBase $Skill.Name
        if (Test-Path $LinkPath) {
            $Item = Get-Item $LinkPath -Force
            if ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
                $Item.Delete()
            } else {
                Write-Warning "Skipping '$LinkPath' (non-junction directory already exists). Remove or back it up manually if you want to link it."
                continue
            }
        }
        New-Item -ItemType Junction -Path $LinkPath -Target $Skill.FullName | Out-Null
        Write-Host "Linked $($Skill.Name) -> $LinkPath"
    }
}
