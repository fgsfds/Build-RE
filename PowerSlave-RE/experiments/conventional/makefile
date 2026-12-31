cc = wcc386
cflags = /s /bt=dos
numflags = $(cflags) /5r /ox
crcflags = $(cflags) /5r /otexan
engineflags = $(cflags) /4r /or
gameflags = $(cflags) /4r /ox /i=.

all: numerics.exe .symbolic

random.obj: random.c makefile
    $(cc) $*.c $(numflags) /fo=$@

trigdat.obj: trigdat.c trigdat.h makefile
abs.obj: abs.c makefile

crc.obj: crc.c crc.h makefile
    $(cc) $*.c $(crcflags) /fo=$@

ctstate.obj: ctstate.c control.h makefile
    $(cc) $*.c $(numflags) /fo=$@

crc16.obj: crc16.c makefile
    $(cc) $*.c $(crcflags) /fo=$@

tables.lib: crc16.obj makefile
    wlib -q -n $@ +crc16.obj

numerics.exe: random.obj trigdat.obj ctstate.obj crc.obj abs.obj tables.lib numbers.lnk
    wlink @numbers.lnk

.c.obj:
    $(cc) $*.c $(engineflags) /fo=$@

grpslot.obj: grpslot.c grpslot.h makefile
cache1d.obj: cache1d.c cache1d.h grpslot.h makefile

ctest.obj: ctest.c cache1d.h makefile
    $(cc) $*.c $(cflags) /4r /ox /fo=$@

cache.exe: grpslot.obj cache1d.obj ctest.obj cache.lnk clib3r.lib
    wlink @cache.lnk

record.obj: record.c record.h save.h stdio.h makefile
    $(cc) $*.c $(gameflags) /fo=$@

save.obj: save.c save.h build95.h stdio.h makefile
    $(cc) $*.c $(gameflags) /fo=$@

rtest.obj: rtest.c record.h save.h build95.h stdio.h makefile
    $(cc) $*.c $(gameflags) /fo=$@

replay.exe: record.obj save.obj rtest.obj replay.lnk clib3r.lib
    wlink @replay.lnk

rgb.obj: rgb.c rgb.h conio.h makefile
    $(cc) $*.c $(crcflags) /i=. /fo=$@

coltest.obj: coltest.c rgb.h stdio.h makefile
    $(cc) $*.c $(gameflags) /fo=$@

color.exe: rgb.obj coltest.obj color.lnk clib3r.lib
    wlink @color.lnk

hmiflags = $(cflags) /4r /od /d2 /i=.

netasm.obj: netasm.asm makefile
raster.obj: raster.asm makefile
netasm.obj raster.obj:
    tasm /m2 /ml $*.asm,$@

ipx.obj: ipx.c hminet.h hmiregs.h dos.h i86.h makefile
    $(cc) $*.c $(hmiflags) /fo=$@

ipx_mono.obj: ipx_mono.c makefile
    $(cc) $*.c $(hmiflags) /fo=$@

vdata.obj: vdata.c hmisos.h makefile
    $(cc) $*.c $(hmiflags) /fo=$@

vinit.obj: vinit.c hmiini.h hmisos.h makefile
    $(cc) $*.c $(hmiflags) /fo=$@

profile.obj: profile.c hmiini.h makefile
    $(cc) $*.c $(hmiflags) /fo=$@

netbios.obj: netbios.c hminet.h hmiregs.h dos.h i86.h makefile
    $(cc) $*.c $(hmiflags) /fo=$@

netnow.obj: netnow.c hminet.h dos.h i86.h makefile
    $(cc) $*.c $(hmiflags) /fo=$@

hmitest.obj: hmitest.c hmisos.h hmiini.h stdio.h makefile
    $(cc) $*.c $(gameflags) /fo=$@

hmiobjects = netasm.obj ipx.obj ipx_mono.obj vdata.obj vinit.obj profile.obj netbios.obj netnow.obj

hmi.exe: $(hmiobjects) hmitest.obj hmi.lnk clib3r.lib
    wlink @hmi.lnk

engine.obj: engine.c build95.h buildaux.h engvideo.h cache1d.h dos.h i86.h makefile
    $(cc) $*.c $(engineflags) /i=. /fo=$@

