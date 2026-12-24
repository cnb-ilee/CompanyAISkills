<#
.SYNOPSIS
    Show a menu tree JSON in the MenuVisualizer desktop app, live.

.DESCRIPTION
    Writes the JSON's full path into <MenuVisualizer folder>\live\current_menu.txt and
    starts MenuVisualizer.exe --live if it is not already running that way. MenuVisualizer
    then reloads the menu by itself every time the JSON file is saved, so run this once per
    menu and keep editing the same file. Running it again with another JSON switches the
    open app to that file.

    The window opens at MenuVisualizer's own default size and position; this script never
    moves or resizes any window, and never closes a MenuVisualizer the user opened.

    The last line of output is always "RESULT: <code> <plain-language explanation>".
    Exit codes:
      0  showing (started now, or an open live-mode app switched to this file)
      3  MenuVisualizer.exe not found
      4  this MenuVisualizer.exe is too old for live mode (it exited right away)
      5  MenuVisualizer is open in normal mode; the user must close it first
      1  anything else (missing JSON, no window after 45 seconds, ...)

.PARAMETER Path
    The menu tree JSON to show.

.PARAMETER Exe
    MenuVisualizer.exe to use. Defaults to $env:MENU_VISUALIZER_EXE, then
    %USERPROFILE%\Downloads\MenuVisualizerEXE\MenuVisualizer.exe.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File open-in-visualizer.ps1 -Path .\sakura_menu.json
#>
param(
    [Parameter(Mandatory = $true)][string]$Path,
    [string]$Exe
)

$ErrorActionPreference = 'Stop'

function Exit-With([int]$Code, [string]$Message) {
    Write-Host "RESULT: $Code $Message"
    exit $Code
}

$candidates = @($Exe, $env:MENU_VISUALIZER_EXE,
    (Join-Path $env:USERPROFILE 'Downloads\MenuVisualizerEXE\MenuVisualizer.exe')) | Where-Object { $_ }
$found = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $found) {
    Exit-With 3 ("MenuVisualizer.exe was not found (looked in: $($candidates -join '; ')). " +
        "If it is installed somewhere else, set the MENU_VISUALIZER_EXE environment variable to its full path.")
}
$Exe = (Resolve-Path -LiteralPath $found).Path

if (-not (Test-Path -LiteralPath $Path)) { Exit-With 1 "Menu JSON not found: $Path" }
$jsonPath = (Resolve-Path -LiteralPath $Path).Path

# Catch broken JSON here too, so the error also shows in the chat.
try { Get-Content -LiteralPath $jsonPath -Raw -Encoding UTF8 | ConvertFrom-Json | Out-Null }
catch { Write-Warning "The JSON does not parse yet: $($_.Exception.Message)" }

# 1. Point MenuVisualizer at the file (an open live-mode app picks this up within ~2 seconds).
$liveDir = Join-Path (Split-Path $Exe -Parent) 'live'
New-Item -ItemType Directory -Force -Path $liveDir | Out-Null
[System.IO.File]::WriteAllText((Join-Path $liveDir 'current_menu.txt'), $jsonPath, (New-Object System.Text.UTF8Encoding($false)))

# 2. Already open? Switch it, or leave the user's own window alone.
$running = @(Get-CimInstance Win32_Process -Filter "Name = 'MenuVisualizer.exe'" -ErrorAction SilentlyContinue)
if ($running | Where-Object { $_.CommandLine -match '--live' }) {
    Exit-With 0 "MenuVisualizer was already open in live mode and now shows $jsonPath. It reloads each time the file is saved."
}
if ($running.Count -gt 0) {
    Exit-With 5 ("MenuVisualizer is open in normal mode, which cannot follow file changes. " +
        "Ask the user to close it (saving anything they need first), then run this again.")
}

# 3. Start it in live mode, detached from the caller's job object so AI-agent shells
#    exiting after this script do not kill the MenuVisualizer window.
$workDir = Split-Path $Exe -Parent
$cmdLine = "`"$Exe`" --live"
$launchedPid = $null
$proc = $null
try {
    $wmi = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
        CommandLine      = $cmdLine
        CurrentDirectory = $workDir
    }
    if ($wmi.ReturnValue -eq 0 -and $wmi.ProcessId) {
        $launchedPid = [int]$wmi.ProcessId
    }
} catch { }

if (-not $launchedPid) {
    $proc = Start-Process -FilePath $Exe -ArgumentList '--live' -WorkingDirectory $workDir -PassThru
    $launchedPid = $proc.Id
}

# Wait for the window (the one-file .exe unpacks itself first). A version without live mode
# rejects --live and exits at once, so an early exit with no window means "too old".
$deadline = (Get-Date).AddSeconds(45)
$up = $null
while (-not $up -and (Get-Date) -lt $deadline) {
    Start-Sleep -Milliseconds 500
    $mvProcs = @(Get-Process -Name MenuVisualizer -ErrorAction SilentlyContinue)
    $up = $mvProcs | Where-Object { $_.MainWindowTitle -like 'POS Menu Visualizer*' }
    if (-not $up -and $mvProcs.Count -eq 0) {
        $exitInfo = if ($proc -and $proc.HasExited) { " (exit code $($proc.ExitCode))" } else { "" }
        Exit-With 4 ("This MenuVisualizer.exe ($Exe) is an older version without live mode: it closed right away$exitInfo. " +
            "Install a newer MenuVisualizer.exe there.")
    }
}
if (-not $up) { Exit-With 1 "MenuVisualizer started but no window appeared within 45 seconds." }

Exit-With 0 "MenuVisualizer is showing $jsonPath. It reloads each time the file is saved."
