# Watcom 10.0 GA and 10.5, MACT386. Always build in a fresh directory.
CFLAGS = /omaxnet /zp4 /5r

all : util_lib.obj file_lib.obj keyboard.obj scriplib.obj &
      tokenlib.obj mathutil.obj vidmsdos.obj &
      task_man.obj debug.obj zone.obj control.obj joystick.obj .SYMBOLIC

.c.obj:
    wcc386 $< $(CFLAGS) /fo=$@

joystick.obj : joystick.asm
    C:\MACT\BINW\WASM.EXE /zq joystick.asm /fo=joystick.obj

# These modules use the bundled 10.5 compiler with the same MACT headers.
task_man.obj : task_man.c task_man.h
    C:\CRT\WCC386.EXE task_man.c $(CFLAGS) /fo=$@

debug.obj : debug.c debug.h _debug.h
    C:\CRT\WCC386.EXE debug.c $(CFLAGS) /fo=$@

zone.obj : zone.c _zone.h linklist.h
    C:\CRT\WCC386.EXE zone.c $(CFLAGS) /fo=$@

control.obj : control.c control.h mouse.h keyboard.h types.h util_lib.h watcom.h
    C:\CRT\WCC386.EXE control.c $(CFLAGS) /fo=$@
