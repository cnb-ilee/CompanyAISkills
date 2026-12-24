<#
.SYNOPSIS
    Build a self-contained HTML preview of a menu tree JSON (Windows, no Python needed).

.DESCRIPTION
    Same as render_preview.py: writes <menu>.preview.html next to the JSON (or to -Out),
    with the menu embedded in a copy of ..\viewer\menu-viewer.html, so it opens straight
    from disk in any browser. Prints the file path and its file:// URL. If the JSON does
    not parse, the preview shows the error and the script exits with status 1.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File render_preview.ps1 -Path .\sakura_menu.json
#>
param(
    [Parameter(Mandatory = $true)][string]$Path,
    [string]$Out
)
$ErrorActionPreference = 'Stop'

$template = Join-Path (Split-Path $PSScriptRoot -Parent) 'viewer\menu-viewer.html'
$placeholder = '__MENU_JSON__'

if (-not (Test-Path -LiteralPath $Path)) { Write-Error "Menu JSON not found: $Path"; exit 2 }
$src = (Resolve-Path -LiteralPath $Path).Path
if (-not $Out) { $Out = Join-Path (Split-Path $src -Parent) ([IO.Path]::GetFileNameWithoutExtension($src) + '.preview.html') }
$Out = [IO.Path]::GetFullPath($Out)

$utf8 = New-Object System.Text.UTF8Encoding($false)
$text = [IO.File]::ReadAllText($src, [Text.Encoding]::UTF8).TrimStart([char]0xFEFF)

function ConvertTo-JsonString([string]$s) {
    '"' + ($s -replace '\\', '\\' -replace '"', '\"' -replace "`r", '\r' -replace "`n", '\n' -replace "`t", '\t') + '"'
}
$meta = '{"source":' + (ConvertTo-JsonString ([IO.Path]::GetFileName($src))) +
        ',"path":' + (ConvertTo-JsonString $src) +
        ',"generated":' + (ConvertTo-JsonString ((Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz'))) + '}'

$errorText = $null
try { $null = $text | ConvertFrom-Json } catch { $errorText = "JSON error: " + $_.Exception.Message.Split("`n")[0] }

if ($errorText) {
    $payload = '{"__meta__":' + $meta + ',"__error__":' + (ConvertTo-JsonString $errorText) + '}'
} else {
    # Embed the file's own text (it is valid JSON). "<" only occurs inside JSON strings,
    # where the escape u003c (backslash-u) is equivalent; this keeps "</script>" in menu text from breaking the page.
    $payload = '{"__meta__":' + $meta + ',"menu":' + $text.Replace('<', ('\' + 'u003c')) + '}'
}

$html = [IO.File]::ReadAllText($template, [Text.Encoding]::UTF8)
$at = $html.IndexOf($placeholder)
if ($at -lt 0) { Write-Error "Viewer template is missing its data placeholder: $template"; exit 2 }
$html = $html.Substring(0, $at) + $payload + $html.Substring($at + $placeholder.Length)
[IO.File]::WriteAllText($Out, $html, $utf8)

$Out
([Uri]$Out).AbsoluteUri
if ($errorText) { [Console]::Error.WriteLine($errorText); exit 1 }
