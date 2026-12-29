param(
    [string] $SourceArchive = (Join-Path $PSScriptRoot '../word-prefix-backend/nasm-3.02.tar.xz')
)

$ErrorActionPreference = 'Stop'
$SourceArchive = (Resolve-Path $SourceArchive).Path
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $SourceArchive).Hash -ne
    '87336EBA53B4ACFE917424AB5D500D2B0054D9F5148D35C2273CCF2CFB712F0D') {
    throw 'NASM source archive SHA-256 mismatch'
}

$env:WATCOM = Join-Path $PSScriptRoot 'watcom'
$env:Path = "$(Join-Path $env:WATCOM 'binnt64');$env:Path"
$env:TMP = Join-Path $PSScriptRoot 'tmp'
$env:TEMP = $env:TMP
$env:INCLUDE = ''
$env:GIT_CEILING_DIRECTORIES = $PSScriptRoot
$compiler = Join-Path $env:WATCOM 'binnt64/wcc386.exe'
$linker = Join-Path $env:WATCOM 'binnt64/wlink.exe'
$objDir = Join-Path $PSScriptRoot 'watcom-objects'
New-Item -ItemType Directory -Force -Path $objDir,$env:TMP | Out-Null

$compatDir = Join-Path $PSScriptRoot 'watcom-include'
New-Item -ItemType Directory -Force -Path $compatDir | Out-Null
@('/* Open Watcom declares MultiByteToWideChar through windows.h. */',
  '#include <windows.h>') | Set-Content -Encoding ascii -LiteralPath (Join-Path $compatDir 'stringapiset.h')

tar -xf $SourceArchive -C $PSScriptRoot
if ($LASTEXITCODE -ne 0) { throw 'Failed to extract NASM source' }

Push-Location (Join-Path $PSScriptRoot 'nasm-3.02')
try {
    git apply --no-index (Join-Path $PSScriptRoot 'nasm-3.02-prefix-order.patch')
    if ($LASTEXITCODE -ne 0) { throw 'Failed to patch NASM source' }

    $makefile = Get-Content -Raw Mkfiles/msvc.mak
    $makefile = $makefile -replace '\\\r?\n', ' '
    $sources = @('asm/assemble.c', 'asm/nasm.c')
    foreach ($list in 'ZLIBOBJ', 'LIBOBJ_COM', 'WARNOBJ', 'OUTPUTOBJ', 'LIBOBJ_ASM') {
        $objects = [regex]::Match($makefile, "(?m)^${list}[ \t]*=[ \t]*([^\r\n]+)").Groups[1].Value
        $listSources = [regex]::Matches($objects, '[\w]+\\[\w]+\.obj')
        if (!$listSources.Count) { throw "Missing object list $list" }
        $sources += $listSources | ForEach-Object {
            $_.Value.Replace('\', '/').Replace('.obj', '.c')
        }
    }
    $flags = @('-zq', '-6', '-ox', '-wcd=124', '-ze', '-zastd=c99', '-fpi', '-bt=NT',
               '-I.', '-Iinclude', '-Iasm', '-Ix86', '-Idisasm', '-Ioutput',
               '-Izlib', '-I../watcom-include', "-I$env:WATCOM/h", "-I$env:WATCOM/h/nt")
    $objectFiles = foreach ($source in ($sources | Select-Object -Unique)) {
        $file = Join-Path $objDir ($source.Replace('/', '-').Replace('.c', '.obj'))
        & $compiler @flags "-fo=$file" $source
        if ($LASTEXITCODE -ne 0) { throw "Open Watcom compilation failed for $source" }
        "$file"
    }

    $responseFile = Join-Path $PSScriptRoot 'watcom-link.rsp'
    $linkerRules = @('system nt', 'option quiet', "name '$PSScriptRoot/nasm.exe'")
    $linkerRules += $objectFiles | ForEach-Object { "file '$_'" }
    $linkerRules | Set-Content -Encoding ascii $responseFile
    & $linker "@$responseFile"
    if ($LASTEXITCODE -ne 0) { throw 'Open Watcom linking failed' }
} finally {
    Pop-Location
}
