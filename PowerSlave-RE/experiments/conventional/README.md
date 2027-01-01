# Conventional Watcom build

The [makefile](makefile) builds forty-nine DOS/4G targets.
WCC386 and Turbo Assembler produce relocatable OMF objects. WLINK uses ordered
response files to place them and emit the LE fixups. The build uses
only source, the historical tools and the vendor runtime for the
isolated tests. The [complete executable build](../../docs/INDEPENDENT-BUILD.md) remains
the default for all three releases.

| Target | Verified instructions per release | Native LE records in those instructions |
| --- | ---: | ---: |
| [Numeric routines](numbers.lnk) | 975 | 29 |
| [Cache and group files](cache.lnk) | 1,951 | 134 |
| [Recording and saves](replay.lnk) | 1,716 | 101 |
| [RGB lookup](color.lnk) | 821 | 17 |
| [HMI drivers and configuration](hmi.lnk) | 16,170 | 425 |
| [Build C module](engine.lnk) | 19,067 | 766 |
| [Build rasterizer](#build-rasterizer) | 3,317 | 225 |
| [Sequence renderer](frames.lnk), excluding angle routines | 2,604 | 181 |
| [XMIDI driver](xmidi.lnk) | 6,589 | 50 |
| [Miles tracing and sample service](ailtrace.lnk), excluding XMIDI | 22,262 | 1,230 |
| Shared subtotal | 74,638 | 3,089 |
| [US HUD](hud.lnk) | 4,588 | 321 |
| [Exhumed HUD](hudeu.lnk) | 4,591 | 320 |
| [September HUD](hudsept.lnk) | 4,586 | 321 |
| [Retail enemy flight](flying.lnk) | 3,584 | 264 |
| [September enemy flight](flysept.lnk) | 3,583 | 264 |
| [PowerSlave ports](engine.lnk) | 33 | 0 |
| [Exhumed ports](engine_e.lnk) | 29 | 0 |
| [Retail grenades](grenades.lnk) | 2,840 | 196 |
| [September grenades](grensept.lnk) | 2,839 | 196 |
| [Retail spiders, rats and lava](creature.lnk) | 2,795 | 199 |
| [September spiders, rats and lava](crsept.lnk) | 2,789 | 199 |
| [Retail enemy pools](spawns.lnk) | 4,328 | 334 |
| [September enemy pools](spwnsept.lnk) | 4,326 | 334 |
| [Retail enemy spawning](actors.lnk) | 2,659 | 147 |
| [September enemy spawning](actsept.lnk) | 2,657 | 147 |
| [Retail bubbles](bubbles.lnk) | 1,278 | 81 |
| [September bubbles](bubsept.lnk) | 1,277 | 81 |
| [Retail events](events.lnk) | 5,665 | 324 |
| [US input and network](packets.lnk), excluding recording | 2,940 | 152 |
| [Exhumed input and network](pkteu.lnk), excluding recording | 2,952 | 152 |
| [September input and network](pktsept.lnk), excluding recording | 3,021 | 138 |
| [September events](evsept.lnk) | 5,519 | 314 |
| [Retail objects](objects.lnk) | 3,744 | 224 |
| [September objects](objsept.lnk) | 2,680 | 149 |
| [PowerSlave descriptors and lines](files.lnk), US and September | 749 | 6 |
| [Exhumed descriptors and lines](files_e.lnk) | 765 | 6 |
| [PowerSlave streams](streams.lnk), US and September | 1,285 | 22 |
| [Exhumed streams](streame.lnk) | 1,375 | 22 |
| [PowerSlave text](texts.lnk), US and September | 746 | 12 |
| [Exhumed text](texts_e.lnk) | 805 | 12 |
| [PowerSlave calendar](calendar.lnk), US and September | 2,572 | 43 |
| [Exhumed calendar](calend_e.lnk) | 3,398 | 67 |
| [MACT services](scripts.lnk), excluding shared CRC | 11,231 | 331 |
| [MACT keyboard and controls](controls.lnk) | 4,446 | 210 |
| [Retail settings](settings.lnk), excluding shared modules | 2,728 | 136 |
| [September settings](setsept.lnk), excluding shared modules | 2,623 | 129 |
| [US CD audio](cdus.lnk) | 3,881 | 185 |
| [Exhumed CD audio](cdeu.lnk) | 3,906 | 186 |
| [September CD audio](cdsept.lnk) | 3,884 | 185 |
| [Retail map](automap.lnk) | 2,133 | 71 |
| [September map](mapsept.lnk) | 2,172 | 71 |
| **US retail** | **139,697** | **6,416** |
| **Exhumed retail** | **140,724** | **6,440** |
| **September release** | **138,490** | **6,310** |

**Do not run `numerics.exe`.** It has no startup module or stack. WLINK 10.0
reports warnings 1014 and 1023. The remaining targets have a real
startup module, a stack and an isolated test entry. No target runs the game.

## Build inside DOS

Use an empty working directory. Copy the makefile and the Watcom 10.0 GA
files listed in [tools.json](tools.json) by basename, except for
`BINB\wlsystem.lnk`, which stays in its subdirectory. Add the sources from
`src/c` and the local inputs for each desired target.

| Target | C sources and headers | Local inputs |
| --- | --- | --- |
| `numerics.exe` | `random.c`, `trigdat.c`, `trigdat.h`, `ctstate.c`, `control.h`, `crc.c`, `crc.h`, `abs.c`, `crc16.c` | [numbers.lnk](numbers.lnk) |
| `cache.exe` | `grpslot.c`, `grpslot.h`, `cache1d.c`, `cache1d.h` | [cache.lnk](cache.lnk), [ctest.c](ctest.c), Watcom 10.0 GA `LIB386\DOS\clib3r.lib` |
| `engine.exe`, `engine_e.exe` | Cache sources and headers above plus `engine.c`, `build95.h`, `buildaux.h`, `engvideo.h`, `inp.c`, `outp.c`, `outpw.c` | [engine.lnk](engine.lnk), [engine_e.lnk](engine_e.lnk), [raster.asm](raster.asm), [rasttest.c](rasttest.c), [btest.c](btest.c), `H\dos.h`, `H\i86.h`, `clib3r.lib`, Turbo Assembler 3.1 `TASM.EXE` |
| `grenades.exe` and `grensept.exe` | `grenade.c`, `grenade.h`, `build95.h`, `anims.h`, `player.h`, `sequence.h`, `sound.h` | [grenades.lnk](grenades.lnk), [grensept.lnk](grensept.lnk), [grentest.c](grentest.c), `H\stdio.h`, `clib3r.lib` |
| `creature.exe` and `crsept.exe` | `spider.c`, `rat.c`, `lavadude.c`, `creature.h`, `actors.h`, `build95.h`, `sequence.h` | [creature.lnk](creature.lnk), [crsept.lnk](crsept.lnk), [crtest.c](crtest.c), `clib3r.lib` |
| `spawns.exe` and `spwnsept.exe` | `anubis.c`, `lion.c`, `rex.c`, `set.c`, `scorp.c`, `roach.c`, `spawns.h`, `actors.h`, `sequence.h`, `build95.h` | [spawns.lnk](spawns.lnk), [spwnsept.lnk](spwnsept.lnk), [spawntst.c](spawntst.c), `H\stdio.h`, `clib3r.lib` |
| `hud.exe`, `hudeu.exe` and `hudsept.exe` | `status.c`, `status.h`, `hud.h`, `build95.h`, `buildaux.h`, `player.h`, `sequence.h`, `cache1d.h` | [hud.lnk](hud.lnk), [hudeu.lnk](hudeu.lnk), [hudsept.lnk](hudsept.lnk), [hudtest.c](hudtest.c), `H\stdarg.h`, `H\string.h`, `clib3r.lib` |
| `flying.exe` and `flysept.exe` | `wasp.c`, `queen.c`, `flying.h`, `actors.h`, `build95.h`, `sequence.h`, `anims.h` | [flying.lnk](flying.lnk), [flysept.lnk](flysept.lnk), [flytest.c](flytest.c), `clib3r.lib` |
| `actors.exe` and `actsept.exe` | `mummy.c`, `fish.c`, `actors.h`, `build95.h`, `buildaux.h`, `anims.h`, `sequence.h` | [actors.lnk](actors.lnk), [actsept.lnk](actsept.lnk), [acttest.c](acttest.c), `clib3r.lib` |
| `bubbles.exe` and `bubsept.exe` | `bubbles.c`, `build95.h`, `anims.h` | [bubbles.lnk](bubbles.lnk), [bubsept.lnk](bubsept.lnk), [bubtest.c](bubtest.c), `H\stdio.h`, `clib3r.lib` |
| `events.exe` and `evsept.exe` | `runlist.c`, `runlist.h`, `trigdat.h`, `buildaux.h`, `channel.h`, `switch.c`, `switch.h`, `sound.h`, `build95.h`, `player.h`, `status.h` | [events.lnk](events.lnk), [evsept.lnk](evsept.lnk), [evtest.c](evtest.c), `H\stdarg.h`, `clib3r.lib` |
| `objects.exe` and `objsept.exe` | `object.c`, `object.h`, `build95.h`, `player.h`, `channel.h`, `sound.h` | [objects.lnk](objects.lnk), [objsept.lnk](objsept.lnk), [objtest.c](objtest.c), `H\stdarg.h`, `clib3r.lib` |
| `packets.exe`, `pkteu.exe`, `pktsept.exe` | `input.c`, `net.c`, `record.c`, `input.h`, `net.h`, `player.h`, `status.h`, `record.h`, `save.h`, `build95.h`, `keyboard.h` | [packets.lnk](packets.lnk), [pkteu.lnk](pkteu.lnk), [pktsept.lnk](pktsept.lnk), [pkttest.c](pkttest.c), `H\string.h`, `H\stdio.h`, `H\stdarg.h`, `clib3r.lib` |
| `frames.exe` | `sequence.c`, `trigdat.c`, `sequence.h`, `trigdat.h`, `sound.h`, `build95.h` | [frames.lnk](frames.lnk), [sqtest.c](sqtest.c), `clib3r.lib` |
| `controls.exe` | `keyboard.c`, `keyboard.h`, `control.c`, `control.h` | [controls.lnk](controls.lnk), [ktest.c](ktest.c), `H\dos.h`, `H\i86.h`, `H\conio.h`, `clib3r.lib` |
| `automap.exe`, `mapsept.exe` | `map.c`, `build95.h`, `buildaux.h`, `player.h` | [automap.lnk](automap.lnk), [mapsept.lnk](mapsept.lnk), [mtest.c](mtest.c), `clib3r.lib` |
| `cdus.exe`, `cdeu.exe`, `cdsept.exe` | `cdaudio.c` | [cdus.lnk](cdus.lnk), [cdeu.lnk](cdeu.lnk), [cdsept.lnk](cdsept.lnk), [cdtest.c](cdtest.c), `H\dos.h`, `H\i86.h`, `H\stdio.h`, `H\string.h`, `clib3r.lib` |
| `settings.exe`, `setsept.exe` | `config.c`, `config.h`, `keyboard.c`, `keyboard.h`, `control.c`, `control.h`, `util_lib.c`, `file_lib.c`, `file_lib.h`, `scriplib.c`, `scriplib.h` | [settings.lnk](settings.lnk), [setsept.lnk](setsept.lnk), [cfgtest.c](cfgtest.c), `clib3r.lib`, `H\dos.h`, `H\i86.h`, `H\conio.h`, `H\string.h`, `H\time.h`, `H\stdio.h`, `H\stdarg.h`, `LIB386\math387r.lib`, `LIB386\DOS\emu387.lib` |
| `scripts.exe` | `zone.c`, `wad.c`, `util_lib.c`, `scriplib.c`, `mactrand.c`, `file_lib.c`, `crc.c`, `crc16.c` and matching headers except for `util_lib` and `crc16` | [scripts.lnk](scripts.lnk), [sctest.c](sctest.c), [Apogee table](../../tools/inputs/apogee-random/_rt_rand.h), `H\malloc.h`, `H\dos.h`, `H\i86.h`, `H\conio.h`, `H\string.h`, `H\stdarg.h`, `clib3r.lib`, `LIB386\math387r.lib`, `LIB386\DOS\emu387.lib` |
| `texts.exe`, `texts_e.exe` | `atoi.c`, `atol.c`, `itoa.c`, `ltoa.c`, `stricmp.c`, `strlen.c`, `strncmp.c`, `strncpy.c`, `bits.c`, `strtok.c`, `rtparse.h`, `rtdigits.h` | [texts.lnk](texts.lnk), [texts_e.lnk](texts_e.lnk), [texttest.c](texttest.c), `clib3r.lib` |
| `calendar.exe`, `calend_e.exe` | `localtim.c`, `tzset.c`, `time.c`, `gtctm.c` and `mktime.c` (Exhumed only), `timeutil.c`, `gmtime.c`, `asctime.c`, `rttime.h` | [calendar.lnk](calendar.lnk), [calend_e.lnk](calend_e.lnk), [timetest.c](timetest.c), `clib3r.lib` |
| `files.exe`, `files_e.exe` | `iomode.c`, `accss.c`, `isatt.c`, `lseek.c`, `filelen.c`, `tell.c`, `qread.c`, `close.c`, `_clse.c`, `remove.c`, `unlnk.c`, `ioalloc.c`, `ftell.c`, `fgets.c`, `vprintf.c`, `rtargs.h`, `rtmode.h`, `rtstream.h` | [files.lnk](files.lnk), [files_e.lnk](files_e.lnk), [fdtest.c](fdtest.c), `clib3r.lib` |
| `streams.exe`, `streame.exe` | `fopen.c`, `fclose.c`, `ioexit.c`, `flushall.c`, `allocfp.c`, `rtstream.h` | [streams.lnk](streams.lnk), [streame.lnk](streame.lnk), [iotest.c](iotest.c), `clib3r.lib` |
| `replay.exe` | `record.c`, `record.h`, `save.c`, `save.h`, `build95.h` | [replay.lnk](replay.lnk), [rtest.c](rtest.c), `H\stdio.h`, `clib3r.lib` |
| `color.exe` | `rgb.c`, `rgb.h` | [color.lnk](color.lnk), [coltest.c](coltest.c), `H\conio.h`, `H\stddef.h`, `H\stdio.h`, `clib3r.lib` |
| `hmi.exe` | `ipx.c`, `ipx_mono.c`, `vinit.c`, `vdata.c`, `profile.c`, `netbios.c`, `netnow.c`, `hmiini.h`, `hminet.h`, `hmiregs.h`, `hmisos.h` | [hmi.lnk](hmi.lnk), [hmitest.c](hmitest.c), [netasm.asm](netasm.asm), `H\dos.h`, `H\i86.h`, `H\stdio.h`, `clib3r.lib`, Turbo Assembler 3.1 `TASM.EXE` |
| `xmidi.exe` | `ailxmidi.c`, `ailxmidi.h`, `aildefs.h` | [xmidi.lnk](xmidi.lnk), [xmitest.c](xmitest.c), `H\stdlib.h`, `H\string.h`, `clib3r.lib` |
| `ailtrace.exe` | `aildebug.c`, `ailss.c`, `ailxmidi.c`, `aildefs.h`, `ailss.h`, `ailxmidi.h` | [ailtrace.lnk](ailtrace.lnk), [atrtest.c](atrtest.c), `H\stdio.h`, `H\stdlib.h`, `H\string.h`, `H\time.h`, `clib3r.lib` |

Copy the [verified vendor library](../../docs/RUNTIME-CONST-ALIGNMENT.md#archived-declarations-and-complete-contents)
as `clib3r.lib` for the forty-eight runnable targets. Copy their Watcom 10.0 GA
headers and the assembler for the engine and HMI targets by basename. Mount the isolated directory as drive
C in [DOSBox Staging](../../docs/RESTORATION-WORKFLOW.md#compiler-environment).
Run the desired WMAKE command after setting the environment.

```bat
C:
set WATCOM=C:\
set PATH=C:\;Z:\
wmake -h numerics.exe
wmake -h cache.exe
wmake -h engine.exe
wmake -h engine_e.exe
wmake -h grenades.exe
wmake -h grensept.exe
wmake -h creature.exe
wmake -h crsept.exe
wmake -h spawns.exe
wmake -h spwnsept.exe
wmake -h hud.exe
wmake -h hudeu.exe
wmake -h hudsept.exe
wmake -h flying.exe
wmake -h flysept.exe
wmake -h actors.exe
wmake -h actsept.exe
wmake -h bubbles.exe
wmake -h bubsept.exe
wmake -h events.exe
wmake -h evsept.exe
wmake -h objects.exe
wmake -h objsept.exe
wmake -h packets.exe
wmake -h pkteu.exe
wmake -h pktsept.exe
wmake -h frames.exe
wmake -h scripts.exe
wmake -h controls.exe
wmake -h settings.exe
wmake -h setsept.exe
wmake -h automap.exe
wmake -h mapsept.exe
wmake -h cdus.exe
wmake -h cdeu.exe
wmake -h cdsept.exe
wmake -h texts.exe
wmake -h texts_e.exe
wmake -h calendar.exe
wmake -h calend_e.exe
wmake -h files.exe
wmake -h files_e.exe
wmake -h streams.exe
wmake -h streame.exe
wmake -h replay.exe
wmake -h color.exe
wmake -h hmi.exe
wmake -h xmidi.exe
wmake -h ailtrace.exe
```

## Check from the host

Set `$tasm` to the full path to Turbo Assembler 3.1, SHA-256
`80534cd6a1e2c2b4376ae3f21954c6dbfa77a6998d5e0bf8b8bee6153f3174ea`.
This is the [Deer-RE assembler](https://github.com/fgsfds/Deer-RE/blob/5cba31cb65b3833418f3b5232dfbcb17e5623c56/docs/CONVENTIONAL.md).
The HMI and Build engine targets use it.

Use the [qualified compiler and runner paths](../../docs/RESTORATION-WORKFLOW.md#match-and-iterate).
These optional checks stage each target in a fresh directory, run the same
WMAKE command and validate the map, objects and output after WLINK exits.

```powershell
$fresh = [guid]::NewGuid().ToString('N')
python -B tools/check_conventional.py --build "work/num-$fresh" --watcom $watcom --dosbox $dosbox
python -B tools/check_cache_link.py --build "work/cache-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_engine_link.py --build "work/engine-$fresh" --watcom $watcom --dosbox $dosbox --tasm $tasm --run-test
python -B tools/check_engine_link.py --build "work/engine-e-$fresh" --watcom $watcom --dosbox $dosbox --tasm $tasm --run-test --target engine_e
python -B tools/check_grenade_link.py --build "work/grenades-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_grenade_link.py --target grensept --build "work/grensept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_creature_link.py --build "work/creature-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_creature_link.py --target crsept --build "work/crsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_spawns_link.py --build "work/spawns-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_spawns_link.py --target spwnsept --build "work/spwnsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_hud_link.py --build "work/hud-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_hud_link.py --target hudeu --build "work/hudeu-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_hud_link.py --target hudsept --build "work/hudsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_flying_link.py --build "work/flying-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_flying_link.py --target flysept --build "work/flysept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_actors_link.py --build "work/actors-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_actors_link.py --target actsept --build "work/actsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_bubbles_link.py --build "work/bubbles-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_bubbles_link.py --target bubsept --build "work/bubsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_events_link.py --build "work/events-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_events_link.py --target evsept --build "work/evsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_objects_link.py --build "work/objects-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_objects_link.py --target objsept --build "work/objsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_packets_link.py --build "work/packets-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_packets_link.py --target pkteu --build "work/pkteu-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_packets_link.py --target pktsept --build "work/pktsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_scripts_link.py --build "work/scripts-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_controls_link.py --build "work/controls-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_frames_link.py --build "work/frames-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_settings_link.py --build "work/settings-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_settings_link.py --target setsept --build "work/setsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_map_link.py --build "work/automap-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_map_link.py --target mapsept --build "work/mapsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_cdaudio_link.py --build "work/cdus-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_cdaudio_link.py --target cdeu --build "work/cdeu-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_cdaudio_link.py --target cdsept --build "work/cdsept-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_texts_link.py --build "work/texts-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_texts_link.py --target texts_e --build "work/texts_e-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_calendar_link.py --build "work/calendar-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_calendar_link.py --target calend_e --build "work/calend_e-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_files_link.py --build "work/files-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_files_link.py --target files_e --build "work/files_e-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_streams_link.py --build "work/streams-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_streams_link.py --target streame --build "work/streame-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_replay_link.py --build "work/replay-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_color_link.py --build "work/color-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_hmi_link.py --build "work/hmi-$fresh" --watcom $watcom --dosbox $dosbox --tasm $tasm --run-test
python -B tools/check_xmidi_link.py --build "work/xmidi-$fresh" --watcom $watcom --dosbox $dosbox --run-test
python -B tools/check_ailtrace_link.py --build "work/ailtrace-$fresh" --watcom $watcom --dosbox $dosbox --run-test
```

Omit `--run-test` for build and comparison only. With it, the
[test runner](../../tools/wlink_program.py) starts a new windowless process
only after the compiler exits. It runs the verified
test image with the pinned DOS extender in a separate directory and checks
the return code and completion message. It stages no game or assets.

## What matches

The [numeric checker](../../tools/check_conventional.py) verifies all 13
entries across the random, angle, CRC and integer magnitude modules. WLIB
builds `tables.lib` from [the CRC polynomial](../../src/c/crc16.c).
The controller defaults still precede its table, preserving the negative
two-byte addend. WLINK places all 12,828 initialized bytes, starting with
the three seeds and the two 2,048-entry tables. The [sine](../../tools/fixed_tables.py)
and [angle](../../tools/angle_table.py) models check them independently.
The checker follows all 15 relative calls, including the cross-module call
from `AngleDelta` to `abs`.

The [cache checker](../../tools/check_cache_link.py) verifies all ten
entries, 30 relative calls, 134 data references, the 262-byte string block,
24 bytes of initial state and 49,680 bytes of uninitialized storage.
With all arrays in one unit, Watcom 10 placed `cachelock` before
`filehandle` despite reordering the declarations. Linking [the file slots](../../src/c/grpslot.c)
first restores the original public offsets within the cache storage.

The [engine checker](../../tools/check_engine_link.py) verifies all 73
entries in the [engine object](../../src/c/engine.c), including
183 calls and 765 absolute references. The operand in `makeradarang` at
CODE offset 12,285 crosses the page boundary at 12,288. Its two records
bring the total to 766. WLINK links the complete object
with the cache, rasterizer, port library and [test driver](btest.c).
WCC386 emits the 40 [shared jumps](../../docs/C-RESTORATION-PROGRESS.md#shared-engine-returns)
directly. The driver exercises the full 4,096-slot sprite lists, exhaustion,
middle and head deletion, reuse of a free slot, negative rotation and
rounding after two signed products. It also tests both the early exit
and linear clear in `clearallviews`. It checks the rounding of all 2,048
square roots and exercises both branches of the scaled lookup. Tile tests
cover a nonsquare early return and a complete 5 by 5 transpose.

The [movement and view tests](../../docs/C-RESTORATION-PROGRESS.md#sliding-movement-and-view-calculations)
exercise zero movement, sector queues, fallback, wall sliding and signed
slopes. The driver supplies a synthetic wall and checks the proposed point
at the `keepaway` boundary. Neither `getcliplines` nor `keepaway` receives
credit. The viewport tests check interpolated angles and reciprocal
horizon values including the special center row and reuse on a second
view. VGA register writes and BIOS calls receive static verification only.

The [board and tile checks](../../docs/C-RESTORATION-PROGRESS.md#version-6-boards-tiles-and-palettes)
round-trip two sectors with sprites in reverse status order and check the
file length, rebuilt lists and corrected starting sector. For visibility
the driver supplies just the horizontal ray's intersection with a vertical
portal. The general `lintersect` gets no credit. Real cache reads cover
two synthetic ART files, backward seeking and both lock modes. The tests
also exercise nested tile views, the short-array copy lengths, an absent
palette, a shade-only palette and all 65,536 translucency entries.

The [ART index](../../docs/C-RESTORATION-PROGRESS.md#art-indexing-and-display-modes)
test builds two version-one files and checks tiles 0, 1 and 4,095,
an odd file offset, an empty tile in the gap, all 512 usage bytes and
the one MiB cache floor. It reads the indexed pixels across the file
boundary. The engine links the real `setverts` and BIOS routines.
The test never switches display modes.

WLIB builds `rtport.lib` or `rtport_e.lib` from the three
[port modules](../../docs/C-RESTORATION-PROGRESS.md#port-library-and-intrinsics).
Both maps extract `outp`, `inp` and `outpw` in that order before the
vendor runtime. The test checks `krecip` against the generated table.
The cache begins at offset 19,083 in both engine links. Its 134 sites
now need one record each. The subtotal counts the cache only once.

The tile font test draws two synthetic glyphs from different rows
and columns into a 16 by 8 buffer. It checks the tile-use mask,
transparent endpoints, replacement color and all interior pixels.

The [masked column](../../docs/C-RESTORATION-PROGRESS.md#masked-wall-columns)
test checks empty clips, both paths through the reciprocal table, both
shade limits and linear and planar screen offsets. The restored C calls
`mvlineasm1` and `tvlineasm1` with real six-register arguments. The test
checks the drawn pixels, untouched background and gaps between rows at
two pitches without touching display hardware.
The wall test checks the opaque fallback, tile mask, empty tiles, lazy
loading, flipped vertical scale and paired-column dispatch on a linear
screen. It checks the timer at each exit. The two-column callback belongs
to the driver and receives no credit.

The driver checks a ray with no clip lines, a rounded intersection and
a crossing from the back. It clips a diamond against all four sides and
checks the order and coordinates of the eight output vertices. It also
checks fully visible and fully rejected quads. It creates a synthetic `tables.dat` in the
test directory, verifies the skipped block, angle endpoint, fonts,
brightness and reciprocals, then checks the one-time initialization
guard after removing the file. The square-root initialization callback
only counts calls.

The engine and cache manager have separate `cachesize` variables. The
driver defines the engine's public variable. Watcom emits the cache's
private variable as LPUBDEF and references it with LEXTDEF. The checker
uses each OMF external index to distinguish the two scopes even when
the map contains a public of the same name. The cache instructions
and relocations count once across both builds.

### Build rasterizer

Both engine profiles assemble [raster.asm](raster.asm) from the same
PowerSlave routines as [a.s](../../src/a.s). The original self-modifying
instructions use symbolic labels for their immediate or displacement
fields. The masked four-column loop indexes sixteen 32-byte store slots.
The final slot needs no trailing alignment. TASM 3.1 shortens four close
forward branches even with `near ptr`. The macros select the original
386 near encodings and let the assembler calculate their distances.

The [LameDuke comparison](../../docs/HISTORICAL-PORT-REVIEW.md#lameduke)
identified a frame issue. Declaring the three scratch globals in `_TEXT`
gave the right operand bytes but all 29 data relocations targeted LE
object 1. An empty USE32 `_DATA` contribution gives WLINK the correct
data frame. The 196 code references include 195 instruction fields and
the store dispatch base. WLINK generates all 225 records in both links.
At the original US placement one operand straddles a page and has a
second record. All 3,457 bytes match, including 140 alignment bytes.

The [direct tests](rasttest.c) cover every write mask, row padding,
returned texture positions, paired columns, sprite and slope steps,
and opaque, masked and translucent spans. The tests also exercise the
alternate entries that reuse a previous setup. Together with the
[engine calls](btest.c) they reach every public entry in memory buffers.

### Events and supporting modules

The [event programs](../../tools/check_events_link.py) link the run list
and switches directly. Separate object names let both release profiles
build in the same DOS directory. Each program covers 15 switch and 24
run-list functions. Every instruction in both game objects matches.
The [coverage check](../../tools/wlink_coverage.py) maps complete verified
functions by name to their native locations.

| Program | Instruction bytes | Calls | Native LE records |
| --- | ---: | ---: | ---: |
| Retail | 5,665 | 74 | 324 |
| September | 5,519 | 68 | 314 |

In retail, 178 absolute switch operands need 179 native records because
one spans a page. September has 167 switch operands and 167 records.
The run list contributes 145 retail records and 147 September records.
Each program includes 18 inline bytes for absolute values.

The [driver](evtest.c) sets up a synthetic world and dispatches all six
switch types. It checks key rejection, wall and floor coordinates,
timer expiry, cancellation and the September pause behavior. A chain
of four records exercises dispatch and cleanup around two stale links.
Blast tests check self and owner exclusions, radius boundaries, temporary
collision flags, low-word visibility results, knockback and the damage cap.

The driver supplies the sample world, geometry, sound, status callbacks
and dispatch table. The two counters and both switch pools come from
[switch.c](../../src/c/switch.c). The checker verifies the original
38 or 39 callbacks, the recursion counter, the 289,584-byte event pool
and all 294,719 retail or 294,715 September bytes of driver BSS.

### Packet handling

The [packet checker](../../tools/check_packets_link.py) checks the
input, network and recording objects in their original release profiles.
All three programs include 637 recording bytes and 42 relocations
already counted in the replay target. Each of the three tail jumps
must reach its declared public entry.

| Image | Verified bytes | Native LE records | Calls |
| --- | ---: | ---: | ---: |
| `packets.exe` | 3,577 | 194 | 70 |
| `pkteu.exe` | 3,589 | 194 | 70 |
| `pktsept.exe` | 3,658 | 180 | 82 |

The [driver](pkttest.c) uses memory buffers and a simulated clock for
packet transfers. It checks framing, checksums, retries, acknowledgements,
timeouts, diagnostic output, initialization and shutdown. September also
reads a serial packet from a local array. Exhumed checks the single-node
shortcut. No network, serial device or game is involved.

The tests retain input stacking, recording and playback, controls,
counter wraparound and disconnect checks where applicable. The first
retail stack slot starts 11 bytes before the public symbol, so its test
starts with one entry present. September uses slot zero directly.

### Integer conversion and strings

The [text checker](../../tools/check_texts_link.py) verifies ten consecutive
[Watcom modules](../../docs/C-RESTORATION-PROGRESS.md#integer-conversion-and-strings)
in `rttext.lib` and `rttext_e.lib`. Each archive starts with six common
objects. WLIB then adds four profile-specific objects in a second command
to fit the DOS command line. WLINK extracts them in reference order from
the test driver. The checker verifies the public aliases, four calls,
twelve native CODE relocations and both private digit tables.

The [driver](texttest.c) compares conversion results independently, keeping
the vendor comparison routine out of the restored group. It covers minimum
signed values, nondecimal bases, high bytes, bounded copies, all 32 bytes
of the delimiter map and tokenization with a changing separator set.

### Calendar and other subsystems

The [calendar checker](../../tools/check_calendar_link.py) verifies the
[calendar modules](../../docs/C-RESTORATION-PROGRESS.md#calendar-and-time)
in WLIB order. In `rtcal.lib`, WLINK takes local time, time zone parsing,
the time query, daylight rules, UTC and formatting. The checker verifies
45 calls, the conditional jump to `__parse_tz_` and 43 LE code records.
In `rtcal_e.lib` the clock reader and calendar normalization follow the
time query, giving 49 calls and 67 LE code records. Each image also has
two verified pointers to writable zone names. The PowerSlave test uses
the vendor clock reader and `mktime` outside its matched range.

The [driver](timetest.c) supplies synthetic `TZ` strings and checks
offsets with seconds, long names, Julian and ordinal dates, month rules,
Gregorian centuries, separate result buffers and daylight transitions
across New Year. It checks normalization across month and epoch boundaries.
The input 1969-12-31 23:59:60 normalizes to January 1, 1970 even though
the function returns -1. The tests sample the DOS clock without
depending on the host date or time zone.

The [file checker](../../tools/check_files_link.py) verifies all fifteen
[descriptor and line modules](../../docs/C-RESTORATION-PROGRESS.md#dos-descriptors-and-buffered-input)
in `rtfd.lib` and `rtfd_e.lib`. WLINK extracts `open`, `write`, `fopen`
and `fclose` from the vendor runtime between groups of restored members.
The checker verifies provider order, 16 calls, two tail jumps, six CODE
relocations and the 88-byte mode table contribution. The four vendor
members earn no credit in this test.

The [driver](fdtest.c) creates two files with exclusive access. It tests
the two seek and access entries, a 65,539-byte position, a closed handle,
line input, buffered offsets and formatted output through `vprintf`.
The host checks all six bytes in `FDTEST.DAT` and removal of `FDTEST.TMP`.

The [stream checker](../../tools/check_streams_link.py) verifies two WLIB
archives built from the [five stream modules](../../docs/C-RESTORATION-PROGRESS.md#file-streams).
WLINK searches `rtio.lib` or `rtio_e.lib` before the vendor library.
The map must show that WLINK selected every restored member in order.
The verifier checks private entries, the jump to `__purgefp` and all
22 LE records in each release. Alignment after `fclose` earns no credit.

The [stream driver](iotest.c) opens, appends, reopens and reads a binary
file. It checks double close, slot reuse, allocation past the static table
and Exhumed's response to an invalid reopen mode. The host independently
checks the three bytes in `STREAM.DAT` after the test exits.

The [sequence checker](../../tools/check_frames_link.py) verifies all 15
restored sequence entries and the shared angle module for each release.
Together they account for 3,122 instruction bytes, 189 native LE records
and 18 calls. The numeric target already covers 518 bytes and eight records.
The [driver](sqtest.c) supplies synthetic frame and chunk tables. It checks
sequence loading, tile caching, sprite flips, status and weapon drawing,
underwater pilot light suppression and local or spatial sound callbacks.
For `PlotSequence` it checks all eight directions, chunk order, lighting,
flips, the first tile returned in AX, the floor threshold, minimum shadow
width and multiplayer suppression. The checker verifies sprite and sector
strides in each release and checks the driver's array bounds against the
linker map. The tests use no game assets or audio devices.

The [recording checker](../../tools/check_replay_link.py) covers all five
recording and three save functions, 67 calls and 101 data references.
It checks the ten initialized bytes and 16,394 bytes of recording storage.
The test writes and replays a 16,421-byte sample stream across the 16 KiB
buffer boundary, checks the last partial buffer and loads a synthetic world.
An independent file model checks the six-byte OBOL header, the stream and
both 220,012-byte save slots, down to the last sprite's extra field.

The [color checker](../../tools/check_color_link.py) verifies all six entries,
four calls, 17 data references and [the RGBI palette](../../docs/EGA-PALETTE-DATA.md).
It excludes six alignment bytes from the 827-byte object. [rgb.c](../../src/c/rgb.c)
uses the default `_BSS` for all 265,232 bytes. Following
[EPB's RGB layout](https://github.com/fgsfds/EPB-RE/blob/a82f9e162880e9a22890e4384e086065424846e5/src/mact/rgb.c),
the five tables need only tentative definitions. PowerSlave exports all five.
Its object shrank from 2,545 to 1,808 bytes. The test image remains
21,890 bytes, with the tables now grouped with the default BSS.
Watcom C emits full-width public
offsets for all five arrays. WASM 10.0 truncated the EGA table offset
from 262,144 to zero in a single section. The checker verifies each
location against the debug records and tests signed color differences
that reach into neighboring tables.

The [HMI checker](../../tools/check_hmi_link.py) verifies the order of
the six C modules and the five interrupt routines in [netasm.asm](netasm.asm).
Turbo Assembler 3.1 matches all 213 original helper bytes. WASM 10.0 adds
three operand-size prefixes and reverses five XOR encodings.
[vdata.c](../../src/c/vdata.c) defines the 27 voice variables in a single
500-byte BSS contribution. Explicit zero initializers preserve the order
of the public symbols without storing the zeros in the executable.

The checker follows 308 relative calls and all 429 native relocation records
in the HMI code sections, including four jump table entries. It also verifies
the initialized hexadecimal digit pointer. The instruction totals exclude
19 bytes of dispatch data and alignment. The complete NetBIOS object
includes all 384 bytes and 11 relocations of the send routine.
The [isolated test](hmitest.c)
reads synthetic network and audio settings, checks flags, numbers and
device fields, and writes an INI section. It checks the entire 492-byte
file. It calls no network or audio drivers.

### Objects and moving sectors

The [checker](../../tools/check_objects_link.py) verifies all 26 retail
or 23 September entries in the [object module](../../src/c/object.c).
WLINK resolves 43 calls and 224 code references in retail, 25 calls
and 149 references in September, and one tail jump to `D3PlayFX` in
both. The [driver](objtest.c) supplies the world, sound and dispatch
callbacks.

The tests cover clearance and crushing, stationary sprites, the wall
picture limit and inclusive frame check, both object pools, trail reuse,
channel allocation, movement speeds and drip delay. Both profiles exercise
a two-wall fire trap, an arrow trap, the minimum trigger interval and
the last bob slot. Retail tests all 30 failed spark requests from a screen
explosion, then checks launch velocity, smoke, collision and cleanup.

### Grenades

The [checker](../../tools/check_grenade_link.py) verifies the entire
object, including all eight entry offsets, 40 calls and 196 native LE
records in each release. It checks the original 1,820-byte retail and
1,836-byte September BSS layouts. The player lookup grows from eight
slots to sixteen. The grenade pool always holds 50 records.

The [driver](grentest.c) fills and drains the pool, checks the last
player slot and distinguishes a drop from a throw at the pitch boundary.
It checks wall bounces, radial damage, held fuse expiry, weapon selection
and the airborne, floor and underwater effects. Both original diagnostic
calls pass a string in EAX. The driver checks those strings using the
same register convention. It does not open the separate variadic
monochrome monitor.

### Spiders, rat food and lava

The [checker](../../tools/check_creature_link.py) verifies ten functions,
46 calls and 199 native LE records per release. It checks the three actor
pools, the lava action table and the rat and food storage against the
original debug symbols. Exhumed places a FIFO index between its 50 body
slots and 75 chunk slots. The other releases store the lists together.

The [test](crtest.c) fills all 100 spider and 20 lava slots, alternating
new and existing sprites, then checks both exhausted counters. It
exercises the debris velocities, animation, shade cutoff and removal
order. Nine food searches cover missing entries, invisible chunks,
body picture selection and the two sight lines. The test supplies
the map, sequence results, random draws and engine callbacks. It also
fills all 50 rat slots. The rat cases check negative and positive
angles, both creation paths, the two random samples and the unchanged
counter after two failed allocations.

### Enemy pools

The [checker](../../tools/check_spawns_link.py) verifies six constructors,
their initializers, `GoRoach`, `BuildSoul` and `FuncSoul`. Each release
matches 57 calls and 334 native LE records. It checks the original pool extents, including the lion's run
handles and the Rex, Set and scorpion channels. It also checks that each
linked array fits inside the driver's BSS without overlapping another
public symbol. The September roach constructor is two bytes shorter.

The [test](spawntst.c) fills every slot in all six pools. It alternates
new and existing sprites, checks position and palette selection and
verifies the order and arguments of both run-list registrations. It
also checks the five Anubis drum actions, both roach modes, the three
channel arrays and two failed allocations per pool. Wrapped angles and
signed sine samples distinguish the two separate shifts in roach movement
from a single rounded product.

A Set soul uses a separate run record. Its test checks the initial
height, three random draws, ignored messages, unknown message, wrapping
phase, growth limit and return to a different parent sprite.

### Status display

The [HUD checker](../../tools/check_hud_link.py) compares each complete
[status module](../../src/c/status.c) to its original release and checks
all 62 relative call fixups. The three programs each include six inline
bytes. The checker validates all 660 bytes of original status BSS, the
256-byte initialized block and the layout of the 2,157-byte driver BSS.

The [test driver](hudtest.c) supplies four mask columns, two players and
an animation list. It checks both mask scales, animation expiry across
pages, the inventory sequence and digit carry, borrow and delay. It
also checks drawing order, scoreboard changes, timer rounding and
message priority. September uses a different score shade and timer
position. Exhumed centers the timer in 320 logical pixels and halves
the view offset for high resolution.

### Enemy flight

The [checker](../../tools/check_flying_link.py) matches three wasp and
twelve queen routines with 50 calls and 264 native LE records per release.
The two September actors and their driver use separate objects. The
checker verifies the original 3,204-byte wasp block, the queen's two
storage blocks and the complete 8,639-byte driver BSS. It checks the
different coordinate array order in each game image.

The [test](flytest.c) uses a sparse sine table to check wrapped angles,
signed shifts in both directions, 16-bit truncation and preservation
of vertical velocity. Three body speeds exercise `SetQueenSpeed` while
the head and wasp controls retain their own values. A shift count of
101 checks the 386's five-bit count mask. The wasp cases fill 100 slots
using map sprites and both sizes of new sprites. Small wasps skip one
random draw and deal half damage. Failed spawns leave both counters
unchanged.

The queen cases check map and new sprites, two failed spawns, both
kinds of eggs, exhaustion of the ten slots and double cleanup. One
signed tag subtraction distinguishes the two run-list calling conventions.
The head test checks all 25 history samples and seven tail sprites,
then removes the tail in reverse order. Each removal requests four
chunks, one explosion and five limbs before deleting the sprite.

### Enemy spawning

The [checker](../../tools/check_actors_link.py) verifies three mummy and
eight fish routines, 46 calls and 147 native LE records per release.
It checks the original and linked storage for 150 mummies, 128 fish,
128 limbs and their free stack. In September, `BuildFish` narrows the
sector argument on entry. Both cleanup paths pass a promoted run index
to `FreeRun` and each is one byte shorter than in retail.

The [test](acttest.c) exercises new and existing sprites, palette and
sequence selection, the last slot in each actor pool, failed allocations,
fish bite limits and cleanup order. It checks which mummies revive at
the distance boundary, including blocked sight and a skipped caster.
It tests angle wraparound, both sine table lookups, frame and action
reset, and all three vertical direction choices for an idle fish.

Limb checks cover an empty stack, a nonsequential slot, random velocity,
signed view indices, frame wrap, blood animation, collision and sinking.
The final two ticks test the exact removal threshold and the next step
past it. The 18 inline bytes in `FishBitesEnemy` and 12 in
`CheckMummyRevive` count toward native placement and remain assembly.

### Bubble effects

The [bubble check](../../tools/check_bubbles_link.py) verifies all eight
routines, 81 native LE records and 23 calls per release. WLINK places the
next contribution two bytes after the initialized count and two bytes after
the 2,554-byte uninitialized group. The original debug symbols put the lava
list four bytes beyond the final two-byte machine count. Both alignment
gaps remain outside the credited ranges.

The [driver](bubtest.c) supplies two sectors and deterministic callbacks.
It checks both the player and machine paths, drawing, frame advancement,
cleanup order and slot reuse. A player bubble reaching the surface spawns
a ripple only when the signed low word of the sector link is valid. The
machine waits 75 ticks before the first bubble and 33 for the next with
the supplied random value.

### MACT keyboard and controls

The [input checker](../../tools/check_controls_link.py) verifies both complete
OMF objects against the [native link](controls.lnk). It then checks their
matched functions against each original release. WLINK places 405 keyboard
BSS bytes, three bytes of alignment and 700 bytes of control state. The
828-byte keyboard DATA includes 106 relocated name pointers. The four
control options follow directly.

| Module | Matched instructions | Credited CODE fixups | Total CODE fixups | Calls |
| --- | ---: | ---: | ---: | ---: |
| Keyboard | 979 | 79 | 79 | 9 |
| Controls | 3,467 | 131 | 138 | 39 |

Seven control fixups belong to the direction jump table. The [driver](ktest.c)
uses synthetic samples for the joystick hardware and counts polls in place
of the unresolved button reader. It tests queue capacity and wraparound,
name aliases, held and toggled buttons, menu key suppression, axis limits
and two joystick calibrations. It never installs the keyboard interrupt.
Use the LF endings in the checkout for both modules and the driver.

### Overhead map

The [map checker](../../tools/check_map_link.py) compares both retail
releases against one [automap](automap.lnk) program and checks the
[September variant](mapsept.lnk) separately. WLINK resolves all 14 calls,
including the three calls to the Watcom byte fill helper. Each program
has 71 native LE records in the [map module](../../src/c/map.c). The
original September image has 72 because one four-byte operand in
`UpdateMap` spans two pages. Its two loader records describe the same
field. The standalone placement fits that field on one page.

The [driver](mtest.c) captures line calls in memory. It checks the torch
and freeze gates, high visibility bits, shared walls, missing tiles, height
limits, marker selection and color. A rotated wall distinguishes separate
fixed-point shifts from a shift after adding the products. No test
selects a graphics mode or reads game data.

### Miles audio tracing

The [checker](../../tools/check_ailtrace_link.py) verifies the complete
[trace module](../../src/c/aildebug.c), 635 calls, four tail jumps and
1,195 native LE records. The 36 selected [sample functions](../../src/c/ailss.c)
add 2,125 instruction bytes, 54 calls and 35 records. The sample object
also contains an uncredited user-data getter. The checker verifies
[XMIDI](#xmidi-driver) again in this layout. The table counts it once.

The [offline test](atrtest.c) starts with tracing off, exercises empty
and nonempty sample buffers, then enables tracing and drives the timer
through 360,123 ticks. It checks one nested call, suppression of background
calls, both INI outcomes and a sequence position. It uses memory-backed
drivers and rejects unexpected device operations. The host checks the
entire trace in order, including the repeated sample and INI addresses.

### XMIDI driver

The [checker](../../tools/check_xmidi_link.py) verifies the 58 public
functions in the [source object](../../src/c/ailxmidi.c), their lock
boundaries, all 102 calls and 50 native LE records. Matching excludes
375 alignment bytes. Keep the [LF checkout](../../.gitattributes) for
the source, header and test. Watcom 10.0 GA can leave different bytes
between string constants when compiled with CRLF. With the
[shared types](../../src/c/aildefs.h), Watcom emits zeros at CONST
offsets 37–39 and 65–67 in `ailxmidi.obj`. These two gaps account for
all six changed bytes in the XMIDI test image and earn no credit.

The [driver test](xmitest.c) supplies two in-memory handles, a mock
device header and a 512-byte queue. It checks lock and unlock ranges,
controller replay order, protected channel fallback, buffer limits,
branch lookup, tempo changes and the four-byte integer reader. It
uses no external driver, device or game file.

### CD audio

The [CD checker](../../tools/check_cdaudio_link.py) checks one complete
[MSCDEX module](../../src/c/cdaudio.c) per profile. Each object contains
28 entries, 30 initialized bytes and 496 bytes of BSS. WLINK resolves
54 calls for US and September, and 56 for Exhumed. Each program links
its own CD object first. The retail tests share a driver object.
September uses the earlier symbol names and offline result.

The [driver](cdtest.c) checks lead-in subtraction, frame conversion, the
reused text buffer, no-driver returns and out-of-range requests. These
paths stop before any device request, video interrupt or playback.
`GetVolSize` receives [static checks only](../../docs/C-RESTORATION-PROGRESS.md#cd-audio).

### DOS settings

[Retail](settings.lnk) and [September](setsept.lnk) link the complete
[configuration reader](../../src/c/config.c) with the actual utility,
script, keyboard, file and control modules. The [checker](../../tools/check_settings_link.py)
verifies all six objects in link order. The five shared modules already
receive credit in the script and control targets. Only the configuration
reader adds coverage here.

WLINK resolves 146 calls in retail and 141 in September, plus the tail
jump to `KB_Shutdown`. It emits 136 and 129 CODE records respectively and
170 pointers into the configuration strings in both builds. The
[test driver](cfgtest.c) loads defaults, writes its own `SETUP.CFG` and
reads it back. It checks key overrides, an unknown action, sound volumes,
serial IRQ selection and the high-resolution callback. No input hardware
is initialized. Both targets can share one directory because their
release-specific objects have distinct names.

### MACT scripts and files

The [script checker](../../tools/check_scripts_link.py) verifies 122 functions
across seven complete modules. The response file keeps their original
relative order. The release layouts include other modules between some of
these objects. In the test image WLINK inserts the minimum paragraph fill
after each one and generates all 333 native LE records. The checker
verifies the padding, 285 calls, the tail jump to `filelength` and the
initialized bytes. Private DATA and BSS references must stay in their
own contributions.

| Module | Instruction bytes | Native records | Calls | Following zero bytes |
| --- | ---: | ---: | ---: | ---: |
| `zone` | 1,966 | 34 | 64 | 10 |
| `wad` | 1,861 | 68 | 63 | 5 |
| `util_lib` | 1,064 | 39 | 19 | 7 |
| `scriplib` | 4,584 | 153 | 92 | 0 |
| `mactrand` | 220 | 10 | 3 | 13 |
| `file_lib` | 1,536 | 27 | 44 | 10 |
| `crc` | 80 | 2 | 0 | 0 |

WLIB builds `tables.lib` from `crc16.c`. The checker verifies extraction
and all 512 data bytes. The numeric target already counts the 80 CRC
instruction bytes and two relocations. The WAD count includes the
two-byte inline stack allocation from the verified DOS `malloc.h`.

The driver checks zone splitting, owner invalidation, coalescing, purging,
slot reuse and independent random streams across a table wrap. It reads
a synthetic IWAD and a separate file, looks up names, exercises twenty
cache hits and frees the retagged lump by its new tag. It also
writes a configuration file, reads typed values, parses a separate token
stream and appends to an error log. The checker compares all five files
byte for byte, including CR/LF. Only the game shutdown hook needs a stub.

Use the [checkout's LF endings](../../.gitattributes) for these MACT
sources, their headers and the driver. Keep the published `_rt_rand.h`
unchanged. Watcom 10.0 can retain line endings in alignment bytes between
strings. These bytes receive no instruction credit.

This target also uses Watcom 10.0 GA `math387r.lib` for `strtod` and
`emu387.lib` for floating-point support. The checker pins both archives.
They are test dependencies only.

## Padding in the MACT test images

After switching the keyboard and script globals to default `_BSS`, the
old and new images had identical code, public offsets and ordered LE
records. The controls image changed in 131 bytes between strings and two
bytes after the Pause sequence. The scripts image changed in six bytes
between strings. Both settings images changed in those same 139 bytes.
The tests pin the complete new files, including padding. Keep the
[checkout line endings](../../.gitattributes) for these sources.

## Runtime and layout

The forty-eight standalone tests link Watcom's `clib3r.lib` conventionally.
The CRT supplies `_cstart_` and a 4 KiB stack. Only the matching instructions
in the first table receive credit. The [full builds](../../docs/C-RESTORATION-PROGRESS.md#measured-coverage)
consume no precompiled code.

| Image | CODE bytes | Source object bytes | Test driver | Runtime and layout |
| --- | ---: | ---: | ---: | ---: |
| `cache.exe` | 12,243 | 1,951 | 245 | 10,047 |
| `engine.exe` | 49,049 | 24,508 | 12,893 | 11,648 |
| `engine_e.exe` | 49,049 | 24,504 | 12,893 | 11,652 |
| `grenades.exe` | 14,323 | 2,840 | 5,417 | 6,066 |
| `grensept.exe` | 17,363 | 2,839 | 5,417 | 9,107 |
| `creature.exe` | 14,771 | 2,795 | 5,922 | 6,054 |
| `crsept.exe` | 14,771 | 2,789 | 5,924 | 6,058 |
| `spawns.exe` | 16,595 | 4,328 | 6,039 | 6,228 |
| `spwnsept.exe` | 16,595 | 4,326 | 6,039 | 6,230 |
| `hud.exe` | 18,148 | 4,588 | 4,361 | 9,199 |
| `hudeu.exe` | 18,148 | 4,591 | 4,361 | 9,196 |
| `hudsept.exe` | 18,148 | 4,586 | 4,361 | 9,201 |
| `flying.exe` | 18,723 | 3,584 | 9,074 | 6,065 |
| `flysept.exe` | 18,707 | 3,583 | 9,064 | 6,060 |
| `actors.exe` | 15,139 | 2,659 | 6,426 | 6,054 |
| `actsept.exe` | 15,139 | 2,657 | 6,428 | 6,054 |
| `bubbles.exe` | 9,123 | 1,278 | 1,790 | 6,055 |
| `bubsept.exe` | 12,163 | 1,277 | 1,776 | 9,110 |
| `events.exe` | 17,116 | 5,665 | 5,216 | 6,235 |
| `evsept.exe` | 16,963 | 5,519 | 5,211 | 6,233 |
| `objects.exe` | 15,372 | 3,744 | 5,582 | 6,046 |
| `objsept.exe` | 16,096 | 2,680 | 4,320 | 9,096 |
| `packets.exe` | 20,925 | 3,577 | 4,760 | 12,588 |
| `pkteu.exe` | 21,037 | 3,589 | 4,867 | 12,581 |
| `pktsept.exe` | 17,119 | 3,658 | 3,777 | 9,684 |
| `frames.exe` | 16,147 | 3,122 | 3,906 | 9,119 |
| `controls.exe` | 16,468 | 4,540 | 1,411 | 10,517 |
| `automap.exe` | 9,828 | 2,133 | 1,638 | 6,057 |
| `mapsept.exe` | 9,844 | 2,172 | 1,608 | 6,064 |
| `cdus.exe` | 14,646 | 3,881 | 531 | 10,234 |
| `cdeu.exe` | 14,860 | 3,906 | 531 | 10,423 |
| `cdsept.exe` | 14,662 | 3,884 | 532 | 10,246 |
| `settings.exe` | 50,046 | 14,563 | 1,116 | 34,367 |
| `setsept.exe` | 49,934 | 14,458 | 1,106 | 34,370 |
| `scripts.exe` | 48,686 | 11,475 | 2,379 | 34,832 |
| `texts.exe` | 8,188 | 820 | 1,305 | 6,063 |
| `texts_e.exe` | 8,236 | 879 | 1,305 | 6,052 |
| `calendar.exe` | 10,771 | 2,572 | 1,435 | 6,764 |
| `calend_e.exe` | 11,155 | 3,398 | 1,517 | 6,240 |
| `files.exe` | 12,503 | 749 | 891 | 10,863 |
| `files_e.exe` | 12,519 | 765 | 891 | 10,863 |
| `streams.exe` | 8,559 | 1,285 | 564 | 6,710 |
| `streame.exe` | 8,687 | 1,375 | 594 | 6,718 |
| `replay.exe` | 14,965 | 1,716 | 555 | 12,694 |
| `color.exe` | 7,331 | 827 | 447 | 6,057 |
| `hmi.exe` | 28,835 | 16,189 | 624 | 12,022 |
| `xmidi.exe` | 17,564 | 6,964 | 4,299 | 6,301 |
| `ailtrace.exe` | 49,027 | 29,461 | 2,644 | 16,922 |

The [shared verifier](../../tools/wlink_verification.py) compares OMF
contributions with the map, checks symbolic call destinations and validates
the LE sites, classes, widths, targets and signed addends. Compact DGROUP
placements can shorten the stored target field to 16 bits. The relocated
operand is still 32 bits. The C verifier independently checks each release's
original field widths and addresses. All forty-nine targets use two LE objects.
The full releases require three, including the real-mode handler.

Independent fresh builds reproduced these complete files. OMF dependency
timestamps and record checksums can vary.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `numerics.exe` | 28,188 | `8b79fc38eb2adb4a63b58b53a7717709ee3780379320db20dcf5cccf228e3c5d` |
| `cache.exe` | 26,778 | `b3af743c577992975cc0732267dc7205eceafa4898b7b86f0117a4bf72c161ed` |
| `engine.exe` | 77,784 | `10dffc18152f05fd78a36eea9bc42b853ef4462ebcb90e0a01f44c54813e6fd4` |
| `engine_e.exe` | 77,784 | `b130b09640f25a87c115a6a105cd9a0f4c03ca73928e705743588413a8c0eee3` |
| `grenades.exe` | 37,646 | `470937da720a55deb095cb9b51a12b04631342cb99626dbf7d824ca50200dc84` |
| `grensept.exe` | 41,786 | `404e2137fec7dc612642944afee26486e899b1aa1c564506326df3a810408a2e` |
| `creature.exe` | 37,598 | `26455606d087c4f8f962328f957c168e8a3a34c571dbe1459d3ea9ab02550493` |
| `crsept.exe` | 37,598 | `3f194b3e36d5772ad7af0dfe0db8be9d4113fdb94d687c5c853ffedc1614a05e` |
| `spawns.exe` | 44,498 | `3fb1d508122d4fd99969829647d3fc927b85c040969931e2be7ec54be966238b` |
| `spwnsept.exe` | 44,498 | `1c3dd95da3de6511bba3e97c6864415510ed5eddd4ee38c50192970548135ba2` |
| `hud.exe` | 40,794 | `08ec46d2e796f61efbe301945e9ad559f68db973bc8e97c20b4eeabac1225064` |
| `hudeu.exe` | 40,794 | `c861c8b25fe6ebd10799efd8c2138e6b0149e6aa0f8510322c47f2f357016e24` |
| `hudsept.exe` | 40,794 | `81d40794081676bdc0c56b9d016c9893d2925e789d57450c01aab7b4899c87c5` |
| `flying.exe` | 45,938 | `8734b2cd58f6dcfa53da739f3de0aa9be0376a79e08b05bb4da68d0e292420d1` |
| `flysept.exe` | 45,938 | `11365ef4ebd2fceef972a7d4cf77ca7d30023d29b32f2de3ded0eadc485ac33b` |
| `actors.exe` | 38,074 | `eaeea01c8d401ef3e1f8343c8686b4467d1d4e890c992a35adba30627e27047a` |
| `actsept.exe` | 38,078 | `b9d9af4b4b0942d9ce55235d5e01d9340b906aa53c97584d09a154fc05988e7d` |
| `bubbles.exe` | 28,230 | `b4cd2fbf388a6efa1ee1e661811a39f7c4b1ad4c766e10052c42ac45ba52c301` |
| `bubsept.exe` | 28,274 | `4d9952a7d63f0cef72ce49500e95101ef56f0b74178ee476aa46b225363e6aa3` |
| `events.exe` | 41,382 | `9775e4c606f52145f143ab9d2a464fffbc2af2438edeb52e9a194420e5d83710` |
| `evsept.exe` | 41,410 | `71ed6645cc1d0ea1f6f0288375ac6396552ba0534af0e43bcffc73b1c95ad785` |
| `objects.exe` | 38,130 | `20676f3c4e18a16ec0afc6d5a3ac636f92938426119228eaa620a4f5a4e211b0` |
| `objsept.exe` | 35,694 | `4a444fb18a33ae0a85fc98bf4255852afefc328471aa4a3ad5f98108c53f6e4d` |
| `packets.exe` | 45,188 | `e20a2d974358680c40ca5f7d2ad882647948ab480b72c7a63e7731d9972c3dc8` |
| `pkteu.exe` | 45,268 | `245877790adeaa8da271c1ca451a066bd49fc486bde661b930227c1fbc07b74f` |
| `pktsept.exe` | 39,602 | `315a560bee9df0a1d65345a1f7f1783158e54390b992fa392f32a525d8660643` |
| `frames.exe` | 47,506 | `70e9350abf5dd3a0bd183e20539c615aa31781c13a039ce7a6799047e12c7bb5` |
| `controls.exe` | 37,950 | `c4d8ad0f9fd99090bf59a72ff534c5dafbf1287bd89f9961bdd8b31be8b2563f` |
| `automap.exe` | 26,906 | `184a64de9d7bcfaf761b86876e361931f7d89e20df6778091c1823fde953ac8e` |
| `mapsept.exe` | 26,890 | `018c15d49dfb9379cfabd93b0e4246471c6ed1e18cae6cae2ed9a3a84acedbcc` |
| `cdus.exe` | 31,458 | `6a02f864d84aebe72d09425f5da5b566f0a494fedd2b35e650a5bc1b088b7811` |
| `cdeu.exe` | 31,490 | `efd2188d7715725d2bbb90ce1174acf41625feab35aea88eb3c35475ee7a8da4` |
| `cdsept.exe` | 31,458 | `83895892d2029cf6a6b0d789bf84dac672a9a5bbb615129b94230a9a87d6f885` |
| `settings.exe` | 84,022 | `48a76d0f6ab2dab073319263e6f0d963ed0f994fd8610de1495d3c77e67cc009` |
| `setsept.exe` | 83,482 | `3c64bbead20d63f4a33c122de3d05b2cbe2b164994c4840b57fc1de2e5d9ec79` |
| `scripts.exe` | 77,748 | `5619c95a9df50e8920408c2fd24b6bfcb79a5281342f059ca91c714db375485b` |
| `texts.exe` | 22,398 | `b7bb260815482be520453c4f41ebd0837bd1ee0365c980ace68ea03cc87219f9` |
| `texts_e.exe` | 26,494 | `4b20c20e44602e8b2db413f296c36fcf675d3e34f6961b3b29250a59d301f214` |
| `calendar.exe` | 26,490 | `4783635ca5ab9c18e18d538a982562d273fcf876980b1a716a3f267eb302e6cb` |
| `calend_e.exe` | 27,006 | `077c49db53cba2733bb359e3a3b409a5afe19c59f2662615568f54e979959aae` |
| `files.exe` | 29,636 | `e4b6bcbb0a3f03bb4e6f15dc52b10370c699697404030fb2023093cba16bfb09` |
| `files_e.exe` | 29,636 | `54b5b8b85c445f108604d13c21d58c8640b42be4b600bc171ed557dd44b60b00` |
| `streams.exe` | 25,472 | `42c1cc9a5c6a2acf0159d531cc9340ee1368386c8aa1e0bcb94828f75dac96e8` |
| `streame.exe` | 25,472 | `2746b213fbbc83c6727de818f1298b2629c239a6f482604185bd007c59a0f60e` |
| `replay.exe` | 30,664 | `be2f1e0109ef135084e9db30eea49d6630e3a4c5d8f01ce1d7d9a442e368e8f7` |
| `color.exe` | 21,890 | `b14ef2afe1df0a23c4aba585ae1306e100965b0efbfb75568c19f3d6f52d4649` |
| `hmi.exe` | 50,794 | `e2c869d08293ac0bd40ed01e1abe616446ff3597baa530920548185ed5d69ecf` |
| `xmidi.exe` | 39,494 | `b05449c4877687260b8e5946c615bc7ef67499e684f9b82e2581eb751f73dd9c` |
| `ailtrace.exe` | 80,362 | `2b3a04b9d52c669ebb08ee7688f7624328153f67bb25a4fcca88939f50a3c523` |