btest.obj: btest.c build95.h engvideo.h cache1d.h makefile
rasttest.obj: rasttest.c makefile
btest.obj rasttest.obj:
    $(cc) $*.c $(gameflags) /fo=$@

engine.exe: engine.obj grpslot.obj cache1d.obj raster.obj rasttest.obj btest.obj engine.lnk rtport.lib clib3r.lib
engine_e.exe: engine.obj grpslot.obj cache1d.obj raster.obj rasttest.obj btest.obj engine_e.lnk rtport_e.lib clib3r.lib
engine.exe engine_e.exe:
    wlink @$*.lnk

eventhdr = build95.h player.h channel.h sound.h
switchhdr = $(eventhdr) status.h switch.h stdarg.h
testhdr = $(eventhdr) status.h switch.h runlist.h

runlist.obj: runlist.c runlist.h trigdat.h buildaux.h $(eventhdr) makefile
    $(cc) $*.c $(gameflags) /fo=$@

switch.obj: switch.c $(switchhdr) makefile
    $(cc) $*.c $(gameflags) /fo=$@

evtest.obj: evtest.c $(testhdr) makefile
    $(cc) $*.c $(gameflags) /fo=$@

events.exe: runlist.obj switch.obj evtest.obj events.lnk clib3r.lib
    wlink @events.lnk

septflags = $(gameflags) /dRELEASE_SEPT

runlis_s.obj: runlist.c runlist.h trigdat.h buildaux.h $(eventhdr) makefile
    $(cc) runlist.c $(septflags) /fo=$@

switch_s.obj: switch.c $(switchhdr) makefile
    $(cc) switch.c $(septflags) /fo=$@

evtest_s.obj: evtest.c $(testhdr) makefile
    $(cc) evtest.c $(septflags) /fo=$@

evsept.exe: runlis_s.obj switch_s.obj evtest_s.obj evsept.lnk clib3r.lib
    wlink @evsept.lnk

grenhdr = grenade.h build95.h anims.h player.h sequence.h sound.h makefile

grenade.obj: grenade.c $(grenhdr)
    $(cc) $*.c $(gameflags) /fo=$@

grentest.obj: grentest.c $(grenhdr)
    $(cc) $*.c $(gameflags) /fo=$@

grenades.exe: grenade.obj grentest.obj grenades.lnk clib3r.lib
    wlink @grenades.lnk

grenad_s.obj: grenade.c $(grenhdr) stdio.h
    $(cc) grenade.c $(septflags) /fo=$@

grente_s.obj: grentest.c $(grenhdr)
    $(cc) grentest.c $(septflags) /fo=$@

grensept.exe: grenad_s.obj grente_s.obj grensept.lnk clib3r.lib
    wlink @grensept.lnk

creathdr = creature.h actors.h build95.h sequence.h makefile

spider.obj: spider.c $(creathdr)
    $(cc) $*.c $(gameflags) /fo=$@

rat.obj: rat.c $(creathdr)
    $(cc) $*.c $(gameflags) /fo=$@

lavadude.obj: lavadude.c $(creathdr)
    $(cc) $*.c $(gameflags) /fo=$@

crtest.obj: crtest.c $(creathdr)
    $(cc) $*.c $(gameflags) /fo=$@

creature.exe: spider.obj rat.obj lavadude.obj crtest.obj creature.lnk clib3r.lib
    wlink @creature.lnk

spider_s.obj: spider.c $(creathdr)
    $(cc) spider.c $(septflags) /fo=$@

rat_s.obj: rat.c $(creathdr)
    $(cc) rat.c $(septflags) /fo=$@

lava_s.obj: lavadude.c $(creathdr)
    $(cc) lavadude.c $(septflags) /fo=$@

crtest_s.obj: crtest.c $(creathdr)
    $(cc) crtest.c $(septflags) /fo=$@

crsept.exe: spider_s.obj rat_s.obj lava_s.obj crtest_s.obj crsept.lnk clib3r.lib
    wlink @crsept.lnk

spawnhdr = spawns.h actors.h sequence.h build95.h makefile

anubis.obj: anubis.c $(spawnhdr)
    $(cc) $*.c $(gameflags) /fo=$@

