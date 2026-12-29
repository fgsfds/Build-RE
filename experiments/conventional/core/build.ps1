# Run a clean, isolated WMAKE link. Never start the resulting images.
param(
    [Parameter(Mandatory)][string]$Binw,
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Stage
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../..')).Path
$work = Join-Path $root 'work'
$scratch = Join-Path $work $Stage
$dosbox = Join-Path $root 'tools/inputs/dosbox-staging/dosbox.exe'
$pins = Get-Content -LiteralPath (Join-Path $root 'tools/inputs.sha256')
if ($pins -notcontains "$((Get-FileHash -LiteralPath $dosbox).Hash)  dosbox-staging/dosbox.exe") {
    throw 'Unexpected DOSBox Staging executable'
}
if (Test-Path -LiteralPath $scratch) { throw "Choose an unused stage under work/. Found $scratch" }
$bin = New-Item -ItemType Directory -Path (Join-Path $scratch 'binw')
$tools = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'tools.json') | ConvertFrom-Json
foreach ($tool in $tools.PSObject.Properties) {
    $name = $tool.Name
    $source = if ($name -in 'w32run.exe', 'wcc386.exe') {
        Join-Path $root "tools/inputs/watcom/binw/$name"
    } else {
        Join-Path $Binw $name
    }
    $copy = Copy-Item -LiteralPath $source -Destination $bin.FullName -PassThru
    if ((Get-FileHash -LiteralPath $copy.FullName).Hash -ne $tool.Value) {
        throw "Unexpected tool or configuration $name"
    }
}

# WMAKE and the assembler use DOS basenames. Only stage source and recipes.
$inputs = @(
    Get-ChildItem -Path "$root/src/runtime/*" -File -Include '*.c', '*.h', '*.inc'
    Get-Item -LiteralPath "$root/src/math/mactmath.c"
    Get-Item -LiteralPath "$PSScriptRoot/fpucw.c"
    Get-ChildItem -Path "$root/src/mact/*" -File -Include '*.h', 'debug.c', 'tlibdos.c', 'zone.c',
        'vidmsdos.c', 'tokenlib.c', 'scriplib.c', 'rgb.c', 'file_lib.c', 'control.c'
    Get-Item -LiteralPath "$root/src/game/tilea.c", "$root/src/game/tileb.c"
    Get-Item -LiteralPath "$root/src/build/cache1d.c", "$root/src/build/mmulti.c", "$root/src/build/mmulti.h"
    Get-ChildItem -Path "$PSScriptRoot/../engine/*" -File -Include '*.c', '*.h'
    Get-Item -LiteralPath "$root/src/regreg.inc"
    Get-ChildItem -Path "$root/src/audio/*" -File -Include 'gf1drv.h', 'gf1lock.h', 'gf1sys.h', 'gf1abi.h', 'gf1mem.h',
        'gf1detct.c', 'gf1sound.c', 'gusmixer.c', 'gusrec.c', 'gusuart.c', 'gustimer.c', 'gf1wave.c', 'gf1pat1.c',
        'gf1addr.c', 'gf1voice.c', 'gf1dram.c', 'gf1mem.c', 'gf1isr.c', 'voltab.c', 'gf1scale.c',
        'divisor.c', 'globals.c'
    Get-ChildItem -Path "$root/src/audio/*" -File -Include 'al_lock.h', 'pitch.c', 'll_man.c', 'dpmi.c', 'dma.c', 'debugio.c'
    Get-ChildItem -Path "$PSScriptRoot/*" -File -Include 'makefile', '*.asm', '*.inc', '*.lnk', '*.lbc', 'build.bat'
)
foreach ($inputFile in $inputs) {
    $dest = Join-Path $scratch $inputFile.Name
    if (Test-Path -LiteralPath $dest) { throw "Ambiguous staged name $dest" }
    Copy-Item -LiteralPath $inputFile.FullName -Destination $dest
}

# The bundled NASM is a host executable. Assemble these sources before
# starting the DOS tools. Keep the relative include of ../regreg.inc.
$nasm = Join-Path $root 'tools/inputs/nasm/nasm.exe'
if ($pins -notcontains "$((Get-FileHash -LiteralPath $nasm).Hash)  nasm/nasm.exe") {
    throw 'Unexpected NASM executable'
}
$audio = New-Item -ItemType Directory -Path (Join-Path $scratch 'audio')
Get-ChildItem -Path "$root/src/audio/*" -File -Include 'gf1omf.inc', 'gfports.inc', 'gfentry.inc',
    'gf1sem.asm', 'gf1init2.asm', 'gf1ainit.asm', 'wtimer.asm', 'gf1wsnd.asm', 'gf1wuart.asm',
    'gf1wvoic.asm', 'gf1wmem.asm' | Copy-Item -Destination $audio.FullName
Push-Location -LiteralPath $audio.FullName
try {
    foreach ($source in (Get-ChildItem -File -Filter '*.asm')) {
        & $nasm -Werror -f obj -o "../$($source.BaseName).obj" $source.Name
        if ($LASTEXITCODE) { throw "NASM failed for $($source.Name)" }
    }
} finally {
    Pop-Location
}

$config = Join-Path $scratch 'build.conf'
@"
[sdl]
fullscreen=false
output=texture
texture_renderer=software
[dosbox]
memsize=31
[cpu]
core=dynamic
cycles=max
[mixer]
nosound=true
[midi]
mpu401=none
[autoexec]
mount c "$scratch"
c:
call build.bat
exit
"@ | Set-Content -Encoding ascii -LiteralPath $config

# Share the production compiler lease and hold it through confirmed child exit.
$lease = [IO.File]::Open((Join-Path $work 'dosbox.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$process = $null
$old = $env:SDL_VIDEODRIVER, $env:SDL_AUDIODRIVER, $env:SDL_RENDER_DRIVER
try {
    $env:SDL_VIDEODRIVER = 'dummy'
    $env:SDL_AUDIODRIVER = 'dummy'
    $env:SDL_RENDER_DRIVER = 'software'
    $start = [Diagnostics.ProcessStartInfo]::new($dosbox, '-conf "' + $config + '" -noconsole')
    $start.WorkingDirectory = $scratch
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    $start.WindowStyle = 'Hidden'
    $start.RedirectStandardInput = $true
    $start.RedirectStandardOutput = $true
    $start.RedirectStandardError = $true
    $process = [Diagnostics.Process]::Start($start)
    $process.StandardInput.Close()
    $stdout = $process.StandardOutput.ReadToEndAsync()
    $stderr = $process.StandardError.ReadToEndAsync()
    if (!$process.WaitForExit(180000)) { throw "DOSBox exceeded three minutes in $scratch" }
    if ($process.ExitCode -ne 0 -or (Get-Content -Raw -LiteralPath "$scratch/result.txt").Trim() -ne 'PASS') {
        throw "WMAKE failed. Inspect $scratch/build.log and repeat.log"
    }
} finally {
    if ($process) {
        if (!$process.HasExited) { $process.Kill() }
        $process.WaitForExit()
        $stdout.Result, $stderr.Result | Set-Content -Encoding utf8 -LiteralPath "$scratch/dosbox.log"
        Write-Output "DOSBox $($process.Id) terminated with exit code $($process.ExitCode)"
        $process.Dispose()
    }
    $env:SDL_VIDEODRIVER, $env:SDL_AUDIODRIVER, $env:SDL_RENDER_DRIVER = $old
    $lease.Dispose()
}
