[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Watcom,
    [ValidateSet('all', 'game', 'engine', 'direct', 'archive', 'replay', 'native', 'walls', 'movement', 'editor', 'palette', 'frontend', 'menus', 'hmi', 'netlink', 'syncplay', 'slopes', 'gamecore', 'startup', 'pcm', 'defaults', 'updates', 'scripts', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks', 'paths', 'geometry', 'collide', 'render')]
    [string]$Target = 'all',
    [ValidateNotNullOrEmpty()][string]$Watcom100a,
    [ValidateNotNullOrEmpty()][string]$Watcom95,
    [ValidateNotNullOrEmpty()][string]$Tasm,
    [ValidateNotNullOrEmpty()][string]$SosLibrary,
    [switch]$DataOrder,
    [switch]$WithMenus
)
# Stage an isolated DOS filesystem. WMAKE owns compilation, archiving and linking.
$ErrorActionPreference = 'Stop'

# WLIB prepends each member. Its response file must mirror the declared prerequisites.
function Read-ArchiveMembers([string]$archive) {
    $order = @(Get-Content -LiteralPath (Join-Path $stage "$archive.lst") | ForEach-Object {
        if ($_ -notmatch '^\-\+([a-z0-9_]{1,8})\.obj$') { throw "Invalid $archive input $_" }
        $Matches[1]
    })
    [array]::Reverse($order)
    $inputsInOrder = @($order | ForEach-Object { "$_.obj" })
    if ($rules -notmatch "(?mi)^$archive\.lib\s*:\s*([^\r\n]+)" -or
        ($order | Sort-Object -Unique).Count -ne $order.Count -or
        ($inputsInOrder + "$archive.lst") -join ' ' -ne (($Matches[1].Trim() -split '\s+') -join ' ')) {
        throw "WLIB order differs from the $archive.lib prerequisites"
    }
    return $order
}

$unit = switch ($Target) {
    'native' { 'engunit' }
    'walls'  { 'wallunit' }
    'movement' { 'moveunit' }
}
$archiveOnly = $unit -or $Target -eq 'gamecore'
$graphicsTail = $Target -eq 'frontend' -and $Watcom100a -and $PSBoundParameters.ContainsKey('Tasm')
if ($WithMenus -and ($Target -ne 'startup' -or $DataOrder)) {
    throw 'Use -WithMenus only with startup. It includes the DATA ordering trial.'
}
$callbacks = $WithMenus -or ($DataOrder -and $Target -eq 'startup')
$groupRuntime = $WithMenus -and $Watcom95
if ($callbacks -and (!$Watcom100a -or ($Watcom95 -and !$WithMenus))) {
    throw 'Use -Watcom100a for startup callbacks. Only -WithMenus accepts -Watcom95 here.'
}
if (($Target -eq 'render' -or $graphicsTail -or $callbacks) -ne $PSBoundParameters.ContainsKey('Tasm')) {
    throw 'Supply -Tasm for render, startup -DataOrder or -WithMenus, or optionally for frontend with -Watcom100a.'
}
if ($Watcom95 -and $Target -notin 'strings', 'streams', 'startup' -and
        ($Target -ne 'frontend' -or -not $Watcom100a)) {
    throw 'Use -Watcom95 for strings, streams, startup or frontend with -Watcom100a.'
}
if ($SosLibrary -and $Target -ne 'pcm') {
    throw 'Only the PCM comparison accepts -SosLibrary.'
}
if ($Target -in 'walls', 'collide', 'render', 'syncplay' -and [string]::IsNullOrWhiteSpace($Watcom100a)) {
    throw "The $Target target needs -Watcom100a with the DOS compiler kit."
}
if ($Target -notin 'walls', 'movement', 'editor', 'palette', 'frontend', 'menus', 'hmi', 'netlink', 'syncplay', 'slopes', 'geometry', 'gamecore', 'startup', 'collide', 'render', 'defaults', 'updates', 'scripts', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks', 'paths' -and $PSBoundParameters.ContainsKey('Watcom100a')) {
    throw "The $Target target does not accept -Watcom100a."
}
if ($DataOrder -and $Target -notin 'menus', 'frontend', 'startup') {
    throw 'Use -DataOrder with menus, frontend or startup.'
}
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$inputs = Join-Path $root 'tools/inputs'
$stage = Join-Path $root ('work/wmake-' + [Guid]::NewGuid().ToString('N'))
Write-Host "WMAKE stage $stage"
foreach ($dir in 'binw', 'lib386/dos', 'dosbox', 'direct', 'archive', 'replay') {
    New-Item -ItemType Directory -Path (Join-Path $stage $dir) -Force | Out-Null
}

function Copy-PinnedInput([string]$Source, [string]$Name, [string]$Hash) {
    $dest = Join-Path $stage $Name
    Copy-Item -LiteralPath $Source -Destination $dest
    if (!$Hash -or (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash -ne $Hash) {
        throw "Unexpected input $Name"
    }
}

$external = @{
    'lib386/math387r.lib' = '14c1fde264b0488c4df68aa3c8ca5291857216c6ac3a08f16f505f3d746291c0'
    'binw/wmake.exe' = '2d4c45ea2cea86f1fb9e601a3ec09e1d0c3fb797291ffd0e9e9d9664e47cc535'
    'binw/wasm.exe' = '06c5bb2488d3b5f936d01c1006712ba618c8c802e1cecb8372db16d5e75adad8'
    'binw/wlib.exe' = '2e8a9e945d8c739dfbf851c056fa5db985629ede05908d6ce36930c49afab3a8'
    'binw/wlink.exe' = 'a0f1162b3e68a80bdee2cf6d10db9b33235fb1f074146e3d0a08f928f4a1685c'
    'binw/wstub.exe' = '78e532cf0a7461b07e901779bdf2257bfb058a8ab3a416ed4edcbf66edd3ad18'
    'binw/wlink.lnk' = '41698b441c9d5fed7f985077d95a919751b5a6fd640981335b3a6cbd22d46286'
    'binw/wlsystem.lnk' = '98c3b63e490e53a3518da65fd5611d96ed731edec2ee27854f6bf20cd756b0e2'
}
$legacyLink = $Target -in 'palette', 'frontend', 'menus', 'hmi', 'netlink', 'syncplay', 'slopes', 'geometry', 'collide', 'render', 'startup', 'defaults', 'updates', 'scripts', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks', 'paths' -and $Watcom100a
foreach ($path in $external.Keys) {
    if ($Target -eq 'menus' -and $path -eq 'lib386/math387r.lib') { continue }
    if ($Target -in 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks' -and $path -like '*.lib') { continue }
    if (($archiveOnly -or $legacyLink) -and $path -notin 'binw/wmake.exe', 'binw/wlib.exe' -and
        !(($graphicsTail -or $Target -in 'slopes', 'geometry', 'collide', 'render', 'updates', 'hmi', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks', 'menus', 'startup') -and $path -eq 'binw/wasm.exe')) { continue }
    Copy-PinnedInput (Join-Path $Watcom $path) $path $external[$path]
}

$bundled = @{
    'watcom/lib386/dos/clib3r.lib' = '151fc7d895b171145466f77b1624d27952fa631971b0fc33d479e02eda3bbcc8'
    'watcom/lib386/dos/emu387.lib' = '5b150d1cdca625eb27747b7ac182e36f5a66571e4441ccc19caccc6fbf773b5c'
}
foreach ($line in Get-Content -LiteralPath (Join-Path $root 'tools/inputs.sha256')) {
    if ($line -match '^([a-f0-9]{64})\s+(\S+)$') {
        $bundled[$Matches[2]] = $Matches[1]
    }
}
# The routes, six HMI modules and projectile hit test match with WCC386
# 10.5. Keep compilation fixed to isolate the linker and runtime. The
# 10.0a control widens the hit tag and moves the second public by 11 bytes.
$fixedCompiler = $Target -in 'paths', 'hmi', 'scripts', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks'
if ($Watcom100a -and !$fixedCompiler) {
    $pins = Get-Content -LiteralPath (Join-Path $root 'tools/data/watcom100a-compiler.json') -Raw |
        ConvertFrom-Json
    foreach ($path in 'binb/wcc386.exe', 'bin/w32run.exe', 'bin/dos4gw.exe') {
        $dest = 'binw/' + [IO.Path]::GetFileName($path)
        Copy-PinnedInput (Join-Path $Watcom100a $path) $dest $pins.$path
    }
} else {
    foreach ($path in 'binw/wcc386.exe', 'binw/w32run.exe') {
        Copy-PinnedInput (Join-Path $inputs "watcom/$path") $path $bundled["watcom/$path"]
    }
}
if ($legacyLink) {
    # DOS WLINK 10.0 reads WLSYSTEM.LNK from BINB. Keep WMAKE and WLIB
    # on 10.5 and select the libraries and linker together.
    if ($fixedCompiler) {
        $pins = Get-Content -LiteralPath (Join-Path $root 'tools/data/watcom100a-compiler.json') -Raw |
            ConvertFrom-Json
        Copy-PinnedInput (Join-Path $Watcom100a 'bin/dos4gw.exe') 'binw/dos4gw.exe' $pins.'bin/dos4gw.exe'
    }
    New-Item -ItemType Directory -Path (Join-Path $stage 'binb') | Out-Null
    $legacy = @{
        'bin/wlink.exe' = '33379379fe3034b0083c4455b61600a841c7e97d9bd2dbb016176fd4536fb797'
        'bin/wlink.lnk' = 'f312c29d7fadd5823c0c64746ebc71845fa83198b591f8f3aae763deec990145'
        'binb/wlsystem.lnk' = '7efebd9bc495b68c1edcb4674e8d6fb188cbcdf355df8cd91f193a9a752c7bb9'
        'binb/wstub.exe' = '304f5f20b24894489363228d30ea8756025922eb9aecd929f10c2e3ac3e319f3'
        'lib386/dos/clib3r.lib' = '8241274ed4fd62f81b1524025cf0207245690241a340ba7388624145518a3eca'
        'lib386/dos/emu387.lib' = $bundled['watcom/lib386/dos/emu387.lib']
        'lib386/math387r.lib' = '0317ecaae6a4f993f991885466a15277c966c0b7e2be64ff9b0fc9812617a889'
    }
    foreach ($path in $legacy.Keys) {
        if ($groupRuntime -and $path -like '*.lib') { continue }
        if ($Target -in 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks' -and $path -like '*.lib') { continue }
        if ($Target -eq 'menus' -and $path -in 'lib386/dos/emu387.lib', 'lib386/math387r.lib') { continue }
        $dest = $path -replace '^bin/', 'binw/'
        Copy-PinnedInput (Join-Path $Watcom100a $path) $dest $legacy[$path]
    }
} elseif (!$archiveOnly -and $Target -notin 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks') {
    foreach ($path in 'lib386/dos/clib3r.lib', 'lib386/dos/emu387.lib') {
        if ($Target -eq 'menus' -and $path -eq 'lib386/dos/emu387.lib') { continue }
        Copy-PinnedInput (Join-Path $inputs "watcom/$path") $path $bundled["watcom/$path"]
    }
}
if ($Target -eq 'frontend' -or $WithMenus) {
    if ($legacyLink) {
        Copy-PinnedInput (Join-Path $Watcom100a 'lib386/dos/graph.lib') 'lib386/dos/graph.lib' '93701eb6ae0d6bed268dc2b3217b5fe0b1da6ce43a9bea4b94c223b7ec4cc85e'
    } else {
        Copy-PinnedInput (Join-Path $inputs 'watcom/lib386/dos/graph.lib') 'lib386/dos/graph.lib' '95a4c2dd3b078e65f3793e0451b654abadf63ce0d73a5a5c53b9a9f78f087c04'
    }
}
if ($Target -eq 'startup' -and !$groupRuntime) {
    # blast.c uses /fpi87. Both verified kits ship the same NOEMU387.
    $fpRoot = if ($legacyLink) { $Watcom100a } else { $Watcom }
    Copy-PinnedInput (Join-Path $fpRoot 'lib386/noemu387.lib') 'lib386/noemu387.lib' '21afb6e48ff0860fff42a55202770c5e844f2e860ab0d7c4b91bf4d8ce1d956a'
}
foreach ($name in 'DOSBox.exe', 'SDL.dll', 'SDL_net.dll') {
    $file = Join-Path $inputs "dosbox/$name"
    Copy-PinnedInput $file "dosbox/$name" $bundled["dosbox/$name"]
}

# DOS names are explicit so two long filenames cannot silently share an alias.
$sources = @{
    'src/engine/krand.c' = 'krand.c'
    'src/engine/ksqrt.c' = 'ksqrt.c'
    'src/engine/slope_height.c' = 'slphgt.c'
    'src/engine/slpsqrt.h' = 'slpsqrt.h'
    'src/fate/interpolation.c' = 'interp.c'
    'src/fate/interpolation_draw.c' = 'intdraw.c'
}
if ($WithMenus -or $Target -in 'netlink', 'syncplay', 'render') {
    $cacheSources = @{
        'src/cache/cache.h' = 'cache.h'
        'src/cache/cacheunit.c' = 'cacheunt.c'
        'src/cache/cacheprefix.c' = 'cacheprf.c'
        'src/cache/initcache.c' = 'initcach.c'
        'src/cache/allocache.c' = 'allocach.c'
        'src/cache/agecache.c' = 'agecache.c'
        'src/cache/reportandexit.c' = 'report.c'
        'src/cache/initgroupfile.c' = 'initgr.c'
        'src/cache/uninitgroupfile.c' = 'uninitgr.c'
        'src/cache/kopen4load.c' = 'kopen4.c'
        'src/cache/kread.c' = 'kread.c'
        'src/cache/klseek.c' = 'klseek.c'
        'src/cache/kfilelength.c' = 'kfilelen.c'
        'src/cache/kclose.c' = 'kclose.c'
        'src/cache/messages_const.c' = 'msgconst.c'
        'src/cache/messages.c' = 'cachemsg.c'
        'src/cache/globals.c' = 'cacheglo.c'
    }
}
function Get-NetworkSources {
    return @{
        'src/fate/network_initialize.c' = 'initnet.c'
        'src/fate/serial_shutdown.c' = 'serstop.c'
        'src/network/netsend.c' = 'netsend.c'
        'src/network/comsend.c' = 'comsend.c'
        'src/network/serport.h' = 'serport.h'
        'src/network/startcom.c' = 'startcom.c'
        'src/network/comhandler.c' = 'comhandl.c'
        'src/network/netinitconnection.c' = 'netinitc.c'
        'src/fate/network_join_request.c' = 'joinnet.c'
        'src/fate/network_ready.c' = 'netready.c'
        'src/network/output_queue_depth.c' = 'outqueue.c'
        'src/fate/network_socket.c' = 'ipxsock.c'
        'src/network/ipxsock.h' = 'ipxsock.h'
        'src/network/netuninitconnection.c' = 'netuninc.c'
        'src/network/sendpacket.c' = 'sendpack.c'
        'src/network/getpkt.c' = 'getpkt.c'
        'src/network/initcrc.c' = 'initcrc.c'
        'src/network/getcrc.c' = 'getcrc.c'
        'src/network/convalloc32.c' = 'convallo.c'
        'src/network/simulateint.c' = 'simint.c'
        'src/network/installbicomhandlers.c' = 'instbico.c'
        'src/network/uninstallbicomhandlers.c' = 'uninstbc.c'
        'src/network/netctrl.c' = 'netctrl.c'
        'src/fate/network_shutdown.c' = 'netstop.c'
        'src/network/ipxctx.c' = 'ipxctx.c'
        'src/network/serialin.c' = 'serialin.c'
        'src/network/netpkt.h' = 'netpkt.h'
        'src/network/netregs.h' = 'netregs.h'
        'src/network/defaults.c' = 'netdefs.c'
        'src/runtime/print_runtime_message.c' = 'rtprint.c'
        'src/runtime/rtstream.h' = 'rtstream.h'
        'src/fate/exit_callbacks.c' = 'exitcb.c'
        'src/fate/register_exit_callback.c' = 'exitreg.c'
        'src/fate/dpmi_real_mode_interrupt.c' = 'dpmirm.c'
        'src/fate/dpmi_real_mode_far_call.c' = 'dpmifar.c'
        'src/fate/engine_heap.c' = 'engheap.c'
        'src/fate/dpmiregs.h' = 'dpmiregs.h'
        'experiments/conventional/nethost.c' = 'nethost.c'
        'experiments/conventional/netstate.c' = 'netstate.c'
        'experiments/conventional/netlink.lst' = 'netlink.lst'
        'experiments/conventional/netlink.rsp' = 'netlink.rsp'
        'experiments/conventional/netalias.rsp' = 'netalias.rsp'
    }
}
if ($Target -in 'netlink', 'syncplay') { $sources = Get-NetworkSources }
$syncMembers = 'add', 'movelist', 'inpsnap', 'procfram', 'inp100', 'faketick',
               'recvpkt', 'ov100', 'mvspr', 'netrsync', 'gamesum', 'boardfin', 'synchost'
function Get-SlotSources {
    return @{
        'src/fate/svfields.h' = 'svfields.h'
        'src/fate/trigger.h' = 'trigger.h'
        'src/fate/syncin.h' = 'syncin.h'
        'src/fate/boardini.h' = 'boardini.h'
        'src/fate/actstate.h' = 'actstate.h'
        'src/fate/acttempl.h' = 'acttempl.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/fate/sprtmpl.h' = 'sprtmpl.h'
        'src/fate/doorreg.h' = 'doorreg.h'
        'src/fate/doorrec.h' = 'doorrec.h'
        'src/fate/svtext.h' = 'svtext.h'
        'src/fate/crush.h' = 'crush.h'
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/fate/copybuf.h' = 'copybuf.h'
        'src/fate/initialize_board_entry.c' = 'boardent.c'
        'src/fate/advance_animation.c' = 'animstep.c'
        'src/fate/animation.c' = 'anim.c'
        'src/fate/save_game.c' = 'svgame.c'
        'src/fate/save_game_strings.c' = 'svtext.c'
        'src/fate/crushers.c' = 'crushers.c'
        'src/fate/flatten_sprite.c' = 'flatsp.c'
        'src/fate/crush_view.c' = 'crushvw.c'
        'src/fate/crusher_runtime_strings.c' = 'crshtext.c'
        'src/fate/crusher_defaults.c' = 'crshdef.c'
        'experiments/conventional/slothost.c' = 'slothost.c'
    }
}
function Get-BoardSources {
    return @{
        'src/fate/sprite_interaction.c' = 'pickup.c'
        'src/fate/weapon_animation.c' = 'wanim.c'
        'src/fate/sprite_view.c' = 'sprview.c'
        'src/fate/tagcode.c' = 'tagcode.c'
        'src/fate/dispatch_hit_event.c' = 'hitdisp.c'
        'src/engine/krand.c' = 'krand.c'
        'src/engine/clipinsidebox.c' = 'clbox.c'
        'src/engine/inside.c' = 'inside.c'
        'src/engine/updatesector.c' = 'updsect.c'
        'src/engine/spritelists.c' = 'sprlists.c'
        'src/fate/game_input.c' = 'gamekeys.c'
        'src/fate/find_spawn_position.c' = 'spawnpos.c'
        'src/fate/resolve_teleport_destination.c' = 'telepdst.c'
        'src/fate/teleport_sprite.c' = 'telepspr.c'
        'src/fate/initialize_ripple_tables.c' = 'ripinit.c'
        'src/fate/animate_ripple_texture.c' = 'ripflow.c'
        'src/fate/animrow.h' = 'animrow.h'
        'src/fate/rotate_network_lead_player.c' = 'netlead.c'
        'src/fate/install_keyboard_interrupt.c' = 'kbdinst.c'
        'src/fate/restore_keyboard_interrupt.c' = 'kbdrest.c'
        'src/fate/kbdvect.h' = 'kbdvect.h'
        'src/fate/keyboard_interrupt.c' = 'kbdirq.c'
        'src/fate/sectors_share_portal.c' = 'sectport.c'
        'src/fate/level_animation_data.c' = 'framedat.c'
        'src/engine/initspritelists.c' = 'initspr.c'
        'src/engine/spriteinsert.c' = 'insert.c'
        'src/engine/spritechange.c' = 'sprchang.c'
        'experiments/conventional/mirret.asm' = 'mirret.asm'
        'experiments/conventional/updates.lst' = 'updates.lst'
        'src/fate/restore_board_actor_sprites.c' = 'boardact.c'
        'src/fate/restore_actor_message.c' = 'acttext.c'
        'src/fate/game_error.c' = 'gamerr.c'
        'src/fate/objseq.h' = 'objseq.h'
        'src/fate/boardids.h' = 'boardids.h'
        'src/fate/initialize_board_actors.c' = 'actinit.c'
        'src/fate/init_object_sequences.c' = 'initseq.c'
        'src/engine/sprite_position.c' = 'sprpos.c'
        'src/engine/clipinsideboxline.c' = 'clipline.c'
        'src/engine/rotatepoint.c' = 'rotpoint.c'
        'src/engine/dmul14.h' = 'dmul14.h'
        'src/engine/dragpoint.c' = 'dragpt.c'
        'src/engine/lastwall.c' = 'lastwall.c'
        'src/engine/animateoffs.c' = 'animate.c'
        'src/engine/frame_timing.c' = 'frmtime.c'
        'src/engine/video_messages.c' = 'vidmsgs.c'
        'src/engine/buildmsg.h' = 'buildmsg.h'
        'experiments/conventional/rotpair.c' = 'rotpair.c'
        'experiments/conventional/brdhost.c' = 'brdhost.c'
    }
}
function Get-SyncSources {
    return @{
        'src/fate/add_listed_sprite.c' = 'add.c'
        'src/fate/move_listed_sprite.c' = 'movelist.c'
        'src/fate/input_snapshot.c' = 'inpsnap.c'
        'src/fate/process_gameplay_frame.c' = 'procfram.c'
        'src/fate/copybuf.h' = 'copybuf.h'
        'src/fate/collect_input.c' = 'inp100.c'
        'src/fate/faketimerhandler.c' = 'faketick.c'
        'src/fate/receive_packets.c' = 'recvpkt.c'
        'src/fate/draw_map_overlays.c' = 'ov100.c'
        'src/fate/sprite_collision_move.c' = 'mvspr.c'
        'src/fate/synchronize_network_players.c' = 'netrsync.c'
        'src/fate/checksum_gameplay_state.c' = 'gamesum.c'
        'src/fate/finalize_board_state.c' = 'boardfin.c'
        'src/fate/movement.h' = 'movement.h'
        'src/fate/syncin.h' = 'syncin.h'
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'experiments/input_host.c' = 'inpstate.c'
        'experiments/conventional/synchost.c' = 'synchost.c'
        'experiments/conventional/syncplay.rsp' = 'syncplay.rsp'
        'experiments/conventional/syncbind.rsp' = 'syncbind.rsp'
    }
}
if ($Target -eq 'syncplay') { $sources += Get-SyncSources }
function Get-HmiSources {
    return @{
        'src/runtime/audio_driver_control.c' = 'hmictrl.c'
        'src/runtime/audio_driver_interface.c' = 'hmicaps.c'
        'src/runtime/audio_backend.c' = 'hmilock.c'
        'src/runtime/audio_driver_image.c' = 'hmiimage.c'
        'src/runtime/audio_workspace.c' = 'hmiwork.c'
        'src/runtime/audio_sample_start.c' = 'audstart.c'
        'src/runtime/audio_sample_controls.c' = 'audctrl.c'
        'src/runtime/audio_detector.c' = 'hmindet.c'
        'src/runtime/audio_error_messages.c' = 'hmierr.c'
        'src/runtime/audio_driver_init.c' = 'drvinit.c'
        'src/runtime/timer_callbacks.c' = 'timercb.c'
        'src/runtime/timer_irq_mask.c' = 'timerirq.c'
        'src/runtime/audio_command_wrappers.c' = 'audiocmd.c'
        'src/runtime/windows_driver_interrupt.c' = 'windi.c'
        'src/runtime/get_driver_tables.c' = 'gdt.c'
        'src/runtime/set_driver_callback.c' = 'sdc.c'
        'src/runtime/query_driver_info.c' = 'qwin.c'
        'src/runtime/release_dos_selector.c' = 'rds.c'
        'src/runtime/audio_driver_commands.c' = 'audcmds.c'
        'src/runtime/audio_range_markers.c' = 'hmimark.c'
        'src/runtime/timer_vector_noop.c' = 'tvnoop.c'
        'src/runtime/timer_state.c' = 'timstate.c'
        'src/runtime/audio_driver_state.c' = 'hmidata.c'
        'src/runtime/audio_dpmi_state.c' = 'dmstate.c'
        'src/runtime/audio_mixer_state.c' = 'mixstate.c'
        'src/runtime/mixbody.inc' = 'mixbody.inc'
        'experiments/conventional/mixserv.asm' = 'mixserv.asm'
        'src/runtime/hmidrv.h' = 'hmidrv.h'
        'src/runtime/hmisamp.h' = 'hmisamp.h'
        'src/runtime/hmitimer.h' = 'hmitimer.h'
        'src/runtime/timdata.h' = 'timdata.h'
        'experiments/conventional/hmihost.c' = 'hmihost.c'
        'experiments/conventional/hmiprot.asm' = 'hmiprot.asm'
        'experiments/conventional/dosio.asm' = 'dosio.asm'
        'src/runtime/dosio.inc' = 'dosio.inc'
        'src/runtime/dos_search_status.c' = 'dossstat.c'
        'experiments/conventional/hmi.lst' = 'hmi.lst'
        'experiments/conventional/hmi.rsp' = 'hmi.rsp'
    }
}
if ($Target -eq 'hmi') {
    $sources = Get-HmiSources
}
function Get-MenuSources {
    return @{
        'src/fate/animation_defaults.c' = 'animdefs.c'
        'src/fate/text_archive_defaults.c' = 'arcdefs.c'
        'src/fate/level_defaults.c' = 'lvldefs.c'
        'src/fate/subsystem_state.c' = 'shutstat.c'
        'src/fate/subsys.h' = 'subsys.h'
        'src/fate/preload_game_tiles.c' = 'pretiles.c'
        'src/fate/initialize_game_subsystems.c' = 'gameinit.c'
        'src/fate/frame_prefix.c' = 'frameprf.c'
        'src/fate/shutdown.c' = 'shutdown.c'
        'src/fate/select_map.c' = 'selmap.c'
        'src/fate/game_loop.c' = 'gameloop.c'
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/fate/menu_defaults.c' = 'menudefs.c'
        'src/fate/text_selection.c' = 'itemsel.c'
        'src/fate/game_config.c' = 'gamecfg.c'
        'src/fate/gameset.h' = 'gameset.h'
        'src/fate/menurows.h' = 'menurows.h'
        'src/fate/main_menu_records.c' = 'capmain.c'
        'src/fate/configuration_menu_records.c' = 'cfgmenu.c'
        'src/fate/mouse_defaults.c' = 'mousedef.c'
        'src/fate/control_menu_records.c' = 'dlgstate.c'
        'src/fate/demo_menu.c' = 'demomenu.c'
        'src/fate/help_menu.c' = 'helpmenu.c'
        'src/fate/mouse_menu.c' = 'mouseui.c'
        'src/fate/mouse_scale.c' = 'mouscale.c'
        'src/fate/apply_mouse_button_binding.c' = 'mouseact.c'
        'src/fate/run_mouse_sensitivity_menu.c' = 'mousesen.c'
        'src/fate/run_mouse_button_menu.c' = 'mousebtn.c'
        'src/fate/run_mouse_settings.c' = 'mouseset.c'
        'src/fate/run_difficulty_menu.c' = 'diffmenu.c'
        'src/fate/run_audio_menu.c' = 'audmenu.c'
        'src/fate/run_control_limits_menu.c' = 'ctlmenu.c'
        'src/fate/audio_settings.c' = 'audset.c'
        'src/fate/audio_flags.c' = 'audflags.c'
        'src/fate/audio_levels.c' = 'audlevel.c'
        'src/fate/menus.c' = 'menuunit.c'
        'src/fate/trim_and_uppercase.c' = 'trimtext.c'
        'src/fate/game_menus.c' = 'gamemenu.c'
        'src/fate/menu_glyphs.c' = 'menugly.c'
        'src/fate/draw_status_banner.c' = 'statusbn.c'
        'src/fate/menu_render.c' = 'mnreturn.c'
        'src/fate/draw_menu_text.c' = 'menutext.c'
        'src/fate/draw_small_tile_text.c' = 'drawsml.c'
        'src/fate/menu_redraw.c' = 'menudraw.c'
        'src/fate/draw_intro_screen.c' = 'drawintr.c'
        'src/fate/draw_animated_intro.c' = 'animint.c'
        'src/fate/show_intro.c' = 'showintr.c'
        'src/fate/menusect.h' = 'menusect.h'
        'src/fate/advance_menu_animation.c' = 'menuanim.c'
        'src/fate/draw_menu_selection_marker.c' = 'mkrdraw.c'
        'src/fate/update_menu_selection.c' = 'menusel.c'
        'src/fate/cache_menu_tiles.c' = 'ctile.c'
        'src/fate/draw_menu_frame.c' = 'mnuframe.c'
        'src/fate/run_menu_loop.c' = 'menuloop.c'
        'src/fate/run_settings_menu.c' = 'setmenu.c'
        'src/fate/edit_save_slot_name.c' = 'savename.c'
        'src/fate/save_slot_preview.c' = 'svprev.c'
        'src/fate/save_menus.c' = 'savmenu.c'
        'src/fate/confirm_menu_action.c' = 'cfmact.c'
        'src/fate/mainmenu.c' = 'mainmenu.c'
        'src/fate/key_bindings.c' = 'keyunit.c'
        'src/fate/validate_key_binding.c' = 'keyvalid.c'
        'src/fate/confirm_reset_key_bindings.c' = 'cfmreset.c'
        'src/fate/run_key_binding_menu.c' = 'keybind.c'
        'src/fate/run_keyboard_settings.c' = 'keyset.c'
        'src/fate/keydata.h' = 'keydata.h'
        'src/fate/menuinit.h' = 'menuinit.h'
        'src/fate/bindmenu.h' = 'bindmenu.h'
        'src/fate/menurec.h' = 'menurec.h'
        'src/fate/menucall.h' = 'menucall.h'
        'src/fate/dosio.h' = 'dosio.h'
        'src/fate/saverow.h' = 'saverow.h'
        'experiments/conventional/menuhost.c' = 'menuhost.c'
        'experiments/conventional/386inite.asm' = '386inite.asm'
        'experiments/conventional/emu387.asm' = 'emu387.asm'
        'experiments/conventional/fchop.asm' = 'fchop.asm'
        'experiments/conventional/ini87386.asm' = 'ini87386.asm'
        'src/runtime/fchop.inc' = 'fchop.inc'
        'src/runtime/ini87386.inc' = 'ini87386.inc'
        'src/runtime/crtentry.inc' = 'crtentry.inc'
        'experiments/conventional/cstrt386.asm' = 'cstrt386.asm'
        'experiments/conventional/__stos.asm' = '__stos.asm'
        'src/runtime/rtfill.inc' = 'rtfill.inc'
        'experiments/conventional/stk386.asm' = 'stk386.asm'
        'src/runtime/hook387.c' = 'hook387.c'
        'src/runtime/fpu_startup.asm' = 'dosinite.asm'
        'experiments/conventional/menus.lst' = 'menus.lst'
        'experiments/conventional/menus.rsp' = 'menus.rsp'
    }
}
if ($Target -eq 'menus') {
    $sources = Get-MenuSources
}
function Get-PaletteSources {
    return @{
        'src/engine/bmouse.h' = 'bmouse.h'
        'src/engine/getmousevalues.c' = 'mouse.c'
        'src/fate/presentation_input.c' = 'presinp.c'
        'src/fate/palette_fade.c' = 'palfade.c'
        'src/fate/palfade.h' = 'palfade.h'
        'src/fate/palette_fade_tables.c' = 'fadetab.c'
        'src/fate/run_palette_fade.c' = 'fadeloop.c'
        'src/fate/palette_fade_start.c' = 'palstart.c'
        'src/fate/palette_fade_in_entry.c' = 'fadeinen.c'
        'src/fate/palette_adjust.c' = 'paladj.c'
        'src/fate/update_palette_fade.c' = 'fadeupd.c'
        'src/fate/vgapal.h' = 'vgapal.h'
        'src/fate/wait_vertical_retrace.c' = 'waitret.c'
        'src/fate/write_vga_palette.c' = 'vgapal.c'
        'experiments/conventional/palhost.c' = 'palhost.c'
    }
}
if ($Target -in 'palette', 'frontend') {
    $sources = Get-PaletteSources
    if ($Target -eq 'palette') {
        $sources['experiments/conventional/palette.rsp'] = 'palette.rsp'
    }
}
function Get-FrontSources {
    return @{
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/engine/getangle.c' = 'getangle.c'
        'src/engine/ksqrt.c' = 'ksqrt.c'
        'src/fate/animation_defaults.c' = 'animdefs.c'
        'src/fate/animation_prestep.c' = 'prestep.c'
        'src/fate/apply_video_mode.c' = 'applyvid.c'
        'src/fate/cd_audio.c' = 'cdaudio.c'
        'src/fate/command_line_help.c' = 'cmdhelp.c'
        'src/fate/dpmiregs.h' = 'dpmiregs.h'
        'src/fate/draw_weapon_overlay.c' = 'weapover.c'
        'src/fate/parse_startup_arguments.c' = 'launch.c'
        'src/fate/parse_video_mode.c' = 'vidparse.c'
        'src/fate/prompt_video_mode.c' = 'vidprmpt.c'
        'src/fate/setup_data.c' = 'setupdat.c'
        'src/fate/video_setup.c' = 'vidsetup.c'
        'src/fate/video_text.c' = 'vidtext.c'
        'src/fate/append_configuration_integer.c' = 'cfgins.c'
        'src/fate/append_configuration_section.c' = 'cfgapnd.c'
        'src/fate/append_configuration_value.c' = 'cfgapval.c'
        'src/fate/audio_attenuation.c' = 'audatten.c'
        'src/fate/audio_config.c' = 'audiocfg.c'
        'src/fate/audio_flags.c' = 'audflags.c'
        'src/fate/audio_levels.c' = 'audlevel.c'
        'src/fate/audio_pan.c' = 'audiopan.c'
        'src/fate/audio_settings.c' = 'audset.c'
        'src/fate/audio_shutdown.c' = 'audshut.c'
        'src/fate/audio_volume.c' = 'avol.c'
        'src/fate/cfgabi.h' = 'cfgabi.h'
        'src/fate/config_boolean_write.c' = 'cfgbool.c'
        'src/fate/config_close.c' = 'cfgclose.c'
        'src/fate/config_key.c' = 'cfgkey.c'
        'src/fate/config_open.c' = 'cfgopen.c'
        'src/fate/config_read.c' = 'cfgread.c'
        'src/fate/config_remove.c' = 'cfgrem.c'
        'src/fate/config_section.c' = 'cfgsect.c'
        'src/fate/config_value.c' = 'cfgcopy.c'
        'src/fate/configuration.c' = 'cfgunit.c'
        'src/fate/disabled_positioned_sound.c' = 'sndstub.c'
        'src/fate/dispatch_presentation.c' = 'dispres.c'
        'src/fate/dispatch_timing.c' = 'distime.c'
        'src/fate/dispatcher.c' = 'dispatch.c'
        'src/fate/dosio.h' = 'dosio.h'
        'src/fate/draw_status_text.c' = 'sttext.c'
        'src/fate/draw_view_border.c' = 'viewbdf.c'
        'src/fate/game_timer.c' = 'gametime.c'
        'src/fate/hex_digit.c' = 'hexdigit.c'
        'src/fate/hex_parse.c' = 'hexparse.c'
        'src/fate/initialize_game_audio.c' = 'audinit.c'
        'src/fate/initialize_sound_slots.c' = 'sndinit.c'
        'src/fate/interpolation.c' = 'interp.c'
        'src/fate/interpolation_draw.c' = 'intdraw.c'
        'src/fate/load_sound_archive.c' = 'sndindex.c'
        'src/fate/load_video_settings.c' = 'vidload.c'
        'src/fate/parse_configuration_integer.c' = 'cfgparse.c'
        'src/fate/play_sound.c' = 'playsnd.c'
        'src/fate/presentation_group.c' = 'presgrp.c'
        'src/fate/read_configuration_line.c' = 'cfgline.c'
        'src/fate/replace_configuration_value.c' = 'cfgnumb.c'
        'src/fate/sndslot.h' = 'sndslot.h'
        'src/fate/sound_stop.c' = 'sndstop.c'
        'src/fate/update_audio.c' = 'updaudio.c'
        'src/fate/video_settings_save.c' = 'vidset.c'
        'src/fate/video_settings.c' = 'vidcfg.c'
        'src/fate/viddefs.h' = 'viddefs.h'
        'src/fate/write_configuration_value.c' = 'cfgvalue.c'
        'src/runtime/far_move.c' = 'rtfmove.c'
        'experiments/conventional/fronthst.c' = 'fronthst.c'
        'src/runtime/rtput.h' = 'rtput.h'
        'src/runtime/format_sprintf.c' = 'fmtsp.c'
        'src/runtime/formatted_output.c' = 'printfmt.c'
        'src/runtime/format_engine.c' = 'prtf.c'
        'src/runtime/near_heap_growth.c' = 'grownear.c'
        'src/runtime/adjust_break.c' = 'sbrk386.c'
        'src/runtime/rtbreak.h' = 'rtbreak.h'
        'src/runtime/graphics_extended_mode.c' = 'grsvga.c'
        'src/runtime/graphics_cga.c' = 'grcga.c'
        'src/runtime/graphics_set_mode.c' = 'setmode.c'
        'src/runtime/pixregs.h' = 'pixregs.h'
        'src/runtime/graphics_adapter.c' = 'svgainfo.c'
        'src/runtime/graphics_monitor_type.c' = 'sysmtype.c'
        'src/runtime/graphics_text_modes.c' = 'setrows.c'
        'src/runtime/graphics_text_output.c' = 'outtext.c'
        'src/runtime/graphics_lines.c' = 'gclipwr.c'
        'src/runtime/graphics_span.c' = 'gspan.c'
        'src/runtime/graphics_clipping.c' = 'gclrect.c'
        'src/runtime/draw_text_character.c' = 'txtchr.c'
        'src/runtime/txtscrl.c' = 'txtscrl.c'
        'src/runtime/text_position.c' = 'txtpos.c'
        'src/runtime/text_color.c' = 'txtcolor.c'
        'src/runtime/get_text_window.c' = 'txtwind.c'
        'src/runtime/clear_screen.c' = 'txtclear.c'
        'src/runtime/display_cursor.c' = 'txtcurs.c'
        'src/runtime/graphics_line_kernel.c' = 'gkernel.c'
        'src/runtime/grstate.h' = 'grstate.h'
        'src/runtime/grdev.h' = 'grdev.h'
        'src/runtime/set_character_size.c' = 'chsize.c'
        'src/runtime/set_text_orientation.c' = 'txorient.c'
        'src/runtime/set_text_path.c' = 'txpath.c'
        'src/runtime/set_character_spacing.c' = 'chspace.c'
        'src/runtime/set_text_alignment.c' = 'txalign.c'
        'src/runtime/graphics_color.c' = 'gfxcolor.c'
        'src/runtime/background_color.c' = 'bkgcolor.c'
        'src/runtime/graphics_fill_pattern.c' = 'gfxfill.c'
        'src/runtime/find_legacy_palette_index.c' = 'oldpal.c'
        'src/runtime/get_drawing_action.c' = 'drawact.c'
        'src/runtime/graphics_block.c' = 'gfxblock.c'
        'src/runtime/set_graphics_clipping.c' = 'gsetclip.c'
        'src/runtime/graphics_device.c' = 'gfxdev.c'
        'src/runtime/viewport_bitmap_size.c' = 'vpbits.c'
        'src/runtime/replace_graphics_palette.c' = 'palrepl.c'
        'experiments/conventional/front.rsp' = 'front.rsp'
        'experiments/conventional/frtunits.rsp' = 'frtunits.rsp'
        'experiments/conventional/front.lst' = 'front.lst'
        'experiments/conventional/rtgraph.lst' = 'rtgraph.lst'
        'src/runtime/graphics_stack_limit.c' = 'grstack.c'
        'src/runtime/graphics_memory_windows.c' = 'gfxdos.c'
        'src/runtime/upload_bios_palette.c' = 'upal.c'
        'experiments/conventional/gstklowr.c' = 'gstklowr.c'
        'experiments/conventional/seginitr.c' = 'seginitr.c'
        'experiments/conventional/fast256r.c' = 'fast256r.c'
        'experiments/conventional/rtdos.lst' = 'rtdos.lst'
    }
}
if ($Target -eq 'frontend') {
    $sources += Get-FrontSources
}
if ($Target -eq 'native') {
    $sources = @{
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/dmul14.h' = 'dmul14.h'
        'src/engine/scale4.h' = 'scale4.h'
        'src/engine/bufbyte.h' = 'bufbyte.h'
        'src/engine/drawmaskwall.c' = 'maskdraw.c'
        'src/engine/clipinsideboxline.c' = 'clipline.c'
        'src/engine/rotatepoint.c' = 'rotpoint.c'
        'src/engine/wallfront.c' = 'walfrnt.c'
        'src/engine/plane_scan.c' = 'planes.c'
        'src/engine/transcol.c' = 'transcol.c'
        'src/engine/load_art_files.c' = 'loadart.c'
        'src/engine/screencapture.c' = 'scrncap.c'
        'src/engine/vgaport.h' = 'vgaport.h'
        'src/engine/ceilspr.c' = 'ceilspr.c'
        'src/engine/ceilscan.c' = 'ceilscan.c'
        'src/engine/ceilhl.c' = 'ceilhl.c'
        'src/engine/initialize_color_lookup.c' = 'palinit.c'
        'src/engine/setbrightness.c' = 'setbrigh.c'
        'src/engine/fillpolygon.c' = 'fillpoly.c'
        'src/engine/copytilepiece.c' = 'tilecopy.c'
        'src/engine/wall_push.c' = 'pushmove.c'
        'experiments/conventional/engunit.c' = 'engunit.c'
    }
}
if ($Target -eq 'editor') {
    $sources = @{
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/engine/drawline256.c' = 'line256.c'
        'src/engine/pixstore.h' = 'pixstore.h'
        'src/engine/drawline16.c' = 'line16.c'
        'src/engine/modes16.c' = 'modes16.c'
        'src/engine/vgaport.h' = 'vgaport.h'
        'src/engine/clear2dscreen.c' = 'clear2d.c'
        'src/engine/draw2dgrid.c' = 'grid2d.c'
        'src/engine/draw_2d_screen.c' = 'screen2d.c'
        'src/engine/printscreeninterrupt.c' = 'codehelp.c'
        'src/engine/editor_group.c' = 'editunit.c'
        'src/engine/editor16.c' = 'edvideo.c'
        'src/engine/lines.c' = 'lines.c'
        'experiments/conventional/edhost.c' = 'edhost.c'
        'experiments/conventional/editor.rsp' = 'editor.rsp'
    }
}
if ($Target -in 'slopes', 'geometry') {
    $sources = @{
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/scale4.h' = 'scale4.h'
        'src/engine/slpsqrt.h' = 'slpsqrt.h'
        'src/engine/slope_height.c' = 'slphgt.c'
        'src/engine/pallook.c' = 'pallook.c'
        'src/engine/animateoffs.c' = 'animate.c'
        'src/engine/grouscan.c' = 'grouscan.c'
        'experiments/conventional/returns.asm' = 'returns.asm'
        'experiments/conventional/slhost.c' = 'slhost.c'
    }
    if ($Target -eq 'geometry') {
        $sources += @{
            'src/engine/completemirror.c' = 'cmpmir.c'
            'experiments/conventional/mirret.asm' = 'mirret.asm'
            'src/engine/sectorofwall.c' = 'sectwall.c'
            'src/engine/alignslopes.c' = 'align.c'
            'src/engine/wall_projection.c' = 'wallproj.c'
            'experiments/conventional/geohost.c' = 'geohost.c'
            'experiments/conventional/geometry.rsp' = 'geometry.rsp'
        }
    } else {
        $sources['experiments/conventional/slopes.rsp'] = 'slopes.rsp'
    }
}
if ($Target -eq 'marks') {
    $orderedUnits = 'audglue', 'hmimark', 'tvnoop', 'audrefs', 'strstart'
    $sources = @{
        'src/runtime/audio_range_markers.c' = 'hmimark.c'
        'src/runtime/timer_vector_noop.c' = 'tvnoop.c'
        'experiments/conventional/audglue.asm' = 'audglue.asm'
        'experiments/conventional/audrefs.c' = 'audrefs.c'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/marks.rsp' = 'marks.rsp'
    }
}
if ($Target -eq 'joins') {
    $orderedUnits = 'rtleaf', 'rtirq', 'portio', 'sectpan', 'panset', 'panguard',
                    'panidx', 'actsect', 'pgeom', 'pgfields', 'pentry', 'pprefix',
                    'pptail', 'movrej', 'movsec', 'movcmp', 'movcwde', 'joincall',
                    'jd00', 'jd01', 'jd02', 'jd03', 'jd04', 'jd05',
                    'jd06', 'jd07', 'strstart'
    $sources = @{
        'src/runtime/library_helpers.c' = 'rtleaf.c'
        'src/runtime/dos_interrupt_helpers.c' = 'rtirq.c'
        'src/runtime/port_word_io.c' = 'portio.c'
        'src/fate/update_sector_panning.c' = 'sectpan.c'
        'src/fate/sector_activation.c' = 'actsect.c'
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/fate/doorreg.h' = 'doorreg.h'
        'src/fate/doorrec.h' = 'doorrec.h'
        'src/fate/player_geometry_motion.c' = 'pgeom.c'
        'src/fate/player_geometry_fields.c' = 'pgfields.c'
        'src/fate/player_motion_entry.c' = 'pentry.c'
        'src/fate/player_prefix_fields.c' = 'pprefix.c'
        'src/fate/player_prefix_tail_fields.c' = 'pptail.c'
        'src/fate/movement_reject_tag_store.c' = 'movrej.c'
        'src/fate/movement_read_sprite_sector.c' = 'movsec.c'
        'src/fate/movement_compare_sector_registers.c' = 'movcmp.c'
        'src/fate/movement_sign_extend_short.c' = 'movcwde.c'
        'experiments/conventional/joincall.asm' = 'joincall.asm'
        'experiments/conventional/joindata.asm' = 'joindata.asm'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/joins.rsp' = 'joins.rsp'
    }
}
if ($Target -eq 'panel') {
    $orderedUnits = 'ivpanel', 'ivaction', 'ivcells', 'ivgroups', 'ivmasks', 'ivarrows',
                    'invpan', 'invscrl', 'invgrid', 'invdraw', 'invdrop', 'invpick',
                    'pathmove', 'mvlimit', 'mvprobe', 'mvturn', 'mvoff', 'mnhgtadd',
                    'pnlcall', 'pd00', 'pd01', 'pd02', 'pd03', 'pd04',
                    'pd05', 'pd06', 'pd07', 'strstart'
    $sources = @{
        'src/fate/inventory_panel.c' = 'ivpanel.c'
        'src/fate/inventory_panel_setup.c' = 'invpan.c'
        'src/fate/inventory_panel_scroll.c' = 'invscrl.c'
        'src/fate/inventory_panel_grid.c' = 'invgrid.c'
        'src/fate/inventory_panel_render.c' = 'invdraw.c'
        'src/fate/inventory_panel_drop.c' = 'invdrop.c'
        'src/fate/inventory_panel_pickup.c' = 'invpick.c'
        'src/fate/sprite_path_motion.c' = 'pathmove.c'
        'src/fate/path_motion_offset.c' = 'mvoff.c'
        'src/fate/menu_height_additions.c' = 'mnhgtadd.c'
        'experiments/conventional/pnlcall.asm' = 'pnlcall.asm'
        'experiments/conventional/pnldata.asm' = 'pnldata.asm'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/panel.rsp' = 'panel.rsp'
    }
}
if ($Target -eq 'display') {
    $orderedUnits = 'entdraw', 'menurwy', 'mnplain', 'mnstep', 'mncenter', 'mnslider',
                    'mnspace', 'mntoggle', 'mnright', 'mnrowadv', 'mnhgtsum', 'mntgrght',
                    'mnframe', 'mnreturn', 'mnfocus', 'mnswitch', 'mnbar', 'mnlabel',
                    'mnloop', 'frcamera', 'frselect', 'frover', 'frviews', 'frcheck',
                    'rhud', 'rview', 'rviewfld', 'vwzfld', 'vport', 'vpcase',
                    'closehit', 'rfinish', 'rmid', 'rsetup', 'rcamera', 'rcamfld',
                    'rangle', 'rangsum', 'rselect', 'rworld', 'rtimed', 'rparam',
                    'rclip', 'rweapon', 'rlisten', 'rsector', 'rlfinish', 'viewcall',
                    'vd00', 'vd01', 'vd02', 'vd03', 'vd04', 'vd05',
                    'vd06', 'vd07', 'vd08', 'vd09', 'strstart'
    $sources = @{
        'src/fate/draw_menu_entries.c' = 'entdraw.c'
        'src/fate/menu_row_layout.c' = 'menurwy.c'
        'src/fate/menu_plain_row.c' = 'mnplain.c'
        'src/fate/menu_plain_row_step.c' = 'mnstep.c'
        'src/fate/menu_center_row.c' = 'mncenter.c'
        'src/fate/menu_slider_row.c' = 'mnslider.c'
        'src/fate/menu_slider_spacing.c' = 'mnspace.c'
        'src/fate/menu_toggle_row.c' = 'mntoggle.c'
        'src/fate/menu_right_row.c' = 'mnright.c'
        'src/fate/menu_row_advance.c' = 'mnrowadv.c'
        'src/fate/menu_height_prepass.c' = 'mnhgtsum.c'
        'src/fate/menu_toggle_right.c' = 'mntgrght.c'
        'src/fate/menu_entries_frame_model.c' = 'mnframe.c'
        'src/fate/menu_render.c' = 'mnreturn.c'
        'src/fate/draw_menu_text.c' = 'menutext.c'
        'src/fate/draw_small_tile_text.c' = 'drawsml.c'
        'src/fate/menu_redraw.c' = 'menudraw.c'
        'src/fate/draw_intro_screen.c' = 'drawintr.c'
        'src/fate/draw_animated_intro.c' = 'animint.c'
        'src/fate/menusect.h' = 'menusect.h'
        'src/fate/show_intro.c' = 'showintr.c'
        'src/fate/menurec.h' = 'menurec.h'
        'src/fate/render_gameplay_frame.c' = 'frcamera.c'
        'src/fate/render_gameplay_hud.c' = 'rhud.c'
        'src/fate/render_gameplay_view.c' = 'rview.c'
        'src/fate/render_gameplay_view_fields.c' = 'rviewfld.c'
        'src/fate/render_gameplay_viewport.c' = 'vport.c'
        'src/fate/viewport_case_values.c' = 'vpcase.c'
        'src/fate/render_gameplay_close_hit.c' = 'closehit.c'
        'src/fate/render_gameplay_finish.c' = 'rfinish.c'
        'src/fate/render_gameplay_middle.c' = 'rmid.c'
        'src/fate/render_gameplay_setup.c' = 'rsetup.c'
        'src/fate/render_gameplay_coordinates.c' = 'rcamera.c'
        'src/fate/render_camera_z_fields.c' = 'rcamfld.c'
        'src/fate/render_gameplay_angle.c' = 'rangle.c'
        'src/fate/render_camera_angle_sum.c' = 'rangsum.c'
        'src/fate/render_gameplay_selection.c' = 'rselect.c'
        'src/fate/render_gameplay_world.c' = 'rworld.c'
        'src/fate/render_gameplay_timed.c' = 'rtimed.c'
        'src/fate/render_gameplay_player_parameter.c' = 'rparam.c'
        'src/fate/render_overlay_clip.c' = 'rclip.c'
        'src/fate/render_gameplay_weapon.c' = 'rweapon.c'
        'src/fate/render_listener_rank.c' = 'rlisten.c'
        'src/fate/render_sector_visibility.c' = 'rsector.c'
        'src/fate/render_listener_finish.c' = 'rlfinish.c'
        'experiments/conventional/viewcall.asm' = 'viewcall.asm'
        'experiments/conventional/viewdata.asm' = 'viewdata.asm'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/display.rsp' = 'display.rsp'
    }
}
if ($Target -eq 'missiles') {
    $orderedUnits = 'startseq', 'seqmove', 'playproj', 'ppstore', 'pporig', 'pptrace',
                    'ppsector', 'ppaim', 'encexit', 'enclatch', 'actreset', 'encspawn',
                    'encbyte', 'pathtarg', 'ptrace', 'preload', 'pcache', 'ptidx',
                    'movphys', 'mpkick', 'mpfall', 'mpwall', 'mploop', 'mpfloor',
                    'heldspr', 'heldproj', 'helddx', 'actshot', 'apaim', 'apfloor',
                    'apcall', 'shotcall', 'sm00', 'sm01', 'sm02', 'sm03',
                    'sm04', 'sm05', 'sm06', 'sm07', 'sm08', 'strstart'
    $sources = @{
        'src/fate/start_sequence.c' = 'startseq.c'
        'src/fate/seqctx.h' = 'seqctx.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/fate/objseq.h' = 'objseq.h'
        'src/fate/player_projectile.c' = 'playproj.c'
        'src/fate/copybuf.h' = 'copybuf.h'
        'src/fate/encounter_exit.c' = 'encexit.c'
        'src/fate/encstate.h' = 'encstate.h'
        'src/fate/trigger.h' = 'trigger.h'
        'src/fate/encounter_actor_reset.c' = 'actreset.c'
        'src/fate/encounter_spawn.c' = 'encspawn.c'
        'src/fate/encounter_byte.c' = 'encbyte.c'
        'src/fate/sprite_path_target.c' = 'pathtarg.c'
        'src/fate/path_target_waypoint_index.c' = 'ptidx.c'
        'src/fate/moving_sprite_physics.c' = 'movphys.c'
        'src/fate/mouse_held_sprite.c' = 'heldspr.c'
        'src/fate/actor_projectile.c' = 'actshot.c'
        'experiments/conventional/shotcall.asm' = 'shotcall.asm'
        'experiments/conventional/shotdata.asm' = 'shotdata.asm'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/missiles.rsp' = 'missiles.rsp'
    }
}
if ($Target -eq 'mapload') {
    $orderedUnits = 'boardset', 'bsslots', 'bsdepth', 'bswalls', 'bscenter', 'bsmode',
                    'bsheight', 'bsangle', 'destload', 'destavg', 'destaxis', 'destcopy',
                    'desttags', 'panreg', 'interp', 'maphost', 'bm00', 'bm01',
                    'bm02', 'bm03', 'bm04', 'bm05', 'bm06', 'bm07',
                    'bm08', 'bm09', 'bm10', 'strstart'
    $sources = @{
        'src/fate/board_setup.c' = 'boardset.c'
        'src/fate/board_loader.c' = 'destload.c'
        'src/fate/pan_sector_registration.c' = 'panreg.c'
        'src/fate/interpolation.c' = 'interp.c'
        'src/fate/boardmap.h' = 'boardmap.h'
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/fate/syncin.h' = 'syncin.h'
        'src/fate/doorreg.h' = 'doorreg.h'
        'src/fate/doorrec.h' = 'doorrec.h'
        'src/fate/copybuf.h' = 'copybuf.h'
        'experiments/conventional/maphost.asm' = 'maphost.asm'
        'experiments/conventional/mapstate.asm' = 'mapstate.asm'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/mapload.rsp' = 'mapload.rsp'
    }
}
if ($Target -eq 'actors') {
    $orderedUnits = 'actdisp', 'actcomm', 'act1m1', 'act1turn', 'act1time', 'act1tile',
                    'act1strf', 'act1sid', 'act1m2', 'act1step', 'act1aim', 'act2m1',
                    'act2side', 'act2clk', 'act2walk', 'act2ang', 'act2m2', 'act2aim',
                    'act2z', 'ptrl23', 'ptrl24', 'ptrl25', 'ptrl15', 'ptrl14',
                    'ptrl13', 'ptrl16', 'actmove', 'randcrt', 'ksqrt', 'getangle',
                    'intabs', 'labs', 'acthost', 'actworld', 'strstart'
    $sources = @{
        'src/fate/actor_dispatch.c' = 'actdisp.c'
        'src/fate/actor_common.c' = 'actcomm.c'
        'src/fate/actor_profile_one_mode_one.c' = 'act1m1.c'
        'src/fate/actor_profile_one_sidestep_slice.c' = 'act1sid.c'
        'src/fate/actor_profile_one_mode_two.c' = 'act1m2.c'
        'src/fate/actor_profile_two_mode_one.c' = 'act2m1.c'
        'src/fate/actor_profile_two_mode_two.c' = 'act2m2.c'
        'src/fate/actor_patrol.c' = 'patrol.c'
        'src/fate/actor_movement.c' = 'actmove.c'
        'src/engine/ksqrt.c' = 'ksqrt.c'
        'src/engine/getangle.c' = 'getangle.c'
        'src/runtime/random.c' = 'randcrt.c'
        'src/runtime/integer_abs.c' = 'intabs.c'
        'src/runtime/labs.c' = 'labs.c'
        'src/fate/boardids.h' = 'boardids.h'
        'src/fate/boardini.h' = 'boardini.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/engine/bgeom.h' = 'bgeom.h'
        'experiments/conventional/acthost.asm' = 'acthost.asm'
        'experiments/conventional/actworld.asm' = 'actworld.asm'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/actors.rsp' = 'actors.rsp'
    }
}
if ($Target -eq 'sectors') {
    $orderedUnits = 'puzact', 'sectpuz', 'actsect', 'actframe', 'anim', 'interp', 'neighz',
                    'krand', 'labs', 'doorhost', 'doorwrld', 'strstart'
    $sources = @{
        'src/fate/level_sector_puzzle.c' = 'sectpuz.c'
        'src/fate/sector_activation.c' = 'actsect.c'
        'src/fate/animation.c' = 'anim.c'
        'src/fate/interpolation.c' = 'interp.c'
        'src/fate/doorreg.h' = 'doorreg.h'
        'src/fate/doorrec.h' = 'doorrec.h'
        'src/fate/trigger.h' = 'trigger.h'
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/engine/neighbor_height.c' = 'neighz.c'
        'src/engine/krand.c' = 'krand.c'
        'src/runtime/labs.c' = 'labs.c'
        'experiments/conventional/doorhost.asm' = 'doorhost.asm'
        'experiments/conventional/doorwrld.asm' = 'doorwrld.asm'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/sectors.rsp' = 'sectors.rsp'
    }
}
if ($Target -eq 'players') {
    $orderedUnits = 'pvpose', 'pactiv', 'pweap', 'krand', 'labs', 'plframe', 'plworld', 'strstart',
                    'pmotion', 'pturn', 'walkhost'
    $sources = @{
        'src/fate/player_motion.c' = 'pmotion.c'
        'src/fate/player_turn.c' = 'pturn.c'
        'experiments/conventional/walkhost.asm' = 'walkhost.asm'
        'experiments/conventional/motion.rsp' = 'motion.rsp'
        'src/fate/player_vertical_pose.c' = 'pvpose.c'
        'src/fate/player_activation_motion.c' = 'pactiv.c'
        'src/fate/player_weapon_tail.c' = 'pweap.c'
        'src/fate/plgeom.h' = 'plgeom.h'
        'src/engine/krand.c' = 'krand.c'
        'src/runtime/labs.c' = 'labs.c'
        'experiments/conventional/plworld.asm' = 'plworld.asm'
        'experiments/conventional/plframe.asm' = 'plframe.asm'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/players.rsp' = 'players.rsp'
    }
}
if ($Target -eq 'numeric') {
    $orderedUnits = 'rtdiv', 'fltint', 'flttrunc', 'u32float', 'i32float', 'fltwiden', 'fltedge', 'strstart'
    $sources = @{
        'src/runtime/signed_division.c' = 'rtdiv.c'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/numeric.rsp' = 'numeric.rsp'
    }
}
if ($Target -eq 'strings') {
    $orderedUnits = 'rtstrcpy', 'rtstrlen', 'rtmemst', 'rtatoi', 'rtitoa', 'rtmemmv',
                    'rtstric', 'asciiup', 'rtfill', 'rtstrupr', 'strfind', 'rttok',
                    'rtfmove', 'rtmemcpy', 'rtfmemcp', 'rtncpy', 'rtncmp', 'rtctype',
                    'delimmap', 'rtltoa', 'rtnicmp', 'rtstrchr', 'strstart'
    $sources = @{
        'src/runtime/strcpy.c' = 'rtstrcpy.c'
        'src/runtime/string_length.c' = 'rtstrlen.c'
        'src/runtime/fill_memory.c' = 'rtmemst.c'
        'src/runtime/atoi.c' = 'rtatoi.c'
        'src/runtime/itoa.c' = 'rtitoa.c'
        'src/runtime/move_memory.c' = 'rtmemmv.c'
        'src/runtime/compare_ascii_case.c' = 'rtstric.c'
        'src/runtime/ascii_uppercase.c' = 'asciiup.c'
        'src/runtime/strupr.c' = 'rtstrupr.c'
        'src/runtime/strstr.c' = 'strfind.c'
        'src/runtime/tokenize.c' = 'rttok.c'
        'src/runtime/far_move.c' = 'rtfmove.c'
        'src/runtime/memory_copy.c' = 'rtmemcpy.c'
        'src/runtime/far_memory_copy.c' = 'rtfmemcp.c'
        'src/runtime/strncpy.c' = 'rtncpy.c'
        'src/runtime/strncmp.c' = 'rtncmp.c'
        'src/runtime/character_types.c' = 'rtctype.c'
        'src/runtime/delimiter_map.c' = 'delimmap.c'
        'src/runtime/ltoa.c' = 'rtltoa.c'
        'src/runtime/compare_ascii_case_n.c' = 'rtnicmp.c'
        'src/runtime/find_character.c' = 'rtstrchr.c'
        'src/runtime/rtctype.h' = 'rtctype.h'
        'src/runtime/rtdigits.h' = 'rtdigits.h'
        'experiments/conventional/strstart.asm' = 'strstart.asm'
        'experiments/conventional/strings.rsp' = 'strings.rsp'
    }
    if ($Watcom95) {
        $orderedUnits = @('cat95') + $orderedUnits
        $sources['src/runtime/strcat95.c'] = 'cat95.c'
    }
}
if ($Target -eq 'streams') {
    $orderedUnits = 'openflag', 'rtdoopen', 'rtclose', 'rtfread', 'rtfclose', 'rttmp', 'rtdocls', 'rtfwrite',
                    'nearmal', 'rtmemst', 'rtopen', 'rtlseek', 'rtread', 'dosfree', 'clthunk', 'rtwrite',
                    'asciiup', 'rtfill', 'stdwrap', 'rtgetch', 'segread', 'dosint', 'rtfmove', 'dosacc', 'rtflen',
                    'asciilow', 'errno', 'alstream', 'rtrecycl', 'rtfseek', 'strmbuf', 'rawread', 'rtfgetc',
                    'pspsel', 'rtflush', 'cldesc', 'remove', 'rtfputc', 'isatty', 'doserrno', 'iomode', 'rtstack',
                    'dosframe', 'erraddr', 'rttell', 'conread', 'dwrite', 'dosunlnk', 'dosio', 'dossstat',
                    'iohost', 'errvals', 'dosdesc', 'heapvars'
    $sources = @{
        'src/runtime/parse_stdio_mode.c' = 'openflag.c'
        'src/runtime/open_stdio_stream.c' = 'rtdoopen.c'
        'src/runtime/close_file.c' = 'rtclose.c'
        'src/runtime/stdio_read_items.c' = 'rtfread.c'
        'src/runtime/stdio_close.c' = 'rtfclose.c'
        'src/runtime/make_temporary_filename.c' = 'rttmp.c'
        'src/runtime/close_stream_resources.c' = 'rtdocls.c'
        'src/runtime/stdio_write_items.c' = 'rtfwrite.c'
        'src/runtime/seek_dos_descriptor.c' = 'rtlseek.c'
        'src/runtime/open_file.c' = 'rtopen.c'
        'src/runtime/read_descriptor.c' = 'rtread.c'
        'src/runtime/close_handle.c' = 'clthunk.c'
        'src/runtime/write_descriptor.c' = 'rtwrite.c'
        'src/runtime/stack_available.c' = 'rtstack.c'
        'src/runtime/ascii_uppercase.c' = 'asciiup.c'
        'src/runtime/stdio_helpers.c' = 'stdwrap.c'
        'src/runtime/ascii_lowercase.c' = 'asciilow.c'
        'src/runtime/errno.c' = 'errno.c'
        'src/runtime/allocate_stream.c' = 'alstream.c'
        'src/runtime/recycle_stream.c' = 'rtrecycl.c'
        'src/runtime/seek_stream.c' = 'rtfseek.c'
        'src/runtime/allocate_stream_buffer.c' = 'strmbuf.c'
        'src/runtime/stdio_read_character.c' = 'rtfgetc.c'
        'src/runtime/get_psp_selector.c' = 'pspsel.c'
        'src/runtime/flush_stream.c' = 'rtflush.c'
        'src/runtime/stdio_write_character.c' = 'rtfputc.c'
        'src/runtime/dos_errno.c' = 'doserrno.c'
        'src/runtime/error_addresses.c' = 'erraddr.c'
        'src/runtime/tell_descriptor.c' = 'rttell.c'
        'src/runtime/dos_stream_write.c' = 'dwrite.c'
        'src/runtime/getch.c' = 'rtgetch.c'
        'src/runtime/file_length.c' = 'rtflen.c'
        'src/runtime/read_descriptor_raw.c' = 'rawread.c'
        'src/runtime/close_descriptor.c' = 'cldesc.c'
        'src/runtime/remove.c' = 'remove.c'
        'src/runtime/detect_dos_device.c' = 'isatty.c'
        'src/runtime/dos_descriptor_mode.c' = 'iomode.c'
        'src/runtime/read_console_character.c' = 'conread.c'
        'src/runtime/remove_dos_file.c' = 'dosunlnk.c'
        'src/runtime/near_malloc.c' = 'nearmal.c'
        'src/runtime/dos_free.c' = 'dosfree.c'
        'src/runtime/fill_memory.c' = 'rtmemst.c'
        'src/runtime/near_heap_defaults.c' = 'heapvars.c'
        'src/runtime/heapreg.h' = 'heapreg.h'
        'src/runtime/dos_descriptor_defaults.c' = 'dosdesc.c'
        'src/runtime/dosmode.h' = 'dosmode.h'
        'src/runtime/doskey.h' = 'doskey.h'
        'src/runtime/dos_errno_values.c' = 'errvals.c'
        'src/runtime/refill_stream_buffer.c' = 'rtfillb.c'
        'src/runtime/seek_within_buffer.c' = 'bufseek.c'
        'src/runtime/rtstream.h' = 'rtstream.h'
        'src/fate/dpmiregs.h' = 'dpmiregs.h'
        'src/runtime/segread.c' = 'segread.c'
        'src/runtime/dos_interrupt.c' = 'dosint.c'
        'src/runtime/dos_access.c' = 'dosacc.c'
        'src/runtime/dos_search_status.c' = 'dossstat.c'
        'src/runtime/dosio.inc' = 'dosio.inc'
        'src/runtime/dosframe.inc' = 'dosframe.inc'
        'src/runtime/far_move.c' = 'rtfmove.c'
        'experiments/conventional/dosio.asm' = 'dosio.asm'
        'experiments/conventional/dosframe.asm' = 'dosframe.asm'
        'experiments/conventional/iohost.c' = 'iohost.c'
        'experiments/conventional/streams.rsp' = 'streams.rsp'
    }
    $bindings = if ($Watcom95) { 'write95.rsp' } else { 'write105.rsp' }
    $sources["experiments/conventional/$bindings"] = 'write.rsp'
}
if ($Watcom95) {
    $pins = Get-Content -LiteralPath (Join-Path $root 'tools/data/watcom95-compiler.json') -Raw |
        ConvertFrom-Json
    New-Item -ItemType Directory -Path (Join-Path $stage 'bin95') | Out-Null
    foreach ($path in 'binw/wcc386.exe', 'binw/dos4gw.exe') {
        $dest = 'bin95/' + [IO.Path]::GetFileName($path)
        Copy-PinnedInput (Join-Path $Watcom95 $path) $dest $pins.$path
    }
}
if ($Target -in 'strings', 'streams') {
    $sources['src/runtime/rtfill.inc'] = 'rtfill.inc'
    $sources['experiments/conventional/rtfill.asm'] = 'rtfill.asm'
}
if ($Target -eq 'scripts') {
    $orderedUnits = 'lvlstub', 'boards', 'brdsp', 'boardact', 'numboard', 'adjpstat',
                   'prjhit', 'floupd', 'telterm', 'savboard', 'gamup', 'actdisp', 'actcomm',
                   'ptrl23', 'ptrl24', 'ptrl25', 'ptrl15', 'ptrl14', 'ptrl13', 'ptrl16', 'actmove',
                   'panreg', 'advance', 'sprmake', 'sprdefs',
                   'inside', 'updsect', 'krand', 'ksqrt', 'getangle', 'statadj', 'randcrt', 'intabs',
                   'actstate', 'termdata', 'modtext', 'seqtexts', 'chgtext', 'acttext',
                   'loadtext', 'hlttext', 'scrhost'
    $sources = @{
        'src/fate/empty_game_hooks.c' = 'lvlstub.c'
        'src/fate/level_scripts.c' = 'boards.c'
        'src/fate/level_script_board_5.c' = 'board5.c'
        'src/fate/level_script_board_7.c' = 'board7.c'
        'src/fate/level_script_dispatch.c' = 'brdsp.c'
        'src/fate/restore_board_actor_sprites.c' = 'boardact.c'
        'src/fate/copybuf.h' = 'copybuf.h'
        'src/fate/game_error.c' = 'gamerr.c'
        'src/fate/numbered_board_loader.c' = 'numboard.c'
        'src/fate/adjust_player_status.c' = 'adjpstat.c'
        'src/fate/actor_initial_state.c' = 'actstate.c'
        'src/fate/boardids.h' = 'boardids.h'
        'src/fate/boardini.h' = 'boardini.h'
        'src/fate/actstate.h' = 'actstate.h'
        'src/fate/acttempl.h' = 'acttempl.h'
        'src/engine/inside.c' = 'inside.c'
        'src/engine/updatesector.c' = 'updsect.c'
        'src/engine/krand.c' = 'krand.c'
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/fate/projectile_hit.c' = 'prjhit.c'
        'src/fate/projectile_update.c' = 'projup.c'
        'src/fate/float_sprite_update.c' = 'floupd.c'
        'src/fate/float_sprite_spawn.c' = 'floatnew.c'
        'src/fate/teleport_terminals.c' = 'telterm.c'
        'src/fate/save_board_sprites.c' = 'savboard.c'
        'src/fate/discard_board_sprites.c' = 'disboard.c'
        'src/fate/gameplay_update.c' = 'gamup.c'
        'src/fate/doorreg.h' = 'doorreg.h'
        'src/fate/doorrec.h' = 'doorrec.h'
        'src/fate/actor_dispatch.c' = 'actdisp.c'
        'src/fate/actor_common.c' = 'actcomm.c'
        'src/fate/actor_patrol.c' = 'patrol.c'
        'src/fate/actor_movement.c' = 'actmove.c'
        'src/engine/getangle.c' = 'getangle.c'
        'src/runtime/integer_abs.c' = 'intabs.c'
        'src/fate/adjust_status_value.c' = 'statadj.c'
        'src/engine/ksqrt.c' = 'ksqrt.c'
        'src/runtime/random.c' = 'randcrt.c'
        'src/fate/pan_sector_registration.c' = 'panreg.c'
        'src/fate/advance_sequences.c' = 'advance.c'
        'src/fate/seqctx.h' = 'seqctx.h'
        'src/fate/objseq.h' = 'objseq.h'
        'src/fate/sprite_creation.c' = 'sprmake.c'
        'src/fate/append_sprite_event.c' = 'event.c'
        'src/fate/lookup_record_value.c' = 'lookup.c'
        'src/fate/lookup_type_index.c' = 'type.c'
        'src/fate/record_lookups.c' = 'reclook.c'
        'src/fate/spawn_template_sprite.c' = 'spawn.c'
        'src/fate/sprtmpl.h' = 'sprtmpl.h'
        'src/fate/interaction_sprite_templates.c' = 'sprdefs.c'
        'src/fate/terminal_and_inventory_defaults.c' = 'termdata.c'
        'src/fate/terminal.h' = 'terminal.h'
        'src/fate/levmods.h' = 'levmods.h'
        'src/fate/level_modification_strings.c' = 'modtext.c'
        'src/fate/sequence_messages.c' = 'seqtexts.c'
        'src/fate/level_board_transition_messages.c' = 'chgtext.c'
        'src/fate/restore_actor_message.c' = 'acttext.c'
        'src/fate/board_loader_messages.c' = 'loadtext.c'
        'src/fate/player_health_messages.c' = 'hlttext.c'
        'experiments/conventional/scrhost.c' = 'scrhost.c'
        'experiments/conventional/scripts.rsp' = 'scripts.rsp'
    }
}
if ($Target -eq 'paths') {
    $sources = @{
        'src/fate/sprite_path_initializers.c' = 'brdpath.c'
        'src/fate/sprite_navigation_data.c' = 'navdata.c'
        'src/fate/navdata.h' = 'navdata.h'
        'src/fate/navtypes.h' = 'navtypes.h'
        'src/fate/route_sectors.c' = 'routesec.c'
        'src/fate/routes.h' = 'routes.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'experiments/conventional/rtehost.c' = 'rtehost.c'
        'experiments/conventional/routes.rsp' = 'routes.rsp'
        'experiments/conventional/pathhost.c' = 'pathhost.c'
        'experiments/conventional/paths.rsp' = 'paths.rsp'
    }
}
if ($Target -in 'defaults', 'updates') {
    $sources = @{
        'src/fate/initialize_board_actors.c' = 'actinit.c'
        'src/fate/init_object_sequences.c' = 'initseq.c'
        'src/fate/crushers.c' = 'crushers.c'
        'src/fate/crush.h' = 'crush.h'
        'src/fate/flatten_sprite.c' = 'flatsp.c'
        'src/fate/crush_view.c' = 'crushvw.c'
        'src/fate/advance_animation.c' = 'animstep.c'
        'src/fate/animation.c' = 'anim.c'
        'src/fate/animation_prestep.c' = 'prestep.c'
        'src/fate/interpolation.c' = 'interp.c'
        'src/fate/adjust_status_value.c' = 'statadj.c'
        'src/fate/boardini.h' = 'boardini.h'
        'src/fate/objseq.h' = 'objseq.h'
        'experiments/conventional/inithost.c' = 'inithost.c'
        'experiments/conventional/defaults.lst' = 'defaults.lst'
        'experiments/conventional/defaults.rsp' = 'defaults.rsp'
    }
    if ($Target -eq 'updates') {
        $sources += @{
            'src/runtime/rtstream.h' = 'rtstream.h'
            'src/runtime/dos_interrupt_vectors.c' = 'd_getvec.c'
            'src/runtime/set_interrupt_vector.c' = 'd_setvec.c'
            'src/runtime/format_stream.c' = 'fprtf.c'
            'src/runtime/float_fallback.c' = 'noefgfmt.c'
            'src/runtime/fatal_error.c' = 'xmsg.c'
            'src/fate/sprite_interaction.c' = 'pickup.c'
            'src/fate/weapon_animation.c' = 'wanim.c'
            'src/fate/animrow.h' = 'animrow.h'
            'src/fate/sprite_view.c' = 'sprview.c'
            'src/fate/tagcode.c' = 'tagcode.c'
            'src/fate/dispatch_hit_event.c' = 'hitdisp.c'
            'src/fate/game_input.c' = 'gamekeys.c'
            'src/fate/rotate_network_lead_player.c' = 'netlead.c'
            'src/fate/syncin.h' = 'syncin.h'
            'src/fate/install_keyboard_interrupt.c' = 'kbdinst.c'
            'src/fate/restore_keyboard_interrupt.c' = 'kbdrest.c'
            'src/fate/kbdvect.h' = 'kbdvect.h'
            'src/fate/keyboard_interrupt.c' = 'kbdirq.c'
            'src/fate/sectors_share_portal.c' = 'sectport.c'
            'src/engine/bgeom.h' = 'bgeom.h'
            'src/fate/animation_defaults.c' = 'animdefs.c'
            'src/fate/level_animation_data.c' = 'framedat.c'
            'src/fate/initialize_board_entry.c' = 'boardent.c'
            'src/fate/run_recorded_session.c' = 'playrec.c'
            'src/fate/input_snapshot.c' = 'inpsnap.c'
            'src/fate/initialize_board_sprite_state.c' = 'boardvp.c'
            'src/fate/find_spawn_position.c' = 'spawnpos.c'
            'src/fate/resolve_teleport_destination.c' = 'telepdst.c'
            'src/fate/teleport_sprite.c' = 'telepspr.c'
            'src/fate/copybuf.h' = 'copybuf.h'
            'src/fate/initialize_ripple_tables.c' = 'ripinit.c'
            'src/fate/animate_ripple_texture.c' = 'ripflow.c'
            'src/fate/interaction_configuration.c' = 'cfgdata.c'
            'src/engine/frame_timing.c' = 'frmtime.c'
            'src/engine/buildmsg.h' = 'buildmsg.h'
            'src/engine/video_messages.c' = 'vidmsgs.c'
            'src/engine/inside.c' = 'inside.c'
            'src/engine/updatesector.c' = 'updsect.c'
            'src/runtime/random.c' = 'randcrt.c'
            'src/fate/save_game.c' = 'svgame.c'
            'src/fate/save_game_strings.c' = 'svtext.c'
            'src/fate/svtext.h' = 'svtext.h'
            'src/fate/svfields.h' = 'svfields.h'
            'src/fate/trigger.h' = 'trigger.h'
            'src/fate/doorreg.h' = 'doorreg.h'
            'src/fate/doorrec.h' = 'doorrec.h'
            'src/fate/sprtmpl.h' = 'sprtmpl.h'
            'src/fate/interaction_sprite_templates.c' = 'sprdefs.c'
            'src/fate/actor_initial_state.c' = 'actstate.c'
            'src/fate/actstate.h' = 'actstate.h'
            'src/fate/acttempl.h' = 'acttempl.h'
            'src/engine/bsprite.h' = 'bsprite.h'
            'src/engine/initspritelists.c' = 'initspr.c'
            'src/engine/spritelists.c' = 'sprlists.c'
            'src/engine/spriteinsert.c' = 'insert.c'
            'src/engine/spritechange.c' = 'sprchang.c'
            'src/engine/ksqrt.c' = 'ksqrt.c'
            'src/engine/krecip.c' = 'krecip.c'
            'experiments/conventional/mirret.asm' = 'mirret.asm'
            'experiments/conventional/svhost.c' = 'svhost.c'
            'src/engine/clipinsidebox.c' = 'clbox.c'
            'src/engine/getangle.c' = 'getangle.c'
            'src/engine/krand.c' = 'krand.c'
            'experiments/conventional/uphost.c' = 'uphost.c'
            'experiments/conventional/updates.lst' = 'updates.lst'
            'experiments/conventional/updates.rsp' = 'updates.rsp'
        }
    }
}
if ($Target -eq 'pcm') {
    $sources = @{
        'experiments/conventional/pcmhost.c' = 'pcmhost.c'
        'experiments/conventional/pcm.rsp' = 'pcm.rsp'
    }
    if ($SosLibrary) {
        $hash = (Get-FileHash -LiteralPath $SosLibrary -Algorithm SHA256).Hash
        if ($hash -notin '284d392503609b21753b74c78d0ca5cee6ecf14694d55a8e9f0c239c5d164aa3',
                        '9b6aa90d6e3eee26678bf10c2403ac42ed54aab3a401f60aefaf8427c151b161') {
            throw 'Unrecognized SOSW1CR.LIB for the optional mixer comparison.'
        }
        Copy-PinnedInput $SosLibrary 'sosw1cr.lib' $hash
        $sources['experiments/conventional/pcmsos.rsp'] = 'pcmsos.rsp'
    }
}
if ($Target -in 'gamecore', 'startup') {
    $sources = @{
        'src/fate/main_cleanup.c' = 'maincln.c'
        'src/fate/main.c' = 'fatemain.c'
        'src/fate/startup_group.c' = 'startgrp.c'
        'src/fate/restore_level_modifications.c' = 'levrest.c'
        'src/fate/save_level_modifications.c' = 'levsave.c'
        'src/fate/proximity_sprites.c' = 'proxupd.c'
        'src/fate/sprite_sequence_state.c' = 'sprseq.c'
        'src/fate/player_distance.c' = 'plyrdist.c'
        'src/fate/status_panel.c' = 'statpan.c'
        'src/fate/adjust_status_value.c' = 'statadj.c'
        'src/fate/spawn_counted_player_effect.c' = 'peffspn.c'
        'src/fate/melee_trigger.c' = 'melee.c'
        'src/fate/sprite_blast.c' = 'blast.c'
        'src/fate/append_sprite_event.c' = 'event.c'
        'src/fate/sprite_creation.c' = 'sprmake.c'
        'src/fate/lookup_record_value.c' = 'lookup.c'
        'src/fate/lookup_type_index.c' = 'type.c'
        'src/fate/sprtmpl.h' = 'sprtmpl.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/fate/record_lookups.c' = 'reclook.c'
        'src/fate/spawn_template_sprite.c' = 'spawn.c'
        'src/fate/levmods.h' = 'levmods.h'
        'src/fate/copybuf.h' = 'copybuf.h'
        'experiments/conventional/gamecore.lst' = 'gamecore.lst'
    }
    if ($Target -eq 'startup') {
        $sources['src/engine/ksqrt.c'] = 'ksqrt.c'
        $sources['src/fate/interaction_sprite_templates.c'] = 'sprdefs.c'
        $sources['experiments/conventional/gchost.c'] = 'gchost.c'
        New-Item -ItemType Directory -Path (Join-Path $stage 'control') | Out-Null
        $sources['experiments/conventional/startup.rsp'] = 'startup.rsp'
        $sources['experiments/conventional/rtproc.lst'] = 'rtproc.lst'
        $sources['experiments/conventional/rtbase.lst'] = 'rtbase.lst'
        $sources['experiments/conventional/rtlife.lst'] = 'rtlife.lst'
        $sources['src/runtime/print_runtime_message.c'] = 'printf.c'
        $sources['src/runtime/itoa.c'] = 'itoa.c'
        $sources['src/runtime/ltoa.c'] = 'ltoa.c'
        $sources['src/runtime/ascii_uppercase.c'] = 'toupper.c'
        $sources['src/runtime/stdio_write_character.c'] = 'fputc.c'
        $sources['src/runtime/allocate_stream_buffer.c'] = 'ioalloc.c'
        $sources['src/runtime/flush_stream.c'] = 'flush.c'
        $sources['src/runtime/near_malloc.c'] = 'nmalloc.c'
        $sources['src/runtime/compare_ascii_case_n.c'] = 'strnicmp.c'
        $sources['src/runtime/errno.c'] = 'seterrno.c'
        $sources['src/runtime/string_length.c'] = 'strlen.c'
        $sources['src/runtime/dos_free.c'] = 'nfree.c'
        $sources['src/runtime/compare_ascii_case.c'] = 'stricmp.c'
        $sources['src/runtime/dos_stream_write.c'] = 'qwrit.c'
        $sources['src/runtime/seek_dos_descriptor.c'] = 'lseek.c'
        $sources['src/runtime/strcpy.c'] = 'strcpy.c'
        $sources['src/runtime/dos_errno.c'] = 'dosret.c'
        $sources['src/runtime/allocate_stream.c'] = 'getstrm.c'
        $sources['src/runtime/stdio_close.c'] = 'shutstrm.c'
        $sources['src/runtime/detect_dos_device.c'] = 'isatt.c'
        $sources['src/runtime/dos_descriptor_mode.c'] = 'iomode.c'
        $sources['src/runtime/find_character.c'] = 'strchr.c'
        $sources['src/runtime/memory_copy.c'] = 'memcpy.c'
        $sources['src/runtime/close_descriptor.c'] = '_clse.c'
        $sources['src/runtime/tell_descriptor.c'] = 'tell.c'
        $sources['src/runtime/remove_dos_file.c'] = 'unlnk.c'
        $sources['src/runtime/recycle_stream.c'] = 'recycle.c'
        $sources['src/runtime/make_temporary_filename.c'] = 'tempname.c'
        $sources['src/runtime/close_stream_resources.c'] = 'doclose.c'
        $sources['src/runtime/rtdigits.h'] = 'rtdigits.h'
        $sources['src/runtime/dosmode.h'] = 'dosmode.h'
        $sources['src/runtime/heapreg.h'] = 'heapreg.h'
        $sources['experiments/conventional/rtfile.mak'] = 'rtfile.mak'
        $sources['experiments/conventional/rtfile.lst'] = 'rtfile.lst'
        $sources['experiments/conventional/allocfp.c'] = 'allocfp.c'
        $sources['experiments/conventional/fclose.c'] = 'fclose.c'
        if ($Watcom95) {
            $sources['src/runtime/strcat95.c'] = 'strcat.c'
            $sources['experiments/conventional/rtcat.lst'] = 'rtcat.lst'
        }
        $sources['experiments/conventional/rtlink.rsp'] = 'rtlink.rsp'
        $sources['experiments/conventional/rtsvc.lst'] = 'rtsvc.lst'
        $sources['src/runtime/crtentry.inc'] = 'crtentry.inc'
        $sources['experiments/conventional/cstrt386.asm'] = 'cstrt386.asm'
        $sources['src/runtime/spawn_fpu_callbacks.c'] = 'chk8087.c'
        $sources['src/runtime/initialize_arguments.c'] = 'initargv.c'
        $sources['src/runtime/environment_copy.c'] = 'setenvp.c'
        $sources['src/runtime/format_stream.c'] = 'fprtf.c'
        $sources['src/runtime/float_fallback.c'] = 'noefgfmt.c'
        $sources['src/runtime/fatal_error.c'] = 'xmsg.c'
        $sources['src/runtime/near_heap_growth.c'] = 'grownear.c'
        $sources['src/runtime/adjust_break.c'] = 'sbrk386.c'
        $sources['src/runtime/rtbreak.h'] = 'rtbreak.h'
        $sources['src/runtime/rtput.h'] = 'rtput.h'
        $sources['src/runtime/format_sprintf.c'] = 'fmtsp.c'
        $sources['src/runtime/format_engine.c'] = 'prtf.c'
        $sources['src/runtime/c_runtime_main.c'] = 'cmain386.c'
        $sources['src/runtime/dos_exit.c'] = 'exit.c'
        $sources['experiments/conventional/spawn386.asm'] = 'spawn386.asm'
        $sources['src/runtime/execbody.inc'] = 'execbody.inc'
        $sources['src/runtime/initialize_standard_streams.c'] = 'initfile.c'
        $sources['src/runtime/close_streams_from_index.c'] = 'ioexit.c'
        $sources['src/runtime/labs.c'] = 'labs.c'
        $sources['src/runtime/random.c'] = 'rand.c'
        $sources['experiments/conventional/argcv386.asm'] = 'argcv386.asm'
        $sources['experiments/conventional/_8087386.asm'] = '_8087386.asm'
        $sources['src/runtime/stream_initial_state.c'] = 'iob.c'
        $sources['experiments/conventional/seg386.asm'] = 'seg386.asm'
        $sources['experiments/conventional/crwd386.asm'] = 'crwd386.asm'
        $sources['experiments/conventional/stinit.asm'] = 'stinit.asm'
        $sources['src/runtime/stack_available.c'] = 'stack386.c'
        $sources['src/runtime/common_init.c'] = 'cinit.c'
        $sources['src/runtime/saved_arguments.c'] = '___argc.c'
        $sources['experiments/conventional/environ.asm'] = 'environ.asm'
        $sources['experiments/conventional/stk386w.asm'] = 'stk386.asm'
        $sources['src/runtime/error_addresses.c'] = 'errno.c'
        $sources['src/runtime/fpu_control_word.c'] = '8087cw.c'
        $sources['src/runtime/heap_growth_size.c'] = 'amblksiz.c'
        $sources['src/runtime/heap_failure.c'] = 'nmemneed.c'
        $sources['src/runtime/heap_clean_flags.c'] = 'heapmod.c'
        $sources['src/runtime/minimum_real_memory.c'] = 'minreal.c'
        $sources['src/runtime/dos_runtime_state.c'] = 'heapen.c'
        $sources['src/runtime/get_psp_selector.c'] = 'gtpid.c'
        $sources['src/runtime/remove.c'] = 'remove.c'
        $sources['experiments/conventional/fchopw.asm'] = 'fchop.asm'
        $sources['experiments/conventional/ini87w.asm'] = 'ini87386.asm'
        $sources['experiments/conventional/error386.asm'] = 'error386.asm'
        $sources['experiments/conventional/__stosw.asm'] = '__stos.asm'
        $sources['src/runtime/fill_memory.c'] = 'set386.c'
        $sources['src/runtime/fchop.inc'] = 'fchop.inc'
        $sources['src/runtime/ini87386.inc'] = 'ini87386.inc'
        $sources['src/runtime/rtfill.inc'] = 'rtfill.inc'
        $sources['experiments/conventional/rtstate.mak'] = 'rtstate.mak'
        $sources['experiments/conventional/rtstate.lst'] = 'rtstate.lst'
        $sources['experiments/conventional/rtseg.inc'] = 'rtseg.inc'
        $sources['experiments/conventional/stk.inc'] = 'stk.inc'
        $sources['src/runtime/rtstream.h'] = 'rtstream.h'
        $sources['experiments/conventional/inirt386.asm'] = 'inirt386.asm'
        $sources['experiments/conventional/find386.asm'] = 'find386.asm'
        $sources['experiments/conventional/memalloc.asm'] = 'memalloc.asm'
        $sources['src/runtime/memalloc.inc'] = 'memalloc.inc'
        $sources['src/runtime/spawn_environment.c'] = 'cenvarg.c'
        $sources['src/runtime/spawnl.c'] = 'spl.c'
        $sources['src/runtime/spawnlp.c'] = 'splp.c'
        $sources['src/runtime/spawn_process.c'] = 'spve.c'
        $sources['src/runtime/spawnvp.c'] = 'spvp.c'
        $sources['src/runtime/spawn_search.c'] = 'spvpe.c'
        $sources['src/runtime/run_dos_system.c'] = 'system.c'
        $sources['src/runtime/make_path.c'] = 'makepath.c'
        $sources['src/runtime/spawn_path.c'] = 'split2.c'
        $sources['src/runtime/notify_debugger.c'] = 'enterdb.c'
        $sources['src/runtime/spawn_defaults.c'] = 'save8087.c'
        $sources['src/runtime/environment_lookup.c'] = 'getenv.c'
    }
}
if ($Target -in 'movement', 'collide') {
    $sources = @{
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/engine/clip_lines.c' = 'cliplins.c'
        'src/engine/vertical_range.c' = 'zrange.c'
        'src/engine/copytilepiece.c' = 'tilecopy.c'
        'src/engine/cansee.c' = 'vizporta.c'
        'src/engine/wall_push.c' = 'pushmove.c'
        'src/engine/preparemirror.c' = 'prepmir.c'
        'src/engine/movement_unit.c' = 'moveunit.c'
    }
}
if ($Target -eq 'collide') {
    $sources += @{
        'src/engine/slpsqrt.h' = 'slpsqrt.h'
        'src/engine/slope_height.c' = 'slphgt.c'
        'src/engine/raytrace.c' = 'raytrace.c'
        'src/engine/keepaway.c' = 'keepaway.c'
        'src/engine/clipadd.c' = 'clipadd.c'
        'src/engine/hitscan.c' = 'hit100.c'
        'src/engine/inside.c' = 'inside.c'
        'src/engine/clipinsideboxline.c' = 'clipline.c'
        'src/engine/clipinsidebox.c' = 'clbox.c'
        'src/engine/updatesector.c' = 'updsect.c'
        'src/engine/getangle.c' = 'getangle.c'
        'experiments/conventional/collide.lst' = 'collide.lst'
        'experiments/conventional/mvhost.c' = 'mvhost.c'
        'experiments/conventional/returns.asm' = 'returns.asm'
        'experiments/conventional/keepret.asm' = 'keepret.asm'
        'experiments/conventional/collide.rsp' = 'collide.rsp'
    }
}

if ($WithMenus) {
    # Use the WASM variants already staged for the startup runtime.
    $menu = Get-MenuSources
    foreach ($name in 'fchop', 'ini87386', '__stos', 'stk386') {
        $menu.Remove("experiments/conventional/$name.asm")
    }
    if ($groupRuntime) {
        $sources['experiments/conventional/rtdraw.lst'] = 'rtdraw.lst'
        $sources['src/runtime/strncpy.c'] = 'strncpy.c'
        $sources['src/runtime/strncmp.c'] = 'strncmp.c'
        $sources['src/runtime/signed_division.c'] = 'div.c'
        $sources['experiments/conventional/outpw.c'] = 'outpw.c'
        $sources['experiments/conventional/rtslot.lst'] = 'rtslot.lst'
        $sources['experiments/conventional/slotcrt.c'] = 'slotcrt.c'
        $sources['src/runtime/parse_stdio_mode.c'] = 'openflag.c'
        $sources['src/runtime/open_stdio_stream.c'] = 'rtdoopen.c'
        $sources['src/runtime/close_file.c'] = 'rtclose.c'
        $sources['src/runtime/stdio_read_items.c'] = 'rtfread.c'
        $sources['src/runtime/stdio_write_items.c'] = 'rtfwrite.c'
        $sources['src/runtime/seek_stream.c'] = 'rtfseek.c'
        $sources['src/runtime/seek_within_buffer.c'] = 'bufseek.c'
        $sources['src/runtime/stdio_read_character.c'] = 'rtfgetc.c'
        $sources['src/runtime/refill_stream_buffer.c'] = 'rtfillb.c'
        $sources['src/runtime/read_descriptor_raw.c'] = 'rawread.c'
        $sources['src/runtime/read_console_character.c'] = 'conread.c'
        $sources['src/runtime/ascii_lowercase.c'] = 'asciilow.c'
        $sources['experiments/conventional/rtextra.lst'] = 'rtextra.lst'
        $sources['src/runtime/open_file.c'] = 'open.c'
        $sources['src/runtime/read_descriptor.c'] = 'read.c'
        $sources['src/runtime/close_handle.c'] = 'close.c'
        $sources['src/runtime/write_descriptor.c'] = 'write.c'
        $sources['src/runtime/stdio_helpers.c'] = 'flushall.c'
        $sources['src/runtime/strupr.c'] = 'strupr.c'
        $sources['src/runtime/dos_access.c'] = 'dosacc.c'
        $sources['experiments/conventional/rtaccss.c'] = 'accss.c'
        $sources['experiments/conventional/rtmode.c'] = 'rtmode.c'
        $sources['src/runtime/far_memory_copy.c'] = 'fmemcpy.c'
        $sources['src/runtime/dos_interrupt_vectors.c'] = 'd_getvec.c'
        $sources['src/runtime/set_interrupt_vector.c'] = 'd_setvec.c'
        $sources['src/runtime/file_creation_mask.c'] = 'umaskval.c'
        $sources['experiments/conventional/rtnet.lst'] = 'rtnet.lst'
        $sources['src/runtime/dos_interrupt_helpers.c'] = 'rtirq.c'
        $sources['src/runtime/library_helpers.c'] = 'min.c'
        $sources['src/runtime/file_length.c'] = 'filelen.c'
        $sources['experiments/conventional/inp.c'] = 'inp.c'
        $sources['experiments/conventional/rtfront.lst'] = 'rtfront.lst'
        $sources['experiments/conventional/outp.c'] = 'outp.c'
        $sources['experiments/conventional/getcbyte.c'] = 'getch.c'
        $sources['experiments/conventional/dosframe.asm'] = 'intxa386.asm'
        $sources['src/runtime/atoi.c'] = 'atoi.c'
        $sources['src/runtime/move_memory.c'] = 'memmove.c'
        $sources['src/runtime/getch.c'] = 'rtgetch.c'
        $sources['src/runtime/doskey.h'] = 'doskey.h'
        $sources['src/runtime/strstr.c'] = 'strstr.c'
        $sources['src/runtime/tokenize.c'] = 'strtok.c'
        $sources['src/runtime/segread.c'] = 'segread.c'
        $sources['src/runtime/dos_interrupt.c'] = 'dosint.c'
        $sources['src/runtime/character_types.c'] = 'istable.c'
        $sources['src/runtime/rtctype.h'] = 'rtctype.h'
        $sources['src/runtime/delimiter_map.c'] = 'bits.c'
        $sources['src/runtime/dosframe.inc'] = 'dosframe.inc'
    }
    # The combined trial already builds printf and supplies its real stream.
    $network = Get-NetworkSources
    $network.Remove('src/runtime/print_runtime_message.c')
    $network.Remove('experiments/conventional/netlink.lst')
    $sources['experiments/conventional/netgame.lst'] = 'netgame.lst'
    $sources['experiments/conventional/netalias.rsp'] = 'netalias.rsp'
    $sources['experiments/conventional/syncbind.rsp'] = 'syncbind.rsp'
    foreach ($set in $menu, $network, (Get-SyncSources), (Get-SlotSources), (Get-BoardSources), $cacheSources, (Get-HmiSources), (Get-PaletteSources), (Get-FrontSources)) {
        foreach ($file in $set.Keys) {
            if ($file -like '*.rsp') { continue }
            if ($sources.ContainsKey($file) -and $sources[$file] -ne $set[$file]) {
                throw "Inconsistent DOS name for $file"
            }
            $sources[$file] = $set[$file]
        }
    }
    $sources['src/runtime/integer_abs.c'] = 'intabs.c'
    $sources['src/fate/audio_pan_defaults.c'] = 'pandefs.c'
    foreach ($file in 'group.rsp', 'group.mak', 'keyinput.c', 'joined.c', 'whasm.asm', 'audglue.asm', 'resident.mak', 'pcmstart.asm') {
        $sources["experiments/conventional/$file"] = $file
    }
}
if ($WithMenus -or $Target -in 'pcm', 'hmi') {
    $sources['src/runtime/audio_input_pcm.c'] = 'pcminput.c'
    $sources['src/runtime/audio_output_pcm.c'] = 'pcmaudio.c'
    $sources['src/runtime/mixstate.h'] = 'mixstate.h'
}
if ($Tasm) {
    Copy-PinnedInput $Tasm 'binw/tasm.exe' '80534cd6a1e2c2b4376ae3f21954c6dbfa77a6998d5e0bf8b8bee6153f3174ea'
}
if ($graphicsTail -or $WithMenus) {
    $sources['src/runtime/coordinate_transforms.c'] = 'windfunc.c'
    $sources['src/runtime/graphics_cursor.c'] = 'gcursor.c'
    $sources['src/runtime/get_video_configuration.c'] = 'gfxconf.c'
    $sources['src/runtime/set_video_mode.c'] = 'vidmode.c'
    $sources['src/runtime/graphics_hercules.c'] = 'grhgc.c'
    $sources['src/runtime/graphics_ega.c'] = 'grega.c'
    $sources['src/runtime/graphics_vga.c'] = 'grvga.c'
    $sources['src/runtime/graphics_globals.c'] = 'grglobal.c'
    $sources['experiments/conventional/rtview.lst'] = 'rtview.lst'
    $sources['src/runtime/fdfs386.inc'] = 'fdfs386.inc'
    $sources['src/runtime/grmath.inc'] = 'grmath.inc'
    $sources['experiments/conventional/fdfs386.asm'] = 'fdfs386.asm'
    $sources['experiments/conventional/grmath.asm'] = 'grmath.asm'
    $sources['experiments/conventional/rmath.lst'] = 'rmath.lst'
    $videoUnits = 'hgcutils', 'egautils', 'vgautils', 'svgautil'
    foreach ($unitName in $videoUnits) {
        $sources["experiments/conventional/$unitName.asm"] = "$unitName.asm"
    }
    $sources['experiments/conventional/rtvideo.lst'] = 'rtvideo.lst'
    foreach ($part in 'cgapix', 'cgaspans', 'bitops', 'bitblit', 'rr', 'hgcmove',
                      'egapix', 'egawrite', 'egaread', 'egascan', 'vgapix', 'vgapage',
                      'svgapage', 'svgamove', 'svgadraw') {
        $sources["src/runtime/$part.inc"] = "$part.inc"
    }
    $sources['src/runtime/graphics_bitmap_bits.c'] = 'gfxbits.c'
    $sources['src/runtime/graphics_bitmap_masks.c'] = 'bmpmasks.c'
    $sources['experiments/conventional/cgautils.asm'] = 'cgautils.asm'
    $sources['experiments/conventional/bit.asm'] = 'bit.asm'
    $sources['experiments/conventional/rtbits.lst'] = 'rtbits.lst'
    foreach ($unitName in 'fsi386', 'ifs386', 'fsfd386', 'dummyr') {
        $sources["experiments/conventional/$unitName.c"] = "$unitName.c"
    }
}
if ($graphicsTail) {
    $sources['src/engine/raster.asm'] = 'raster.asm'
    $sources['experiments/conventional/rasdata.asm'] = 'rasdata.asm'
    $sources['experiments/conventional/frontail.rsp'] = 'frontail.rsp'
}
if ($WithMenus -or $Target -eq 'render') {
    $renderSources = @{
        'src/engine/raster.asm' = 'raster.asm'
        'src/engine/nextpage.c' = 'page100.c'
        'src/engine/load_palette.c' = 'loadpal.c'
        'src/engine/makepalookup.c' = 'palookmk.c'
        'src/engine/initialize_color_lookup.c' = 'palinit.c'
        'src/engine/stereo.c' = 'stereo.c'
        'src/engine/set_vga_vertical_timing.c' = 'vgavtime.c'
        'src/engine/drawmapview.c' = 'map100.c'
        'src/engine/rotated_sprite.c' = 'rot100.c'
        'src/engine/clippoly4.c' = 'clipfour.c'
        'src/engine/clip_automap_polygon.c' = 'clpoly.c'
        'src/fate/reset_vesa_state.c' = 'vesares.c'
        'src/fate/exit_callbacks.c' = 'exitcb.c'
        'src/fate/register_exit_callback.c' = 'exitreg.c'
        'src/fate/dpmi_real_mode_interrupt.c' = 'dpmirm.c'
        'src/fate/dpmi_real_mode_far_call.c' = 'dpmifar.c'
        'src/fate/dpmiregs.h' = 'dpmiregs.h'
        'src/fate/vesa.h' = 'vesa.h'
        'src/fate/vesa_bios.c' = 'vesabios.c'
        'src/fate/initialize_vesa_mode.c' = 'vesainit.c'
        'src/fate/select_vesa_draw_page.c' = 'vesapage.c'
        'src/fate/engine_heap.c' = 'engheap.c'
        'src/engine/bgeom.h' = 'bgeom.h'
        'src/engine/bsprite.h' = 'bsprite.h'
        'src/engine/scale4.h' = 'scale4.h'
        'src/engine/bufbyte.h' = 'bufbyte.h'
        'src/engine/vgaport.h' = 'vgaport.h'
        'src/engine/dmul14.h' = 'dmul14.h'
        'src/engine/slpsqrt.h' = 'slpsqrt.h'
        'src/engine/present_regions.c' = 'presregs.c'
        'src/engine/drawrooms.c' = 'rooms.c'
        'src/engine/sector_scan.c' = 'scanfull.c'
        'src/engine/wallfront.c' = 'walfrnt.c'
        'src/engine/spritewallfront.c' = 'sprfront.c'
        'src/engine/bunchfront.c' = 'bfront.c'
        'src/engine/wall_bunch.c' = 'wallbnch.c'
        'src/engine/prepwall.c' = 'prepwall.c'
        'src/engine/plane_scan.c' = 'planes.c'
        'src/engine/wall_columns.c' = 'wcols.c'
        'src/engine/transmaskwallscan.c' = 'transwal.c'
        'src/engine/hline.c' = 'hline.c'
        'src/engine/transcol.c' = 'transcol.c'
        'src/engine/load_art_files.c' = 'loadart.c'
        'src/engine/clipinsideboxline.c' = 'clipline.c'
        'src/engine/screencapture.c' = 'scrncap.c'
        'src/engine/copytilepiece.c' = 'tilecopy.c'
        'src/engine/drawmasks_projection.c' = 'drawproj.c'
        'src/engine/drawmaskwall.c' = 'maskdraw.c'
        'src/engine/world_sprite.c' = 'spr100.c'
        'src/engine/ceilspr.c' = 'ceilspr.c'
        'src/engine/wall_push.c' = 'pushmove.c'
        'src/engine/rotatepoint.c' = 'rotpoint.c'
        'src/engine/setbrightness.c' = 'setbrigh.c'
        'src/engine/draw_screen_text.c' = 'text256.c'
        'src/engine/print_text_16.c' = 'text16.c'
        'src/engine/completemirror.c' = 'cmpmir.c'
        'src/engine/fillpolygon.c' = 'fillpoly.c'
        'src/engine/wall_projection.c' = 'wallproj.c'
        'src/engine/slope_height.c' = 'slphgt.c'
        'src/engine/grouscan.c' = 'grouscan.c'
        'src/engine/animateoffs.c' = 'animate.c'
        'src/engine/pallook.c' = 'pallook.c'
        'src/engine/clipinsidebox.c' = 'clbox.c'
        'src/engine/inside.c' = 'inside.c'
        'src/engine/updatesector.c' = 'updsect.c'
        'src/engine/getangle.c' = 'getangle.c'
        'src/engine/ceilscan.c' = 'ceilscan.c'
        'src/engine/ceilhl.c' = 'ceilhl.c'
        'src/fate/load_build_map.c' = 'loadmap.c'
        'src/fate/save_build_map.c' = 'savemap.c'
        'src/engine/loadtables.c' = 'loadtabl.c'
        'src/engine/shutdown_video_engine.c' = 'vidshut.c'
        'src/engine/initksqrt.c' = 'sqrtinit.c'
        'src/engine/sprite_position.c' = 'sprpos.c'
        'src/engine/initspritelists.c' = 'initspr.c'
        'src/engine/spritelists.c' = 'sprlists.c'
        'src/engine/spriteinsert.c' = 'insert.c'
        'src/engine/spritechange.c' = 'sprchang.c'
        'src/engine/rebuild_view_angle_table.c' = 'viewang.c'
        'src/engine/ksqrt.c' = 'ksqrt.c'
        'src/engine/krecip.c' = 'krecip.c'
        'src/engine/neighbor_height.c' = 'neighz.c'
        'src/engine/dragpoint.c' = 'dragpt.c'
        'src/engine/lastwall.c' = 'lastwall.c'
        'src/engine/initialize_video_scanline.c' = 'vidscan.c'
        'src/engine/setgamemode_display.c' = 'mode100.c'
        'src/engine/frame_timing.c' = 'frmtime.c'
        'src/engine/setview.c' = 'setview.c'
        'src/engine/setxmode.c' = 'setxmode.c'
        'src/engine/pixels.c' = 'pixels.c'
        'src/engine/pixstore.h' = 'pixstore.h'
        'src/engine/clear_viewport.c' = 'viewfill.c'
        'src/engine/clear_display_pages.c' = 'pagefill.c'
        'src/engine/setviewtotile.c' = 'viewtile.c'
        'src/engine/setviewback.c' = 'viewback.c'
        'src/engine/squarerotatetile.c' = 'tilerot.c'
        'src/engine/buildmsg.h' = 'buildmsg.h'
        'src/engine/video_messages.c' = 'vidmsgs.c'
        'src/engine/viewfill.h' = 'viewfill.h'
        'experiments/conventional/engbase.c' = 'engbase.c'
        'experiments/conventional/render.c' = 'render.c'
        'experiments/conventional/rndhost.c' = 'rndhost.c'
        'experiments/conventional/returns.asm' = 'returns.asm'
        'src/engine/sectorofwall.c' = 'sectwall.c'
        'src/engine/alignslopes.c' = 'align.c'
        'experiments/conventional/render.rsp' = 'render.rsp'
    }
    if ($WithMenus) {
        $renderSources += @{
            'experiments/conventional/fulleng.c' = 'fulleng.c'
            'experiments/conventional/engine.mak' = 'engine.mak'
            'src/engine/cansee.c' = 'vizporta.c'
            'src/engine/hitscan.c' = 'hit100.c'
            'src/engine/clip_lines.c' = 'cliplins.c'
            'src/engine/raytrace.c' = 'raytrace.c'
            'src/engine/clipadd.c' = 'clipadd.c'
            'src/engine/keepaway.c' = 'keepaway.c'
            'src/engine/drawline256.c' = 'line256.c'
            'src/engine/vertical_range.c' = 'zrange.c'
            'src/engine/preparemirror.c' = 'prepmir.c'
            'src/engine/printscreeninterrupt.c' = 'codehelp.c'
            'src/engine/editor16.c' = 'edvideo.c'
            'src/engine/lines.c' = 'lines.c'
            'src/engine/drawline16.c' = 'line16.c'
            'src/engine/modes16.c' = 'modes16.c'
            'src/engine/clear2dscreen.c' = 'clear2d.c'
            'src/engine/draw2dgrid.c' = 'grid2d.c'
            'src/engine/draw_2d_screen.c' = 'screen2d.c'
            'src/engine/editor_group.c' = 'editunit.c'
        }
        $renderSources.Remove('experiments/conventional/returns.asm')
        foreach ($item in $renderSources.Keys) {
            if ($sources.ContainsKey($item) -and $sources[$item] -ne $renderSources[$item]) {
                throw "Inconsistent renderer name for $item"
            }
            $sources[$item] = $renderSources[$item]
        }
    } else {
        $sources = $renderSources
    }
}
if ($Target -eq 'walls') {
    $sources = @{
        'src/engine/wall_columns.c' = 'wcols.c'
        'src/engine/print_text_16.c' = 'text16.c'
        'experiments/conventional/wallunit.c' = 'wallunit.c'
    }
}
if ($Target -in 'netlink', 'syncplay', 'render') { $sources += $cacheSources }
$runtimeStartup = $Target -in 'frontend', 'menus', 'hmi'
if ($runtimeStartup) {
    $sources += @{
        'src/runtime/spawn_fpu_callbacks.c' = 'chk8087.c'
        'src/runtime/initialize_arguments.c' = 'initargv.c'
        'src/runtime/environment_copy.c' = 'setenvp.c'
    }
}
if ($graphicsTail -or $WithMenus -or $Target -eq 'numeric') {
    $sources += @{
        'src/runtime/float_integer_conversions.c' = 'fltint.c'
        'src/runtime/software_float_truncate.c' = 'flttrunc.c'
        'src/runtime/software_u32_float.c' = 'u32float.c'
        'src/runtime/software_i32_float.c' = 'i32float.c'
        'src/runtime/software_float_widen.c' = 'fltwiden.c'
        'src/runtime/float_edge_cases.c' = 'fltedge.c'
    }
}
if ($callbacks) {
    foreach ($file in '386inite.asm', 'emu387.asm', 'bit.asm', 'initord.rsp') {
        $sources["experiments/conventional/$file"] = $file
    }
    foreach ($file in 'hook387.c', 'bitops.inc', 'bitblit.inc') {
        $sources["src/runtime/$file"] = $file
    }
    $sources['src/runtime/fpu_startup.asm'] = 'dosinite.asm'
    $sources['src/runtime/graphics_bitmap_masks.c'] = 'bmpmasks.c'
}
if ($DataOrder -and $Target -eq 'menus') {
    $sources['experiments/conventional/joined.c'] = 'joined.c'
}
if (@($sources.Values | Sort-Object -Unique).Count -ne $sources.Count) {
    throw 'Conflicting DOS source names'
}
foreach ($source in $sources.Keys) {
    Copy-Item -LiteralPath (Join-Path $root $source) -Destination (Join-Path $stage $sources[$source])
}
$isolated = $archiveOnly -or $Target -in 'editor', 'palette', 'frontend', 'menus', 'hmi', 'netlink', 'syncplay', 'slopes', 'pcm', 'defaults', 'updates', 'scripts', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks', 'paths', 'geometry', 'collide', 'render', 'startup'
if ($WithMenus) {
    # The joint link owns the horizon and visibility arrays. Bind their
    # names directly so the map does not depend on following an alias chain.
    $syncPath = Join-Path $stage 'syncbind.rsp'
    $syncAliases = Get-Content -LiteralPath $syncPath
    $syncAliases = $syncAliases -replace '_view_adjustment=_player_horizon$', '_view_adjustment=_preview_horizon'
    $syncAliases = $syncAliases -replace '_show_2d_sprites=_show2dsprite$', '_show_2d_sprites=_sprite_visibility'
    Set-Content -LiteralPath (Join-Path $stage 'syncall.rsp') -Value $syncAliases -Encoding Ascii
    # Use the game storage for the window, sprite map, dimensions and frame count.
    # The board and input responses already bind the other two map arrays.
    $gameAliases = '_show_2d_sectors', '_show_2d_walls', '_sprite_visibility',
                   '_window_right', '_window_bottom', '_window_left', '_window_top',
                   '_presentation_width', '_presentation_height', '_frame_count'
    $draw = Get-Content -LiteralPath (Join-Path $stage 'render.rsp') | Where-Object {
        $_ -match '^alias (\S+)=' -and $Matches[1] -notin $gameAliases
    }
    Set-Content -LiteralPath (Join-Path $stage 'drawbind.rsp') -Value $draw -Encoding Ascii
    # The standalone network trial redirects printf to a format callback.
    $path = Join-Path $stage 'netalias.rsp'
    $shared = @(Get-Content -LiteralPath $path | Where-Object { $_ -ne 'alias printf_=print_runtime_message_' })
    Set-Content -LiteralPath (Join-Path $stage 'netbind.rsp') -Value $shared -Encoding Ascii
}
foreach ($item in 'makefile', 'common.rsp', 'direct.rsp', 'archive.rsp', 'replay.rsp', 'engine.lst',
                  'host.c', 'state.c', 'returns.asm') {
    if ($isolated -and $item -ne 'makefile') { continue }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $item) -Destination $stage
}
# Check literal local includes at every depth in this flat stage. Read only
# the copies DOS sees. Do this before starting the emulator.
$files = Get-ChildItem -LiteralPath $stage -File | Where-Object { $_.Extension -in '.c', '.h' }
# WCC386 and TASM record local DOS file times in OMF dependency comments.
# Normalize only these fresh source copies. Incremental edits keep their times.
$sourceTime = [datetime]::new(2000, 1, 1, 12, 0, 0, [DateTimeKind]::Local)
if ($WithMenus -or $Target -eq 'render') {
    (Get-Item -LiteralPath (Join-Path $stage 'raster.asm')).LastWriteTime = $sourceTime
}
# The DOS build selects short include names. The alternate long forms in
# those same sources must map to the very same staged files.
$aliases = @{}
if ($Target -in 'palette', 'frontend', 'menus', 'hmi', 'netlink', 'syncplay', 'gamecore', 'startup', 'editor', 'render', 'scripts', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks') {
    foreach ($path in $sources.Keys) {
        $aliases.Add([IO.Path]::GetFileName($path), $sources[$path])
    }
}
$includes = @{}
if ($graphicsTail -or $Target -in 'hmi', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks', 'menus', 'startup') {
    $assemblyFiles = Get-ChildItem -LiteralPath $stage -File | Where-Object { $_.Extension -in '.asm', '.inc' }
    foreach ($file in $assemblyFiles) {
        $file.LastWriteTime = $sourceTime
        $includes[$file.Name] = @(foreach ($line in Get-Content -LiteralPath $file.FullName) {
            if ($line -notmatch '^\s*(?:include\s+(\S+)|%include\s+"([^"]+)")') { continue }
            $include = if ($Matches[1]) { $Matches[1] } else { $Matches[2] }
            if ($include -notin $assemblyFiles.Name) { throw "$($file.Name) includes missing file $include" }
            $include
        })
    }
}
foreach ($file in $files) {
    $file.LastWriteTime = $sourceTime
    $includes[$file.Name] = @()
    foreach ($line in Get-Content -LiteralPath $file.FullName) {
        if ($line -notmatch '^\s*#\s*include\s*"([^"]+)"') { continue }
        $name = $Matches[1]
        if ($name -notin $files.Name -and $aliases.ContainsKey($name)) { $name = $aliases[$name] }
        if ($name -notin $files.Name) { throw "$($file.Name) includes missing staged file $name" }
        $includes[$file.Name] += $name
    }
}
function Get-UnitInputs([string]$Source) {
    $seen = @{}
    $queue = [Collections.Generic.Queue[string]]::new()
    $queue.Enqueue($Source)
    while ($queue.Count) {
        $name = $queue.Dequeue()
        if ($seen.ContainsKey($name)) { continue }
        $seen[$name] = $true
        foreach ($child in $includes[$name]) { $queue.Enqueue($child) }
    }
    $seen.Keys
}
function Assert-UnitInputs([string]$Name, [string[]]$Expected) {
    if ($rules -notmatch "(?mi)^$Name\.obj\s*:\s*([^\r\n]+)") { throw "Missing $Name.obj rule" }
    $deps = $Matches[1].Trim() -split '\s+'
    if (Compare-Object -ReferenceObject $Expected -DifferenceObject $deps) {
        throw "$Name.obj prerequisites differ from its staged sources"
    }
}
if ($isolated) {
    $rules = Get-Content -LiteralPath (Join-Path $stage 'makefile') -Raw
    if ($Target -eq 'startup') {
        # Startup has a separate WASM stack module and C error storage.
        $stateRules = Get-Content -LiteralPath (Join-Path $stage 'rtstate.mak') -Raw
        $rules = $rules.Replace('!include rtstate.mak', $stateRules)
        $fileRules = Get-Content -LiteralPath (Join-Path $stage 'rtfile.mak') -Raw
        $rules = $rules.Replace('!include rtfile.mak', $fileRules)
        if ($WithMenus) {
            $rules += [Environment]::NewLine + (Get-Content -LiteralPath (Join-Path $stage 'engine.mak') -Raw)
            $rules += [Environment]::NewLine + (Get-Content -LiteralPath (Join-Path $stage 'resident.mak') -Raw)
            $rules += [Environment]::NewLine + (Get-Content -LiteralPath (Join-Path $stage 'group.mak') -Raw)
        }
    }
    $rules = $rules -replace '&\r?\n', ' '
    if ($Target -eq 'palette') {
        foreach ($object in 'palfade', 'vgapal', 'presinp', 'mouse', 'palhost') {
            Assert-UnitInputs $object (Get-UnitInputs "$object.c")
        }
    } elseif ($Target -in 'scripts', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks') {
        foreach ($object in $orderedUnits) {
            $source = if ($object -match '^ptrl[12][3-6]$') { 'patrol.c' }
                      elseif ($object -in 'act1turn', 'act1time', 'act1tile', 'act1strf') { 'act1m1.c' }
                      elseif ($object -in 'act1step', 'act1aim') { 'act1m2.c' }
                      elseif ($object -in 'act2side', 'act2clk', 'act2walk', 'act2ang') { 'act2m1.c' }
                      elseif ($object -in 'act2aim', 'act2z') { 'act2m2.c' }
                      elseif ($object -in 'bsslots', 'bsdepth', 'bswalls', 'bscenter', 'bsmode', 'bsheight', 'bsangle') { 'boardset.c' }
                      elseif ($object -in 'destavg', 'destaxis', 'destcopy', 'desttags') { 'destload.c' }
                      elseif ($object -in 'seqmove') { 'startseq.c' }
                      elseif ($object -in 'ppstore', 'pporig', 'pptrace', 'ppsector', 'ppaim') { 'playproj.c' }
                      elseif ($object -in 'enclatch') { 'encexit.c' }
                      elseif ($object -in 'ptrace', 'preload', 'pcache') { 'pathtarg.c' }
                      elseif ($object -in 'mpkick', 'mpfall', 'mpwall', 'mploop', 'mpfloor') { 'movphys.c' }
                      elseif ($object -in 'heldproj', 'helddx') { 'heldspr.c' }
                      elseif ($object -in 'apaim', 'apfloor', 'apcall') { 'actshot.c' }
                      elseif ($object -in 'sm00', 'sm01', 'sm02', 'sm03', 'sm04', 'sm05', 'sm06', 'sm07', 'sm08') { 'shotdata.asm' }
                      elseif ($object -in 'mnfocus', 'mnswitch', 'mnbar', 'mnlabel', 'mnloop') { 'mnreturn.c' }
                      elseif ($object -in 'frselect', 'frover', 'frviews', 'frcheck') { 'frcamera.c' }
                      elseif ($object -in 'vwzfld') { 'rviewfld.c' }
                      elseif ($object -in 'vd00', 'vd01', 'vd02', 'vd03', 'vd04', 'vd05', 'vd06', 'vd07', 'vd08', 'vd09') { 'viewdata.asm' }
                      elseif ($object -in 'ivaction', 'ivcells', 'ivgroups', 'ivmasks', 'ivarrows') { 'ivpanel.c' }
                      elseif ($object -in 'mvlimit', 'mvprobe', 'mvturn') { 'pathmove.c' }
                      elseif ($object -in 'pd00', 'pd01', 'pd02', 'pd03', 'pd04', 'pd05', 'pd06', 'pd07') { 'pnldata.asm' }
                      elseif ($object -in 'panset', 'panguard', 'panidx') { 'sectpan.c' }
                      elseif ($object -in 'jd00', 'jd01', 'jd02', 'jd03', 'jd04', 'jd05', 'jd06', 'jd07') { 'joindata.asm' }
                      elseif ($object -match '^bm(0[0-9]|10)$') { 'mapstate.asm' }
                      elseif ($object -eq 'puzact') { 'sectpuz.c' }
                      elseif ($object -eq 'actframe') { 'actsect.c' }
                      elseif ($includes.ContainsKey("$object.asm")) { "$object.asm" }
                      else { "$object.c" }
            Assert-UnitInputs $object (Get-UnitInputs $source)
        }
    } elseif ($Target -eq 'paths') {
        foreach ($object in 'brdpath', 'navdata', 'pathhost', 'routesec', 'rtehost') {
            Assert-UnitInputs $object (Get-UnitInputs "$object.c")
        }
    } elseif ($Target -eq 'pcm') {
        foreach ($object in 'pcminput', 'pcmaudio', 'pcmhost') {
            Assert-UnitInputs $object (Get-UnitInputs "$object.c")
        }
    } elseif ($Target -eq 'render') {
        foreach ($object in 'rndhost', 'cacheunt', 'rot100', 'clipfour', 'map100', 'exitcb', 'exitreg', 'vidmsgs', 'render', 'sectwall', 'align', 'wallproj', 'slphgt', 'grouscan', 'pallook') {
            Assert-UnitInputs $object (Get-UnitInputs "$object.c")
        }
    } elseif ($Target -in 'slopes', 'geometry') {
        $members = 'grouscan', 'pallook', 'animate', 'slphgt'
        if ($Target -eq 'geometry') {
            $members += 'geohost', 'cmpmir', 'sectwall', 'align', 'wallproj'
        } else {
            $members += 'slhost'
        }
        foreach ($object in $members) {
            Assert-UnitInputs $object (Get-UnitInputs "$object.c")
        }
    } elseif ($Target -in 'gamecore', 'startup', 'frontend', 'menus', 'hmi', 'netlink', 'syncplay', 'defaults', 'updates', 'collide') {
        $library = switch ($Target) {
            'frontend' { 'front' }
            'menus' { 'menus' }
            'hmi' { 'hmi' }
            'netlink' { 'netlink' }
            'syncplay' { 'netlink' }
            'defaults' { 'defaults' }
            'updates' { 'updates' }
            'collide' { 'collide' }
            default { 'gamecore' }
        }
        if ($rules -notmatch "(?mi)^$library\.lib\s*:\s*([^\r\n]+)") { throw "Missing $library.lib rule" }
        $deps = $Matches[1].Trim() -split '\s+'
        $members = @(Get-Content -LiteralPath (Join-Path $stage "$library.lst") | ForEach-Object {
            if ($_ -notmatch '^\-\+([a-z0-9_]{1,8})\.obj$') { throw "Invalid WLIB input $_" }
            $Matches[1]
        })
        [array]::Reverse($members)
        $objects = @($members | ForEach-Object { "$_.obj" })
        if (($members | Sort-Object -Unique).Count -ne $members.Count -or
            ($objects + "$library.lst") -join ' ' -ne ($deps -join ' ')) {
            throw "WLIB order differs from the $library.lib prerequisites"
        }
        if ($Target -eq 'collide') { $members += 'moveunit', 'mvhost' }
        if ($Target -eq 'updates') {
            if ($rules -notmatch '(?mi)^SVHEADERS\s*=\s*(.+)$') { throw 'Missing slot header list' }
            $rules = $rules.Replace('$(SVHEADERS)', $Matches[1].Trim())
            $members += 'actinit', 'initseq', 'crushers', 'flatsp', 'crushvw', 'inpsnap', 'boardent',
                        'playrec', 'boardvp', 'spawnpos', 'telepdst', 'telepspr', 'ripinit', 'ripflow',
                        'animstep', 'anim', 'gamekeys', 'loadslot', 'saveslot', 'prestep', 'interp',
                        'statadj', 'frmtime', 'clbox', 'krand', 'inside', 'getangle', 'ksqrt', 'krecip',
                        'sprlists', 'updsect', 'randcrt', 'animdefs', 'framedat', 'actstate', 'svtext',
                        'sprdefs', 'cfgdata', 'vidmsgs', 'svhost', 'uphost', 'sprret',
                        'd_getvec', 'd_setvec', 'fprtf', 'noefgfmt', 'xmsg'
            $objects = @($members | ForEach-Object { "$_.obj" })
        }
        if ($Target -eq 'defaults') {
            $members += 'interp', 'statadj', 'inithost'
            $objects = @($members | ForEach-Object { "$_.obj" })
        }
        if ($Target -in 'netlink', 'syncplay') {
            $members += 'engheap', 'netstate', 'nethost'
            if ($Target -eq 'syncplay') {
                $members += $syncMembers
            }
            $objects = @($members | ForEach-Object { "$_.obj" })
        }
        if ($Target -eq 'hmi') {
            $members += 'timerirq', 'hmimark', 'tvnoop', 'timstate', 'hmidata', 'hmihost',
                        'dmstate', 'mixstate', 'mixserv', 'pcminput', 'pcmaudio',
                        'audiocmd', 'windi', 'gdt', 'sdc', 'qwin', 'rds', 'audcmds',
                        'hmiprot', 'dosio', 'dossstat'
            $objects = @($members | ForEach-Object { "$_.obj" })
        }
        if ($Target -eq 'menus') {
            $members += 'itemsel', 'gamecfg', 'animdefs', 'arcdefs', 'menudefs', 'capmain', 'cfgmenu',
                        'dlgstate', 'gameinit', 'shutstat', 'frameprf', 'lvldefs', 'audset', 'menuhost',
                        '386inite', 'emu387', 'fchop', 'dosinite', 'hook387', 'stk386', '__stos', 'ini87386', 'cstrt386'
            $objects = @($members | ForEach-Object { "$_.obj" })
        }
        if ($Target -eq 'startup') {
            if ($callbacks) {
                $callbacksIn = '386inite', 'emu387', 'dosinite', 'hook387', 'bit', 'bmpmasks'
                $members += $callbacksIn
                $objects += @($callbacksIn | ForEach-Object { "$_.obj" })
            }
            $members += 'ksqrt', 'sprdefs', 'gchost', 'cstrt386'
            $objects += 'cstrt386.obj'
            $runtimeArchives = @('rtproc', 'rtbase', 'rtstate', 'rtlife', 'rtsvc', 'rtfile')
            if ($Watcom95) { $runtimeArchives += 'rtcat' }
            if ($groupRuntime) { $runtimeArchives += 'rtextra', 'rtfront', 'rtnet', 'rtslot', 'rtdraw' }
            foreach ($archive in $runtimeArchives) {
                $order = @(Read-ArchiveMembers $archive)
                $members += $order
                $objects += @($order | ForEach-Object { "$_.obj" })
            }
        }
        if ($WithMenus) {
            $groupArchives = 'front', 'updates', 'menus', 'hmi', 'netgame', 'rtgraph', 'rtdos', 'rtview', 'rtvideo', 'rtbits', 'rmath'
            foreach ($archive in $groupArchives) {
                $members += @(Read-ArchiveMembers $archive)
            }
            if ($rules -notmatch '(?mi)^SVHEADERS\s*=\s*(.+)$') { throw 'Missing slot header list' }
            $rules = $rules.Replace('$(SVHEADERS)', $Matches[1].Trim())
            if ($groupRuntime) {
                if ($rules -notmatch '(?mi)^SLOTCRT\s*=\s*(.+)$') { throw 'Missing stream member inputs' }
                $rules = $rules.Replace('$(SLOTCRT)', $Matches[1].Trim())
            }
            $members += $syncMembers
            $members += 'mixmix', 'mixxfer', 'mixirq', 'hmimem', 'hmifree', 'hmicopy', 'hmitable', 'hmirec', 'hmixchg'
            $members += 'hmibuf', 'hmicmd11', 'sostimer', 'hmiset', 'hmirst', 'hmifar'
            $members += 'hmiprobe', 'hmidrop', 'hmipit', 'hmimask', 'hmiaddr', 'hmiprim'
            $members += 'hmisec', 'timend', 'drvbegin', 'drvend', 'mixbegin', 'mixend'
            $members += 'inbegin', 'inend', 'outbegin', 'outend'
            $members += 'showintr', 'keyinput', 'pandefs', 'rndhost', 'fulleng', 'rot100', 'clipfour', 'map100', 'sectwall', 'align',
                        'wallproj', 'slphgt', 'grouscan', 'pallook', 'raster', 'graster'
            $members += 'krand', 'clbox', 'inside', 'updsect', 'sprlists', 'gamekeys', 'spawnpos',
                        'telepdst', 'telepspr', 'ripinit', 'ripflow', 'framedat', 'sprret', 'brdhost', 'boardact', 'acttext', 'actinit', 'initseq', 'sprpos',
                        'dragpt', 'rotpair', 'frmtime', 'animate', 'vidmsgs'
            $members += 'boardent', 'animstep', 'anim', 'loadslot', 'saveslot', 'crushers',
                        'flatsp', 'crushvw', 'svtext', 'crshdef', 'crshtext', 'slothost'
            $members += 'engheap', 'netstate', 'nethost', 'setup', 'video', 'itemsel', 'gamecfg', 'animdefs', 'arcdefs', 'joined',
                        'demo', 'help', 'mcap', 'mset', 'diff', 'audio', 'limits', 'gameinit',
                        'shutstat', 'frameprf', 'lvldefs', 'menuhost', 'fronthst',
                        'getangle', 'mouse', 'vgapal', 'whasm', 'intabs', 'rtfmove', 'timerirq', 'hmimark', 'tvnoop', 'mixserv', 'pcminput', 'pcmaudio',
                        'timstate', 'hmidata', 'dmstate', 'mixstate', 'audiocmd', 'windi',
                        'gdt', 'sdc', 'qwin', 'rds', 'audcmds', 'hmiprot', 'dosio', 'dossstat'
            $members = @($members | Sort-Object -Unique)
            $objects = @($members | ForEach-Object { "$_.obj" })
        }
        if ($Target -eq 'frontend') {
            $members += 'setupdat', 'animdefs', 'ksqrt', 'getangle', 'mouse', 'vgapal', 'rtfmove', 'fronthst', 'grownear', 'sbrk386'
            $members += 'fmtsp', 'printfmt', 'prtf'
            if ($legacyLink) {
                $members += @(Read-ArchiveMembers 'rtgraph')
                $members += @(Read-ArchiveMembers 'rtdos')
            }
            if ($graphicsTail) {
                $members += @(Read-ArchiveMembers 'rtview')
                $members += @(Read-ArchiveMembers 'rtvideo')
                $members += @(Read-ArchiveMembers 'rtbits')
                $members += @(Read-ArchiveMembers 'rmath')
            }
            $objects = @($members | ForEach-Object { "$_.obj" })
        }
        if ($runtimeStartup) {
            $members += 'chk8087', 'initargv', 'setenvp'
            $objects = @($members | ForEach-Object { "$_.obj" })
        }
        foreach ($object in $members) {
            $source = switch ($object) {
                { $_ -in 'setup', 'video' } { 'setupdat.c' }
                { $_ -in 'demo', 'help', 'mcap', 'mset' } { 'cfgmenu.c' }
                { $_ -in 'diff', 'audio', 'limits' } { 'dlgstate.c' }
                { $groupRuntime -and $_ -in 'fopen', 'fread', 'fwrite', 'fseek', 'fgetc', 'qread', 'gtche', 'tolower' } { 'slotcrt.c' }
                'loadslot' { 'svgame.c' }
                'saveslot' { 'svgame.c' }
                'sprret'   { 'mirret.asm' }
                'emu387'   { 'emu387.asm' }
                '__stos'   { '__stos.asm' }
                'stk386'   { 'stk386.asm' }
                'ini87386' { 'ini87386.asm' }
                'cstrt386' { 'cstrt386.asm' }
                'whasm'    { 'whasm.asm' }
                'mixirq'   { 'mixserv.asm' }
                'graster'  { 'raster.asm' }
                { $_ -in 'mixmix', 'mixxfer' } { 'pcmstart.asm' }
                { $_ -in 'hmimem', 'hmifree', 'hmicopy', 'hmitable', 'hmirec', 'hmixchg', 'hmibuf', 'hmicmd11', 'sostimer', 'hmiset', 'hmirst' } { 'hmiprot.asm' }
                { $_ -in 'hmifar', 'hmiprobe', 'hmidrop' } { 'audglue.asm' }
                { $_ -in 'hmipit', 'hmimask' } { 'timerirq.c' }
                { $_ -in 'hmiaddr', 'hmiprim', 'hmisec' } { 'audiocmd.c' }
                { $_ -in 'timend', 'drvbegin', 'drvend', 'mixbegin', 'mixend', 'inbegin', 'inend', 'outbegin', 'outend' } { 'hmimark.c' }
                'chktty' { 'ioalloc.c' }
                'ftell' { 'flush.c' }
                'vsprintf' { 'printfmt.c' }
                'intxa386' { 'intxa386.asm' }
                { $groupRuntime -and $_ -in 'intx386', 'int386' } { 'dosint.c' }
                { $groupRuntime -and $_ -in 'disable', 'enable' } { 'rtirq.c' }
                { $groupRuntime -and $_ -in 'open', 'read', 'write' } { 'rtmode.c' }
                { $_ -in 'inirt386', 'find386', 'memalloc', 'spawn386', 'argcv386', '_8087386',
                         'seg386', 'crwd386', 'stinit', 'environ', 'error386' } { "$object.asm" }
                { $_ -in 'grmath', 'fdfs386', 'cgautils', 'bit' -or (($graphicsTail -or $WithMenus) -and $_ -in $videoUnits) } { "$object.asm" }
                { $_ -in 'returns', 'raster' } { "$object.asm" }
                '386inite' { '386inite.asm' }
                'fchop'    { 'fchop.asm' }
                'dosinite' { 'dosinite.asm' }
                { $_ -in 'mixserv', 'hmiprot', 'dosio' } { "$object.asm" }
                default    { "$object.c" }
            }
            Assert-UnitInputs $object (Get-UnitInputs $source)
        }
    } elseif ($Target -eq 'editor') {
        foreach ($object in 'editunit', 'edhost') {
            Assert-UnitInputs $object (Get-UnitInputs "$object.c")
        }
    } else {
        Assert-UnitInputs $unit $files.Name
    }
}
if ($DataOrder -and !$callbacks) {
    # Derive a second response from the control. Keep every other input,
    # library, alias and link option in place.
    function Replace-Directive([string]$Text, [string]$Old, [string]$New) {
        if ([regex]::Matches($Text, [regex]::Escape($Old)).Count -ne 1) {
            throw "Expected one WLINK directive containing '$Old'"
        }
        $Text.Replace($Old, $New)
    }
    $ordered = if ($Target -eq 'menus') { 'menus' } elseif ($graphicsTail) { 'frontail' } else { 'front' }
    $rsp = Get-Content -LiteralPath (Join-Path $stage "$ordered.rsp") -Raw
    $rsp = Replace-Directive $rsp "name $ordered.exe" "name order\$ordered.exe"
    $rsp = Replace-Directive $rsp "option map=$ordered.map" "option map=order\$ordered.map"
    if ($Target -eq 'menus') {
        $extra = @{ 'joined' = 'joined'; 'demo' = 'cfgmenu'; 'help' = 'cfgmenu'
                    'mcap' = 'cfgmenu'; 'mset' = 'cfgmenu'; 'diff' = 'dlgstate'
                    'audio' = 'dlgstate'; 'limits' = 'dlgstate' }
        $rsp = Replace-Directive $rsp 'menudefs.obj' 'joined.obj'
        $rsp = Replace-Directive $rsp 'file capmain.obj' ''
        $rsp = Replace-Directive $rsp 'cfgmenu.obj' 'demo.obj,help.obj,mcap.obj,mset.obj'
        $rsp = Replace-Directive $rsp 'dlgstate.obj' 'diff.obj,audio.obj,limits.obj'
    } else {
        $extra = @{ 'setup' = 'setupdat'; 'video' = 'setupdat' }
        $units = Get-Content -LiteralPath (Join-Path $stage 'frtunits.rsp') -Raw
        Replace-Directive $units 'file setupdat.obj' 'file setup.obj,video.obj' |
            Set-Content -LiteralPath (Join-Path $stage 'ordunits.rsp') -Encoding ASCII
        $rsp = Replace-Directive $rsp '@frtunits.rsp' '@ordunits.rsp'
    }
    foreach ($name in $extra.Keys) {
        Assert-UnitInputs $name (Get-UnitInputs ($extra[$name] + '.c'))
    }
    New-Item -ItemType Directory -Path (Join-Path $stage 'order') | Out-Null
    $rsp | Set-Content -LiteralPath (Join-Path $stage 'ordered.rsp') -Encoding ASCII
}
if ($Target -eq 'menus' -or $graphicsTail -or $callbacks) {
    # The pinned NASM is a Windows binary. Both WMAKE processes read the
    # same rules. All compilation, library creation and linking stay in DOS.
    New-Item -ItemType Directory -Path (Join-Path $stage 'binnt') | Out-Null
    Copy-PinnedInput (Join-Path $Watcom 'binnt/wmake.exe') 'binnt/wmake.exe' '0bcf15db07ebb0c716a0dd77b0458c7b582624167742e604d22024c8caf2fc7f'
    Copy-PinnedInput (Join-Path $inputs 'nasm/nasm.exe') 'binnt/nasm.exe' '04ec2385879f7e1c45dbe76c4020970555de48eeb97c23f59620ede061328f51'
    Push-Location -LiteralPath $stage
    try {
        $asmTarget = if ($WithMenus) { 'initasm', 'videoasm' } elseif ($callbacks) { 'initasm' } elseif ($graphicsTail) { 'videoasm' } else { 'menuasm' }
        & .\binnt\wmake.exe $asmTarget *> nasm.log
        if ($LASTEXITCODE -ne 0) {
            throw "NASM build failed. Inspect $stage\nasm.log"
        }
        # WLIB puts each input's DOS file time into the archive. Use the same
        # reproducible stage time as the source files before building it.
        $asmObjects = if ($callbacks) {
            '386inite.obj', 'emu387.obj', 'dosinite.obj'
            if ($WithMenus) { $videoUnits | ForEach-Object { "$_.obj" } }
        } elseif ($graphicsTail) {
            $videoUnits | ForEach-Object { "$_.obj" }
        } else {
            '386inite.obj', 'emu387.obj', 'dosinite.obj', 'fchop.obj', 'stk386.obj', '__stos.obj', 'ini87386.obj'
        }
        foreach ($obj in $asmObjects) {
            (Get-Item -LiteralPath $obj).LastWriteTime = $sourceTime
        }
    } finally {
        Pop-Location
    }
}
$dosPath = if ($legacyLink) { 'C:\BINW;C:\BINB;Z:\' } else { 'C:\BINW;Z:\' }
$makeTarget = if ($SosLibrary) { 'pcmpair' } elseif ($graphicsTail) { 'frontail' } else { $Target }
if ($DataOrder -and !$callbacks) {
    $makeTarget = if ($Target -eq 'menus') { 'menuord' } elseif ($graphicsTail) { 'tailord' } else { 'frontord' }
}
if ($WithMenus) { $makeTarget = '-f group.mak group' }
if ($Watcom95) {
    # The front end already stages DOS/4GW. Keep the 10.5 compiler
    # environment unchanged when selecting the separate scroll compiler.
    if ($Target -ne 'frontend') { $dosPath += ';C:\BIN95' }
    $makeTarget += ' CC95=bin95\wcc386'
}
if ($callbacks -and !$WithMenus) { $makeTarget = 'initord' }
elseif ($Target -eq 'startup' -and !$WithMenus) { $makeTarget += ' RTPROC=1' }
if ($Target -eq 'marks') { $makeTarget += ' MARKLINK=1' }
if ($Target -eq 'joins') { $makeTarget += ' JOINLINK=1' }
if ($Target -eq 'panel') { $makeTarget += ' PNLLINK=1' }
if ($Target -eq 'display') { $makeTarget += ' VIEWLINK=1' }
if ($Target -eq 'missiles') { $makeTarget += ' SHOTLINK=1' }
if ($Target -eq 'mapload') { $makeTarget += ' MAPLINK=1' }
if ($Target -eq 'actors') { $makeTarget += ' ACTLINK=1' }
if ($Target -eq 'sectors') { $makeTarget += ' DOORLINK=1' }
if ($Target -eq 'players') { $makeTarget += ' PLAYLINK=1' }
if ($Target -eq 'scripts') { $makeTarget += ' SCRLINK=1' }
if ($legacyLink -and !$WithMenus -and $Target -in 'menus', 'startup') { $makeTarget += ' CRT100=1' }
if ($legacyLink -and $Target -eq 'frontend') { $makeTarget += ' GRAPH100=1' }
if ($legacyLink -and ($runtimeStartup -or $Target -in 'updates', 'startup')) {
    # Reproduce the verified small-model library objects with 10.5
    # while exercising the older compiler on the game units.
    New-Item -ItemType Directory -Path (Join-Path $stage 'bin105') | Out-Null
    foreach ($file in 'wcc386.exe', 'w32run.exe') {
        Copy-PinnedInput (Join-Path $inputs "watcom/binw/$file") "bin105/$file" $bundled["watcom/binw/$file"]
    }
    $makeTarget += ' CC105=bin105\wcc386'
}
@"
@echo off
set WATCOM=C:
set PATH=$dosPath
wmake $makeTarget > build.log
if errorlevel 1 goto end
echo PASS > done.txt
:end
"@ | Set-Content -LiteralPath (Join-Path $stage 'run.bat') -Encoding ASCII
@'
[sdl]
fullscreen=false
output=surface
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
mount c .
c:
call run.bat
exit
'@ | Set-Content -LiteralPath (Join-Path $stage 'run.conf') -Encoding ASCII

$start = [Diagnostics.ProcessStartInfo]::new()
$start.FileName = Join-Path $stage 'dosbox/DOSBox.exe'
$start.WorkingDirectory = $stage
$start.Arguments = '-conf run.conf -noconsole'
$start.UseShellExecute = $false
$start.CreateNoWindow = $true
$start.EnvironmentVariables['SDL_VIDEODRIVER'] = 'dummy'
$start.EnvironmentVariables['SDL_AUDIODRIVER'] = 'dummy'
$start.WindowStyle = [Diagnostics.ProcessWindowStyle]::Hidden
# WMAKE stages are isolated. Serialize two launches from this checkout
# and wait for a pending compiler run here, leaving sibling repos alone.
$waiting = [Diagnostics.Stopwatch]::StartNew()
$prefix = $root + [IO.Path]::DirectorySeparatorChar
$lockFile = Join-Path $root 'work/wmake-dosbox.lock'
$lock = $null
while (!$lock) {
    try {
        $lock = [IO.File]::Open($lockFile, 'OpenOrCreate', 'ReadWrite', 'None')
    } catch [IO.IOException] {
        if (($_.Exception.HResult -band 0xffff) -ne 32 -or $waiting.Elapsed.TotalSeconds -ge 120) { throw }
        Start-Sleep -Milliseconds 500
    }
}
$process = $null
try {
    while (Get-Process -Name 'DOSBox*' -ErrorAction SilentlyContinue | Where-Object {
        $_.Path -and $_.Path.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)
    }) {
        if ($waiting.Elapsed.TotalSeconds -ge 120) { throw 'Timed out waiting for DOSBox in this checkout.' }
        Start-Sleep -Milliseconds 500
    }
    $process = [Diagnostics.Process]::Start($start)
    $timeout = if ($WithMenus) { 240000 } else { 120000 }
    if (!$process.WaitForExit($timeout)) {
        if (!$process.HasExited) { $process.Kill() }
        $process.WaitForExit()
        throw "Build timed out in $stage"
    }
    $done = Join-Path $stage 'done.txt'
    if ($process.ExitCode -ne 0 -or !(Test-Path -LiteralPath $done) -or
        (Get-Content -Raw -LiteralPath $done).Trim() -ne 'PASS') {
        throw "WMAKE failed. Inspect $stage\build.log"
    }
} finally {
    if ($process) { $process.Dispose() }
    $lock.Dispose()
}
$log = Join-Path $stage 'build.log'
if (Select-String -LiteralPath $log -Pattern '^\s*(warning|(?:fatal )?error)[(!:]|[1-9][0-9]* (?:warnings?|errors?)\b') {
    throw "Reported tool diagnostic. Inspect $log"
}
if ($Tasm) {
    $reports = if ($WithMenus -or $graphicsTail) { 5 } else { 1 }
    $assembly = Get-Content -LiteralPath $log
    foreach ($kind in 'Error', 'Warning') {
        if (@($assembly -match "^$kind messages:\s+None\s*$").Count -ne $reports) {
            throw "Expected a clean Turbo Assembler report. Inspect $log"
        }
    }
}
$required = switch ($Target) {
    'all'     {
        'direct/trial.exe', 'direct/trial.map', 'archive/trial.exe', 'archive/trial.map',
        'replay/trial.exe', 'replay/trial.map', 'engine.lib'
    }
    'replay'  { 'replay/trial.exe', 'replay/trial.map' }
    'direct'  { 'direct/trial.exe', 'direct/trial.map' }
    'archive' { 'archive/trial.exe', 'archive/trial.map', 'engine.lib' }
    'engine'  { 'engine.lib' }
    'palette' { 'palette.exe', 'palette.map', 'palette.lib', 'palhost.obj', 'palfade.obj', 'vgapal.obj', 'presinp.obj', 'mouse.obj' }
    'slopes' { 'slopes.exe', 'slopes.map', 'slopes.lib', 'slhost.obj', 'returns.obj',
               'grouscan.obj', 'pallook.obj', 'animate.obj', 'slphgt.obj' }
    'geometry' { 'geometry.exe', 'geometry.map', 'geometry.lib', 'geohost.obj', 'returns.obj',
                 'mirret.obj', 'cmpmir.obj', 'sectwall.obj', 'slphgt.obj', 'align.obj', 'wallproj.obj', 'grouscan.obj',
                 'pallook.obj', 'animate.obj' }
    'editor'  { 'editor.exe', 'editor.map', 'editor.lib', 'edhost.obj', 'editunit.obj' }
    'native'  { 'native.lib', 'engunit.obj' }
    'walls'   { 'walls.lib', 'wallunit.obj' }
    { $_ -in 'scripts', 'streams', 'strings', 'numeric', 'players', 'sectors', 'actors', 'mapload', 'missiles', 'display', 'panel', 'joins', 'marks' } {
        "$Target.exe", "$Target.map"
        if ($Target -eq 'players') { 'motion.exe', 'motion.map' }
        foreach ($unit in $orderedUnits) { "$unit.obj" }
    }
    'paths'   { 'paths.exe', 'paths.map', 'paths.lib', 'pathhost.obj', 'brdpath.obj', 'navdata.obj',
                'routes.exe', 'routes.map', 'routesec.obj', 'rtehost.obj' }
    'defaults' { 'defaults.exe', 'defaults.map', 'defaults.lib'; $objects }
    'updates' { 'updates.exe', 'updates.map', 'updates.lib', 'rtsrc.lib'; $objects }
    'pcm' { 'pcm.exe', 'pcm.map', 'pcm.lib', 'pcmhost.obj', 'pcminput.obj', 'pcmaudio.obj' }
    'netlink' { 'netlink.exe', 'netlink.map', 'netlink.lib'; $objects }
    'syncplay' { 'syncplay.exe', 'syncplay.map', 'netlink.lib'; $objects }
    'hmi' { 'hmi.exe', 'hmi.map', 'hmi.lib', 'pcm.lib', 'rtstart.lib'; $objects }
    'menus' { 'menus.exe', 'menus.map', 'menus.lib', 'hooks.lib', 'lib386/dos/emu387.lib', 'lib386/math387r.lib', 'rtstart.lib', 'rtasm.lib', 'rtentry.lib'; $objects }
    'frontend' { 'front.exe', 'front.map', 'front.lib', 'rtstart.lib', 'rtheap.lib', 'rtprint.lib'; if ($legacyLink) { 'rtgraph.lib', 'rtdos.lib' }; $objects }
    'gamecore' { 'gamecore.lib'; $objects }
    'startup' {
        'gamecore.lib', 'rtentry.lib', 'ksqrt.obj', 'sprdefs.obj', 'gchost.obj'
        $runtimeArchives | ForEach-Object { "$_.lib" }
        if ($WithMenus) {
            'group.exe', 'group.map', 'pcm.lib', 'std.obj', 'font8x8.obj', 'hercfont.obj'
            $groupArchives | ForEach-Object { "$_.lib" }
        } else {
            'startup.exe', 'startup.map', 'control/startup.exe', 'control/startup.map'
        }
        $objects
    }
    'movement' { 'movement.lib', 'moveunit.obj' }
    'render' { 'render.exe', 'render.map', 'render.lib', 'cacheunt.obj', 'raster.obj', 'rot100.obj', 'clipfour.obj', 'map100.obj', 'rndhost.obj', 'returns.obj', 'render.obj',
               'exitcb.obj', 'exitreg.obj', 'vidmsgs.obj', 'sectwall.obj', 'align.obj',
               'wallproj.obj', 'slphgt.obj', 'grouscan.obj', 'pallook.obj' }
    'collide' { 'collide.exe', 'collide.map', 'collide.lib', 'movement.lib', 'mvhost.obj', 'moveunit.obj',
                'returns.obj', 'keepret.obj', 'slphgt.obj', 'raytrace.obj', 'keepaway.obj', 'clipadd.obj',
                'hit100.obj', 'inside.obj', 'clipline.obj', 'clbox.obj', 'updsect.obj', 'getangle.obj' }
    'game'    { 'interp.obj', 'intdraw.obj' }
}
if ($graphicsTail) { $required += 'frontail.exe', 'frontail.map', 'graster.obj', 'rasdata.obj', 'rmath.lib', 'rtbits.lib', 'rtvideo.lib', 'rtview.lib' }
if ($callbacks -and !$WithMenus) { $required += 'joined.exe', 'joined.map' }
if ($SosLibrary) { $required += 'pcmsos.exe', 'pcmsos.map' }
if ($DataOrder -and !$callbacks) {
    $required += "order/$ordered.exe", "order/$ordered.map"
    $required += @($extra.Keys | ForEach-Object { "$_.obj" })
}
foreach ($name in $required) {
    if (!(Get-Item -LiteralPath (Join-Path $stage $name)).Length) { throw "Empty build output $name" }
}
Write-Output $stage