lion.obj: lion.c $(spawnhdr)
    $(cc) $*.c $(gameflags) /fo=$@

rex.obj: rex.c $(spawnhdr)
    $(cc) $*.c $(gameflags) /fo=$@

set.obj: set.c $(spawnhdr)
    $(cc) $*.c $(gameflags) /fo=$@

scorp.obj: scorp.c $(spawnhdr)
    $(cc) $*.c $(gameflags) /fo=$@

roach.obj: roach.c $(spawnhdr)
    $(cc) $*.c $(gameflags) /fo=$@

spawntst.obj: spawntst.c $(spawnhdr)
    $(cc) $*.c $(gameflags) /fo=$@

spawns.exe: anubis.obj lion.obj rex.obj set.obj scorp.obj roach.obj spawntst.obj spawns.lnk clib3r.lib
    wlink @spawns.lnk

anubis_s.obj: anubis.c $(spawnhdr)
    $(cc) anubis.c $(septflags) /fo=$@

lion_s.obj: lion.c $(spawnhdr)
    $(cc) lion.c $(septflags) /fo=$@

rex_s.obj: rex.c $(spawnhdr)
    $(cc) rex.c $(septflags) /fo=$@

set_s.obj: set.c $(spawnhdr) stdio.h
    $(cc) set.c $(septflags) /fo=$@

roach_s.obj: roach.c $(spawnhdr)
    $(cc) roach.c $(septflags) /fo=$@

spwnsept.exe: anubis_s.obj lion_s.obj rex_s.obj set_s.obj scorp.obj roach_s.obj spawntst.obj spwnsept.lnk clib3r.lib
    wlink @spwnsept.lnk

hudhdr = build95.h cache1d.h player.h sequence.h status.h hud.h makefile

status.obj: status.c $(hudhdr) buildaux.h string.h stdarg.h
    $(cc) status.c $(gameflags) /fo=$@

hudtest.obj: hudtest.c $(hudhdr)
    $(cc) hudtest.c $(gameflags) /fo=$@

hud.exe: status.obj hudtest.obj hud.lnk clib3r.lib
    wlink @hud.lnk

status_e.obj: status.c $(hudhdr) buildaux.h string.h stdarg.h
    $(cc) status.c $(gameflags) /dRELEASE_EU /fo=$@

hudtes_e.obj: hudtest.c $(hudhdr)
    $(cc) hudtest.c $(gameflags) /dRELEASE_EU /fo=$@

hudeu.exe: status_e.obj hudtes_e.obj hudeu.lnk clib3r.lib
    wlink @hudeu.lnk

status_s.obj: status.c $(hudhdr) buildaux.h string.h stdarg.h
    $(cc) status.c $(septflags) /fo=$@

hudtes_s.obj: hudtest.c $(hudhdr)
    $(cc) hudtest.c $(septflags) /fo=$@

hudsept.exe: status_s.obj hudtes_s.obj hudsept.lnk clib3r.lib
    wlink @hudsept.lnk

flyhdr = flying.h actors.h build95.h sequence.h anims.h makefile

wasp.obj: wasp.c $(flyhdr)
    $(cc) $*.c $(gameflags) /fo=$@

queen.obj: queen.c $(flyhdr)
    $(cc) $*.c $(gameflags) /fo=$@

flytest.obj: flytest.c $(flyhdr)
    $(cc) $*.c $(gameflags) /fo=$@

flying.exe: wasp.obj queen.obj flytest.obj flying.lnk clib3r.lib
    wlink @flying.lnk

wasp_s.obj: wasp.c $(flyhdr)
    $(cc) wasp.c $(septflags) /fo=$@

queen_s.obj: queen.c $(flyhdr)
    $(cc) queen.c $(septflags) /fo=$@

flytes_s.obj: flytest.c $(flyhdr)
    $(cc) flytest.c $(septflags) /fo=$@

flysept.exe: wasp_s.obj queen_s.obj flytes_s.obj flysept.lnk clib3r.lib
    wlink @flysept.lnk

actorhdr = actors.h build95.h anims.h sequence.h makefile

mummy.obj: mummy.c actors.h build95.h makefile
    $(cc) $*.c $(gameflags) /fo=$@

fish.obj: fish.c $(actorhdr) buildaux.h
    $(cc) $*.c $(gameflags) /fo=$@

