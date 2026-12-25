# Build C modules with Watcom 11.0. The rasterizer is assembled by NASM.
CC = wcc386
CFLAGS = /5r /s /orb /bt=dos

all : deerle.exe .SYMBOLIC

.c.obj:
    $(CC) $< $(CFLAGS) /fo=$@

engine.obj : engine.c build.h pragmas.h ves2.h
    $(CC) engine.c $(CFLAGS) /fo=$@
cache1d.obj : cache1d.c
host.obj : host.c

deerle.exe : host.obj cache1d.obj engine.obj raster.obj trial.rsp
    wlink @trial.rsp
