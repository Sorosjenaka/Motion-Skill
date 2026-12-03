[CmdletBinding()]
param(
    [string]$OutDir = (Join-Path (Get-Location).Path 'public\assets\textures'),
    [int]$Size = 1024,
    [string]$TmpDir = (Join-Path $env:TEMP 'zresin_tcraft_tmp'),
    [string]$TcraftCli = 'C:\Users\FATHUR\.storytold\bin\texturecraft\texturecraft-0.6.1-windows-x64-portable\texturecraft-cli.exe'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $TcraftCli -PathType Leaf)) {
    Write-Error "texturecraft-cli.exe not found at '$TcraftCli'"
    exit 1
}

New-Item -ItemType Directory -Force -Path $TmpDir, $OutDir | Out-Null

function Build-PbrMaterial {
    param(
        [string]$MatId,
        [string]$OutPrefix
    )

    $proj = Join-Path $TmpDir "${OutPrefix}.tcraft"
    $expDir = Join-Path $TmpDir "exp_${OutPrefix}"
    if (Test-Path -LiteralPath $expDir) {
        Remove-Item -Recurse -Force -LiteralPath $expDir
    }
    New-Item -ItemType Directory -Force -Path $expDir | Out-Null

    Write-Host "[TextureCraft] Creating plane ($Size px) and applying material '$MatId'..."
    & $TcraftCli new builtin:plane $proj --resolution $Size | Out-Null
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    # Always write UTF-8 without BOM JSON batch files for Windows PowerShell 5.1 safety
    $batchFile = Join-Path $TmpDir "batch_${OutPrefix}.json"
    $batchObj = @{
        open = $proj
        steps = @(
            @{
                id = 'material.apply'
                params = @{ material = $MatId }
            }
        )
        save = $proj
    }
    $batchJson = ConvertTo-Json -InputObject $batchObj -Depth 6
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($batchFile, $batchJson, $utf8NoBom)

    & $TcraftCli batch $batchFile | Out-Null
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & $TcraftCli export $proj $expDir --format png --size $Size | Out-Null
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    $exported = @(Get-ChildItem -LiteralPath $expDir -Filter '*.png' -File)
    if ($exported.Count -eq 0) {
        Write-Error "No PNG maps exported for material '$MatId' in '$expDir'"
        exit 1
    }

    Write-Host ("  Exported {0} map(s): {1}" -f $exported.Count, (($exported | ForEach-Object { $_.Name }) -join ', '))

    $albedo = $exported | Where-Object { $_.Name -match 'BaseColor|Albedo|Base_Color|Color' } | Select-Object -First 1
    $rough = $exported | Where-Object { $_.Name -match 'Roughness' } | Select-Object -First 1
    $normal = $exported | Where-Object { $_.Name -match 'Normal' } | Select-Object -First 1

    if ($null -ne $albedo) {
        Copy-Item -LiteralPath $albedo.FullName -Destination (Join-Path $OutDir "${OutPrefix}_albedo.png") -Force
    }
    if ($null -ne $rough) {
        Copy-Item -LiteralPath $rough.FullName -Destination (Join-Path $OutDir "${OutPrefix}_roughness.png") -Force
    }
    if ($null -ne $normal) {
        Copy-Item -LiteralPath $normal.FullName -Destination (Join-Path $OutDir "${OutPrefix}_normal.png") -Force
    }
}

Build-PbrMaterial -MatId 'paper' -OutPrefix 'tex_paper'
Build-PbrMaterial -MatId 'cobalt' -OutPrefix 'tex_cobalt'
Build-PbrMaterial -MatId 'steel_painted_worn' -OutPrefix 'tex_sign_worn'
Build-PbrMaterial -MatId 'marble_black' -OutPrefix 'tex_obsidian'

Write-Host "=== TextureCraft PBR Assets Ready ($OutDir) ==="
Get-ChildItem -LiteralPath $OutDir -Filter 'tex_*.png' -File | Select-Object Name, Length | Format-Table -AutoSize
exit 0
