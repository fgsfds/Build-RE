cc = wcc386
cflags = /s /bt=dos
numflags = $(cflags) /5r /ox
crcflags = $(cflags) /5r /otexan
engineflags = $(cflags) /4r /or

all: numerics.exe .symbolic

random.obj: random.c makefile
    $(cc) $*.c $(numflags) /fo=$@

trigdat.obj: trigdat.c trigdat.h makefile
abs.obj: abs.c makefile

crc.obj: crc.c makefile
    $(cc) $*.c $(crcflags) /fo=$@

ctstate.obj: ctstate.c makefile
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
