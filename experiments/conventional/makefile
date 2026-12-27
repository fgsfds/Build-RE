cc = wcc386
cflags = /s /bt=dos

all: numerics.exe .symbolic

random.obj: random.c makefile
    $(cc) $*.c $(cflags) /5r /ox /fo=$@

crc.obj: crc.c makefile
    $(cc) $*.c $(cflags) /5r /otexan /fo=$@

ctstate.obj: ctstate.c makefile
    $(cc) $*.c $(cflags) /5r /ox /fo=$@

crc16.obj: crc16.c makefile
    $(cc) $*.c $(cflags) /5r /otexan /fo=$@

tables.lib: crc16.obj makefile
    wlib -q -n $@ +crc16.obj

numerics.exe: random.obj crc.obj ctstate.obj tables.lib numbers.lnk
    wlink @numbers.lnk