acttest.obj: acttest.c $(actorhdr)
    $(cc) $*.c $(gameflags) /fo=$@

actors.exe: mummy.obj fish.obj acttest.obj actors.lnk clib3r.lib
    wlink @actors.lnk

mummy_s.obj: mummy.c actors.h build95.h makefile
    $(cc) mummy.c $(septflags) /fo=$@

fish_s.obj: fish.c $(actorhdr) buildaux.h
    $(cc) fish.c $(septflags) /fo=$@

acttes_s.obj: acttest.c $(actorhdr)
    $(cc) acttest.c $(septflags) /fo=$@

actsept.exe: mummy_s.obj fish_s.obj acttes_s.obj actsept.lnk clib3r.lib
    wlink @actsept.lnk

bubblehdr = build95.h anims.h

bubbles.obj: bubbles.c $(bubblehdr) makefile
    $(cc) $*.c $(gameflags) /fo=$@

bubtest.obj: bubtest.c $(bubblehdr) makefile
    $(cc) $*.c $(gameflags) /fo=$@

bubbles.exe: bubbles.obj bubtest.obj bubbles.lnk clib3r.lib
    wlink @bubbles.lnk

bubble_s.obj: bubbles.c $(bubblehdr) stdio.h makefile
    $(cc) bubbles.c $(septflags) /fo=$@

bubtes_s.obj: bubtest.c $(bubblehdr) makefile
    $(cc) bubtest.c $(septflags) /fo=$@

bubsept.exe: bubble_s.obj bubtes_s.obj bubsept.lnk clib3r.lib
    wlink @bubsept.lnk

packethdr = build95.h input.h net.h player.h status.h makefile

input.obj: input.c $(packethdr) record.h string.h
net.obj: net.c $(packethdr) keyboard.h
pkttest.obj: pkttest.c $(packethdr) record.h save.h stdarg.h string.h
input.obj net.obj pkttest.obj:
    $(cc) $*.c $(gameflags) /fo=$@

net_e.obj: net.c $(packethdr) keyboard.h
    $(cc) net.c $(gameflags) /dRELEASE_EU /fo=$@

pktest_e.obj: pkttest.c $(packethdr) record.h save.h stdarg.h string.h
    $(cc) pkttest.c $(gameflags) /dRELEASE_EU /fo=$@

input_s.obj: input.c $(packethdr) record.h
    $(cc) input.c $(septflags) /fo=$@

net_s.obj: net.c $(packethdr) keyboard.h
    $(cc) net.c $(septflags) /fo=$@

pktest_s.obj: pkttest.c $(packethdr) record.h save.h stdarg.h string.h
    $(cc) pkttest.c $(septflags) /fo=$@

packets.exe: input.obj net.obj record.obj pkttest.obj packets.lnk clib3r.lib
pkteu.exe: input.obj net_e.obj record.obj pktest_e.obj pkteu.lnk clib3r.lib
pktsept.exe: input_s.obj net_s.obj record.obj pktest_s.obj pktsept.lnk clib3r.lib
packets.exe pkteu.exe pktsept.exe:
    wlink @$*.lnk

seqhdr = build95.h sequence.h sound.h trigdat.h

sequence.obj: sequence.c $(seqhdr) makefile
    $(cc) $*.c $(gameflags) /fo=$@

sqtest.obj: sqtest.c $(seqhdr) makefile
    $(cc) $*.c $(gameflags) /fo=$@

frames.exe: sequence.obj trigdat.obj sqtest.obj frames.lnk clib3r.lib
    wlink @frames.lnk

rtflags = $(cflags) /5r /or /ms /r /zp1 /i=.
rtflags_e = $(rtflags) /dRELEASE_EU

allocfp.obj fopen.obj fclose.obj flushall.obj ioexit.obj iotest.obj: rtstream.h makefile
    $(cc) $*.c $(rtflags) /fo=$@

allocfp.obj: allocfp.c
fopen.obj: fopen.c
fclose.obj: fclose.c
flushall.obj: flushall.c
ioexit.obj: ioexit.c
iotest.obj: iotest.c

rtio.lib: allocfp.obj fopen.obj fclose.obj flushall.obj ioexit.obj makefile
    wlib -q -n $@ +allocfp.obj +fopen.obj +fclose.obj +flushall.obj +ioexit.obj

