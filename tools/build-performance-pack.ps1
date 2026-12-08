param([string]$Jar = "build/libs/PVPSE-4.2.0.jar")
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$stage = Join-Path $root "build/performance-pack"
$output = Join-Path $root "dist/PVPSE-Performance-4.2.0.mrpack"
if (!(Test-Path (Join-Path $root $Jar))) { throw "Build PVPSE first: missing $Jar" }
if (Test-Path $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
New-Item -ItemType Directory -Force (Join-Path $stage "overrides/mods") | Out-Null
Copy-Item (Join-Path $root "modpack/modrinth.index.json") (Join-Path $stage "modrinth.index.json")
Copy-Item (Join-Path $root "modpack/overrides/PVPSE-PERFORMANCE.txt") (Join-Path $stage "overrides/PVPSE-PERFORMANCE.txt")
Copy-Item (Join-Path $root $Jar) (Join-Path $stage "overrides/mods/PVPSE-4.2.0.jar")
if (Test-Path $output) { Remove-Item -LiteralPath $output -Force }
Compress-Archive -Path (Join-Path $stage "*") -DestinationPath ($output + ".zip") -CompressionLevel Optimal
Move-Item -LiteralPath ($output + ".zip") -Destination $output
Write-Output $output
