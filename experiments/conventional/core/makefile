# Watcom 10.5. Both DOS/4G images are link checks only.
CC = wcc386
AS = wasm
LD = wlink
BASE = /4r /s /or /bt=dos
SMALL = $(BASE) /ms /r
RUNTIME = /4r /s /or /ms /r /zp1 /5r /bt=dos

PLAIN = crtupper.obj crtlower.obj rtchr.obj rtncmp.obj rtncopy.obj
PACKED = strcpy.obj stricmp.obj strtok.obj rtpbrk.obj isatt.obj rtbits.obj
ASM = __stos.obj cmp386.obj set386.obj chint386.obj intxa386.obj &
      inirt386.obj amodf386.obj fdfs386.obj ini87386.obj i64ts386.obj
OBJECTS = $(PLAIN) $(PACKED) $(ASM) gferror.obj mactmath.obj rtnan.obj &
          ltoa.obj rtstrlen.obj rtconcat.obj rtmemcpy.obj rtint.obj &
          rtintx.obj rtsegr.obj rtfarcpy.obj rtdiv.obj rtsearch.obj &
          rtdrive.obj rtnicmp.obj itoa.obj rtdebug.obj

all : retail.exe update.exe .SYMBOLIC

retail.exe : retail.lnk $(OBJECTS)
    $(LD) @retail.lnk

update.exe : update.lnk $(OBJECTS)
    $(LD) @update.lnk

.c.obj:
    $(CC) $*.c $(SMALL) /fo=$@

.asm.obj:
    $(AS) -zq -3r -fo=$@ $*.asm

$(OBJECTS) : makefile

crtupper.obj : crtupper.c
crtlower.obj : crtlower.c
rtchr.obj : rtchr.c
rtncmp.obj : rtncmp.c
rtncopy.obj : rtncopy.c
$(PLAIN) : makefile
    $(CC) $*.c $(BASE) /fo=$@

strcpy.obj : strcpy.c
stricmp.obj : stricmp.c
strtok.obj : strtok.c
rtpbrk.obj : rtpbrk.c
isatt.obj : isatt.c
rtbits.obj : rtbits.c
$(PACKED) : makefile
    $(CC) $*.c $(RUNTIME) /fo=$@

rtnan.obj : rtnan.c
    $(CC) rtnan.c $(SMALL) /fpi87 /fo=$@

gferror.obj : gferror.c
    $(CC) gferror.c /5r /s /of+ /ot /or /bt=dos /mf /r /fo=$@

mactmath.obj : mactmath.c
    $(CC) mactmath.c /5r /s /ot /ol /or /bt=dos /mf /r /fo=$@

rtint.obj rtintx.obj rtsegr.obj : dosregs.h
__stos.obj : __stos.inc
cmp386.obj : cmp386.inc
set386.obj : set386.inc
chint386.obj : chint386.inc
intxa386.obj : intxa386.inc
inirt386.obj : inirt.inc rtseg.inc
amodf386.obj : amodf386.inc
fdfs386.obj : fdfs386.inc
ini87386.obj : ini87386.inc
i64ts386.obj : i64ts386.inc