streams.exe: iotest.obj rtio.lib streams.lnk clib3r.lib
    wlink @streams.lnk

allocf_e.obj: allocfp.c rtstream.h makefile
    $(cc) allocfp.c $(rtflags_e) /fo=$@

fopen_e.obj: fopen.c rtstream.h makefile
    $(cc) fopen.c $(rtflags_e) /fo=$@

fclose_e.obj: fclose.c rtstream.h makefile
    $(cc) fclose.c $(rtflags_e) /fo=$@

ioexit_e.obj: ioexit.c rtstream.h makefile
    $(cc) ioexit.c $(rtflags_e) /fo=$@

iotest_e.obj: iotest.c rtstream.h makefile
    $(cc) iotest.c $(rtflags_e) /fo=$@

rtio_e.lib: allocf_e.obj fopen_e.obj fclose_e.obj flushall.obj ioexit_e.obj makefile
    wlib -q -n $@ +allocf_e.obj +fopen_e.obj +fclose_e.obj +flushall.obj +ioexit_e.obj

streame.exe: iotest_e.obj rtio_e.lib streame.lnk clib3r.lib
    wlink @streame.lnk

mactflags = $(cflags) /5r /otexan /i=.
scriptobjs = wad.obj util_lib.obj scriplib.obj mactrand.obj file_lib.obj sctest.obj

zone.obj: zone.c zone.h file_lib.h dos.h i86.h string.h makefile
    $(cc) $*.c $(mactflags) /oe=25 /fo=$@

wad.obj: wad.c wad.h file_lib.h zone.h crc.h string.h malloc.h makefile
util_lib.obj: util_lib.c dos.h i86.h conio.h stdarg.h makefile
mactrand.obj: mactrand.c mactrand.h _rt_rand.h dos.h i86.h makefile

scriplib.obj: scriplib.c scriplib.h file_lib.h stdarg.h string.h makefile
file_lib.obj: file_lib.c file_lib.h stdarg.h string.h makefile
sctest.obj: sctest.c wad.h scriplib.h file_lib.h zone.h mactrand.h string.h makefile
$(scriptobjs):
    $(cc) $*.c $(mactflags) /fo=$@

scripts.exe: zone.obj $(scriptobjs) crc.obj tables.lib scripts.lnk clib3r.lib math387r.lib emu387.lib
    wlink @scripts.lnk

ctrlobjs = keyboard.obj control.obj ktest.obj

keyboard.obj: keyboard.c keyboard.h dos.h i86.h conio.h makefile
control.obj: control.c control.h dos.h i86.h conio.h makefile
ktest.obj: ktest.c control.h keyboard.h makefile
$(ctrlobjs):
    $(cc) $*.c $(mactflags) /fo=$@

controls.exe: $(ctrlobjs) controls.lnk clib3r.lib
    wlink @controls.lnk

# Keep both configuration profiles buildable in one directory.
cfgmods = util_lib.obj scriplib.obj keyboard.obj file_lib.obj control.obj
cfglibs = clib3r.lib math387r.lib emu387.lib
cfghdrs = config.h scriplib.h keyboard.h control.h stdio.h string.h makefile

config.obj: config.c $(cfghdrs) file_lib.h dos.h i86.h time.h
    $(cc) config.c $(gameflags) /fo=$@

cfgsep.obj: config.c $(cfghdrs) file_lib.h dos.h i86.h time.h
    $(cc) config.c $(gameflags) /dRELEASE_SEPT /fo=$@

cfgtest.obj: cfgtest.c $(cfghdrs)
    $(cc) cfgtest.c $(mactflags) /fo=$@

cfgtes_s.obj: cfgtest.c $(cfghdrs)
    $(cc) cfgtest.c $(mactflags) /dRELEASE_SEPT /fo=$@

settings.exe: config.obj $(cfgmods) cfgtest.obj settings.lnk $(cfglibs)
    wlink @settings.lnk

setsept.exe: cfgsep.obj $(cfgmods) cfgtes_s.obj setsept.lnk $(cfglibs)
    wlink @setsept.lnk

# Three independent MSCDEX profiles share source and Watcom headers.
cdhdr = dos.h i86.h stdio.h string.h makefile

