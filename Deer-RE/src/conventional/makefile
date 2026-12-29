# Build C modules with Watcom 11.0. The full kit also supplies Watcom 10.5 WASM.
CC = wcc386
CFLAGS = /5r /s /orb /bt=dos

all : deerle.exe .SYMBOLIC

.c.obj:
    $(CC) $< $(CFLAGS) /fo=$@

engine.obj : engine.c build.h pragmas.h ves2.h
    $(CC) engine.c $(CFLAGS) /fo=$@
cache1d.obj : cache1d.c
host.obj : host.c

!ifdef WASM
# Keep the original module name in THEADR without requiring a D drive.
raster.obj : a.asm
    $(WASM) -zq -nm=D:\BLDRA\a.asm -fo=$@ a.asm
!endif

deerle.exe : host.obj cache1d.obj engine.obj raster.obj trial.rsp
    wlink @trial.rsp
