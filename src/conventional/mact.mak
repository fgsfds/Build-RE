# Watcom 10.0 GA, MACT386. Always build in a fresh directory.
CFLAGS = /omaxnet /zp4 /5r

all : util_lib.obj file_lib.obj keyboard.obj scriplib.obj &
      tokenlib.obj mathutil.obj vidmsdos.obj .SYMBOLIC

.c.obj:
    wcc386 $< $(CFLAGS) /fo=$@