cdus.obj: cdaudio.c $(cdhdr)
    $(cc) cdaudio.c $(gameflags) /dRELEASE_US /fo=$@

cdeu.obj: cdaudio.c $(cdhdr)
    $(cc) cdaudio.c $(gameflags) /dRELEASE_EU /fo=$@

cdsept.obj: cdaudio.c $(cdhdr)
    $(cc) cdaudio.c $(gameflags) /dRELEASE_SEPT /fo=$@

cdtest.obj: cdtest.c stdio.h string.h makefile
    $(cc) cdtest.c $(gameflags) /fo=$@

cdtest_s.obj: cdtest.c stdio.h string.h makefile
    $(cc) cdtest.c $(gameflags) /dRELEASE_SEPT /fo=$@

cdus.exe: cdus.obj cdtest.obj cdus.lnk clib3r.lib
cdeu.exe: cdeu.obj cdtest.obj cdeu.lnk clib3r.lib
cdsept.exe: cdsept.obj cdtest_s.obj cdsept.lnk clib3r.lib
cdus.exe cdeu.exe cdsept.exe:
    wlink @$*.lnk

maphdr = build95.h player.h makefile

map.obj: map.c buildaux.h $(maphdr)
mtest.obj: mtest.c $(maphdr)
map.obj mtest.obj:
    $(cc) $*.c $(gameflags) /fo=$@

map_s.obj: map.c buildaux.h $(maphdr)
    $(cc) map.c $(septflags) /fo=$@

mtest_s.obj: mtest.c $(maphdr)
    $(cc) mtest.c $(septflags) /fo=$@

automap.exe: map.obj mtest.obj automap.lnk clib3r.lib
mapsept.exe: map_s.obj mtest_s.obj mapsept.lnk clib3r.lib
automap.exe mapsept.exe:
    wlink @$*.lnk

timehdr = rttime.h makefile
calobjs = asctime.obj gmtime.obj localtim.obj timeutil.obj time.obj tzset.obj
caleobjs = asctim_e.obj gmtime_e.obj localt_e.obj timeut_e.obj &
           time_e.obj tzset_e.obj gtctm_e.obj mktime_e.obj

asctime.obj gmtime.obj localtim.obj timeutil.obj timetest.obj: $(timehdr)
    $(cc) $*.c $(rtflags) /fo=$@

asctime.obj: asctime.c
gmtime.obj: gmtime.c
localtim.obj: localtim.c
timeutil.obj: timeutil.c
timetest.obj: timetest.c

time.obj: time.c $(timehdr)
    $(cc) $*.c $(rtflags) /fpc /fo=$@

tzset.obj: tzset.c $(timehdr)
    $(cc) $*.c $(rtflags) /fpc /ol /fo=$@

asctim_e.obj: asctime.c $(timehdr)
    $(cc) asctime.c $(rtflags_e) /fo=$@

gmtime_e.obj: gmtime.c $(timehdr)
    $(cc) gmtime.c $(rtflags_e) /fo=$@

localt_e.obj: localtim.c $(timehdr)
    $(cc) localtim.c $(rtflags_e) /fo=$@

timeut_e.obj: timeutil.c $(timehdr)
    $(cc) timeutil.c $(rtflags_e) /fo=$@

timete_e.obj: timetest.c $(timehdr)
    $(cc) timetest.c $(rtflags_e) /fo=$@

time_e.obj: time.c $(timehdr)
    $(cc) time.c $(rtflags_e) /fpc /fo=$@

tzset_e.obj: tzset.c $(timehdr)
    $(cc) tzset.c $(rtflags_e) /fpc /ol /fo=$@

gtctm_e.obj: gtctm.c $(timehdr)
    $(cc) gtctm.c $(rtflags_e) /fpc /fo=$@

mktime_e.obj: mktime.c $(timehdr)
    $(cc) mktime.c $(rtflags_e) /fpc /fo=$@

rtcal.lib: $(calobjs) makefile
    wlib -q -n $@ $(calobjs)

rtcal_e.lib: $(caleobjs) makefile
    wlib -q -n $@ $(caleobjs)

