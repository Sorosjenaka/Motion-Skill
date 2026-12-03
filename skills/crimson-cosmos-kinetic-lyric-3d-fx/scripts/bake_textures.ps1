$ErrorActionPreference = "Stop"

$cli = "C:\Users\FATHUR\.storytold\bin\texturecraft\texturecraft-0.6.1-windows-x64-portable\texturecraft-cli.exe"
$texRoot = "D:\Video Experiment\optimum_cosmos_1\textures"
$projDir = "$texRoot\_projects"
New-Item -ItemType Directory -Force -Path $projDir | Out-Null

if (!(Test-Path $cli)) {
    throw "texturecraft-cli.exe not found at $cli"
}

$materials = @(
    @{ Name = "tex_paper"; MatId = "paper" },
    @{ Name = "tex_sign_worn"; MatId = "steel_painted_worn" },
    @{ Name = "tex_obsidian"; MatId = "marble_black" }
)

foreach ($m in $materials) {
    $name = $m.Name
    $matId = $m.MatId
    $proj = "$projDir\$name.tcraft"
    $batchFile = "$projDir\$name.json"
    $expDir = "$texRoot\$name"

    New-Item -ItemType Directory -Force -Path $expDir | Out-Null

    Write-Host "=== Baking $name (material: $matId) ==="
    & $cli new builtin:plane $proj --resolution 1024
    if ($LASTEXITCODE -ne 0) { throw "Failed new for $name" }

    $batchObj = @{
        open = $proj
        steps = @(
            @{
                id = "material.apply"
                params = @{
                    material = $matId
                }
            }
        )
        save = $proj
    } | ConvertTo-Json -Depth 5
    [System.IO.File]::WriteAllText($batchFile, $batchObj, (New-Object System.Text.UTF8Encoding $false))

    & $cli batch $batchFile
    if ($LASTEXITCODE -ne 0) { throw "Failed batch for $name" }

    & $cli export $proj $expDir --format png --size 1024
    if ($LASTEXITCODE -ne 0) { throw "Failed export for $name" }

    Write-Host "Exported ${name}:"
    Get-ChildItem $expDir | Select-Object Name, Length
}
