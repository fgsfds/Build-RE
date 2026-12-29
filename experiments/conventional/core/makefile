# Watcom 10.5. Both DOS/4G images are link checks only.
CC = wcc386
AS = wasm
LD = wlink
LIBRARIAN = wlib
AUDIO = /omaxnet /zp4 /5r /s /bt=dos /mf /r
AUDIO_OBJECTS = pitch.obj ll_man.obj dpmi.obj dma.obj debugio.obj
BASE = /4r /s /or /bt=dos
BUILD_OBJECTS = engine.obj cache1d.obj mmulti.obj
SMALL = $(BASE) /ms /r
RUNTIME = /4r /s /or /ms /r /zp1 /5r /bt=dos

GAME = tilea.obj tileb.obj
PLAIN = crtupper.obj crtlower.obj rtchr.obj rtncmp.obj rtncopy.obj &
        absval.obj minimum.obj blkhead.obj noop.obj portbyte.obj &
        portword.obj irqoff.obj trimfrac.obj
PACKED = strcpy.obj stricmp.obj strtok.obj rtpbrk.obj isatt.obj rtbits.obj
ASM = __stos.obj cmp386.obj set386.obj chint386.obj intxa386.obj &
      inirt386.obj amodf386.obj fdfs386.obj ini87386.obj i64ts386.obj &
      gtime386.obj chipd32.obj
OBJECTS = $(PLAIN) $(PACKED) $(ASM) gferror.obj mactmath.obj rtnan.obj &
          ltoa.obj rtstrlen.obj rtconcat.obj rtmemcpy.obj rtint.obj &
          rtintx.obj rtsegr.obj rtfarcpy.obj rtdiv.obj rtsearch.obj &
          rtdrive.obj rtnicmp.obj itoa.obj rtdebug.obj $(GAME) &
          gf1detct.obj rttty.obj rtenable.obj

all : retail.exe update.exe build.lib .SYMBOLIC

# Independently qualified Build library. The link trials still lack the
# complete driver and game interfaces, so neither response file pulls it in.
buildlib : build.lib .SYMBOLIC
build.lib : $(BUILD_OBJECTS)
    $(LIBRARIAN) -q -n $@ +mmulti.obj +cache1d.obj +engine.obj

engine.obj : engine.c build.h builddos.h dosregs.h pragmas.h ves2.h
cache1d.obj : cache1d.c
mmulti.obj : mmulti.c mmulti.h
$(BUILD_OBJECTS) : makefile
    $(CC) $*.c $(BASE) /fo=$@

retail.exe : retail.lnk $(OBJECTS) audio.lib
    $(LD) @retail.lnk

update.exe : update.lnk $(OBJECTS) audio.lib
    $(LD) @update.lnk

.c.obj:
    $(CC) $*.c $(SMALL) /fo=$@

.asm.obj:
    $(AS) -zq -3r -fo=$@ $*.asm

$(OBJECTS) : makefile

game : $(GAME) .SYMBOLIC
tilea.obj : tilea.c
tileb.obj : tileb.c
$(GAME) : makefile
    $(CC) $*.c /4r /s /ot /bt=dos /fo=$@

gf1detct.obj : gf1detct.c gf1drv.h
    $(CC) gf1detct.c /5r /s /of+ /zl /bt=dos /d1 /otexan /fo=$@

rttty.obj : rttty.c crtstrm.h
rtenable.obj : rtenable.c

absval.obj : absval.c
minimum.obj : minimum.c
blkhead.obj : blkhead.c
noop.obj : noop.c
portbyte.obj : portbyte.c
portword.obj : portword.c
irqoff.obj : irqoff.c
trimfrac.obj : trimfrac.c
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

audio : audio.lib .SYMBOLIC

# WLIB 10.5 inserts each new member at the front. WLINK reads this
# group in archive order. Keep pitch first and debugio last on disk.
audio.lib : $(AUDIO_OBJECTS)
    $(LIBRARIAN) -q -n $@ +debugio.obj +dma.obj +dpmi.obj +ll_man.obj +pitch.obj

$(AUDIO_OBJECTS) : makefile
pitch.obj : pitch.c al_lock.h
ll_man.obj : ll_man.c
dma.obj : dma.c
debugio.obj : debugio.c
pitch.obj ll_man.obj dma.obj debugio.obj : makefile
    $(CC) $*.c $(AUDIO) /fo=$@

dpmi.obj : dpmi.c dosregs.h
    $(CC) dpmi.c /5r /s /ot /ol /or /bt=dos /mf /r /fo=$@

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
gtime386.obj : gtime386.inc
chipd32.obj : divmain.inc divreg.inc