calendar.exe: timetest.obj rtcal.lib calendar.lnk clib3r.lib
calend_e.exe: timete_e.obj rtcal_e.lib calend_e.lnk clib3r.lib
calendar.exe calend_e.exe:
    wlink @$*.lnk

textflags = $(rtflags) /fpc
textobjs = itoa.obj strlen.obj strncmp.obj strncpy.obj bits.obj strtok.obj
textps = atoi.obj atol.obj ltoa.obj stricmp.obj
texteu = atoi_e.obj atol_e.obj ltoa_e.obj stricm_e.obj

texttest.obj itoa.obj strlen.obj strncmp.obj stricmp.obj bits.obj strtok.obj ltoa.obj: makefile
    $(cc) $*.c $(textflags) /fo=$@

texttest.obj: texttest.c
itoa.obj: itoa.c rtdigits.h
ltoa.obj: ltoa.c rtdigits.h
strlen.obj: strlen.c
strncmp.obj: strncmp.c
stricmp.obj: stricmp.c
bits.obj: bits.c
strtok.obj: strtok.c

strncpy.obj: strncpy.c makefile
    $(cc) $*.c $(cflags) /5r /ox /ms /r /zp1 /fo=$@

atoi.obj: atoi.c
atol.obj: atol.c
atoi.obj atol.obj: rtparse.h makefile
    $(cc) $*.c $(textflags) /ol /fo=$@

atoi_e.obj: atoi.c rtparse.h makefile
    $(cc) atoi.c $(textflags) /ol /dRELEASE_EU /fo=$@

atol_e.obj: atol.c rtparse.h makefile
    $(cc) atol.c $(textflags) /ol /dRELEASE_EU /fo=$@

ltoa_e.obj: ltoa.c rtdigits.h makefile
    $(cc) ltoa.c $(textflags) /dRELEASE_EU /fo=$@

stricm_e.obj: stricmp.c makefile
    $(cc) stricmp.c $(textflags) /dRELEASE_EU /fo=$@

rttext.lib: $(textobjs) $(textps) makefile
    wlib -q -n $@ $(textobjs)
    wlib -q -b $@ $(textps)

rttext_e.lib: $(textobjs) $(texteu) makefile
    wlib -q -n $@ $(textobjs)
    wlib -q -b $@ $(texteu)

texts.exe: texttest.obj rttext.lib texts.lnk clib3r.lib
texts_e.exe: texttest.obj rttext_e.lib texts_e.lnk clib3r.lib
texts.exe texts_e.exe:
    wlink @$*.lnk

# DOS file descriptors and streams. Split WLIB jobs for the DOS command line.
fdflags = $(rtflags) /fpc
fdcommon = accss.obj close.obj filelen.obj iomode.obj remove.obj tell.obj
fdps = _clse.obj isatt.obj lseek.obj qread.obj unlnk.obj
fdeu = _clse_e.obj isatt_e.obj lseek_e.obj qread_e.obj unlnk_e.obj
lineps = fgets.obj ftell.obj ioalloc.obj vprintf.obj
lineeu = fgets_e.obj ftell_e.obj ioallo_e.obj vprint_e.obj

fdtest.obj: fdtest.c rtstream.h rtmode.h rtargs.h
accss.obj: accss.c
close.obj: close.c
filelen.obj: filelen.c
iomode.obj: iomode.c rtmode.h
remove.obj: remove.c
tell.obj: tell.c
_clse.obj: _clse.c
isatt.obj: isatt.c
lseek.obj: lseek.c
qread.obj: qread.c
unlnk.obj: unlnk.c
fgets.obj: fgets.c rtstream.h
ftell.obj: ftell.c rtstream.h
ioalloc.obj: ioalloc.c rtstream.h
vprintf.obj: vprintf.c rtstream.h

fdtest.obj $(fdcommon) $(fdps) $(lineps): makefile
    $(cc) $*.c $(fdflags) /fo=$@

_clse_e.obj: _clse.c makefile
    $(cc) _clse.c $(fdflags) /dRELEASE_EU /fo=$@

isatt_e.obj: isatt.c makefile
    $(cc) isatt.c $(fdflags) /dRELEASE_EU /fo=$@

lseek_e.obj: lseek.c makefile
    $(cc) lseek.c $(fdflags) /dRELEASE_EU /fo=$@

qread_e.obj: qread.c makefile
    $(cc) qread.c $(fdflags) /dRELEASE_EU /fo=$@

unlnk_e.obj: unlnk.c makefile
    $(cc) unlnk.c $(fdflags) /dRELEASE_EU /fo=$@

fgets_e.obj: fgets.c rtstream.h makefile
    $(cc) fgets.c $(fdflags) /dRELEASE_EU /fo=$@

ftell_e.obj: ftell.c rtstream.h makefile
    $(cc) ftell.c $(fdflags) /dRELEASE_EU /fo=$@

ioallo_e.obj: ioalloc.c rtstream.h makefile
    $(cc) ioalloc.c $(fdflags) /dRELEASE_EU /fo=$@

vprint_e.obj: vprintf.c rtstream.h makefile
    $(cc) vprintf.c $(fdflags) /dRELEASE_EU /fo=$@

rtfd.lib: $(fdcommon) $(fdps) $(lineps) makefile
    wlib -q -n $@ $(fdcommon)
    wlib -q -b $@ $(fdps)
    wlib -q -b $@ $(lineps)

rtfd_e.lib: $(fdcommon) $(fdeu) $(lineeu) makefile
    wlib -q -n $@ $(fdcommon)
    wlib -q -b $@ $(fdeu)
    wlib -q -b $@ $(lineeu)

files.exe: fdtest.obj rtfd.lib files.lnk clib3r.lib
files_e.exe: fdtest.obj rtfd_e.lib files_e.lnk clib3r.lib
files.exe files_e.exe:
    wlink @$*.lnk

inp.obj outp.obj outpw.obj: makefile
    $(cc) $*.c $(rtflags) /fo=$@

inp.obj: inp.c
outp.obj: outp.c
outpw.obj: outpw.c

outp_e.obj: outp.c makefile
    $(cc) outp.c $(rtflags_e) /fo=$@

outpw_e.obj: outpw.c makefile
    $(cc) outpw.c $(rtflags_e) /fo=$@

rtport.lib: inp.obj outp.obj outpw.obj makefile
    wlib -q -n $@ +inp.obj +outp.obj +outpw.obj

rtport_e.lib: inp.obj outp_e.obj outpw_e.obj makefile
    wlib -q -n $@ +inp.obj +outp_e.obj +outpw_e.obj

objhdr = object.h build95.h player.h channel.h sound.h stdarg.h makefile

object.obj: object.c $(objhdr)
objtest.obj: objtest.c $(objhdr)
object.obj objtest.obj:
    $(cc) $*.c $(gameflags) /fo=$@

object_s.obj: object.c $(objhdr)
    $(cc) object.c $(septflags) /fo=$@

objtes_s.obj: objtest.c $(objhdr)
    $(cc) objtest.c $(septflags) /fo=$@

objects.exe: object.obj objtest.obj objects.lnk clib3r.lib
objsept.exe: object_s.obj objtes_s.obj objsept.lnk clib3r.lib
objects.exe objsept.exe:
    wlink @$*.lnk

xmiflags = $(cflags) /4r /otexan /i=.
xmihdr = ailxmidi.h aildefs.h string.h stdlib.h makefile

ailxmidi.obj: ailxmidi.c $(xmihdr)
    $(cc) $*.c $(xmiflags) /fo=$@

xmitest.obj: xmitest.c $(xmihdr)
    $(cc) $*.c $(gameflags) /fo=$@

xmidi.exe: ailxmidi.obj xmitest.obj xmidi.lnk clib3r.lib
    wlink @xmidi.lnk

atrhdr = aildefs.h stdio.h string.h stdlib.h time.h makefile

aildebug.obj: aildebug.c $(atrhdr)
    $(cc) $*.c $(cflags) /4r /i=. /fo=$@

ailss.obj: ailss.c ailss.h $(atrhdr)
    $(cc) $*.c $(xmiflags) /fo=$@

atrtest.obj: atrtest.c ailss.h ailxmidi.h $(atrhdr)
    $(cc) $*.c $(gameflags) /fo=$@

ailtrace.exe: aildebug.obj ailss.obj ailxmidi.obj atrtest.obj ailtrace.lnk clib3r.lib
    wlink @ailtrace.lnk
