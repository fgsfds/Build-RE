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
GFBASE = /5r /s /of+ /zl /bt=dos
GFEX = gf1detct.obj gf1wave.obj gf1pat1.obj gf1addr.obj gf1voice.obj &
       gf1dram.obj voltab.obj gf1scale.obj divisor.obj globals.obj
GFOPT = gf1sound.obj gf1mem.obj
GFPORT = gusmixer.obj gusrec.obj gusuart.obj gustimer.obj
GFASM = gf1sem.obj gf1init2.obj gf1ainit.obj wtimer.obj gf1wsnd.obj &
        gf1wuart.obj gf1wvoic.obj gf1wmem.obj
GF1 = $(GFEX) $(GFOPT) $(GFPORT) gf1isr.obj $(GFASM)

GAME = tilea.obj tileb.obj
MACT = /omaxnet /zp4 /5r /bt=dos
MACT_OBJECTS = debug.obj tlibdos.obj zone.obj vidmsdos.obj tokenlib.obj &
               scriplib.obj rgb.obj file_lib.obj control.obj
PLAIN = crtupper.obj crtlower.obj rtchr.obj rtncmp.obj rtncopy.obj &
        absval.obj minimum.obj blkhead.obj noop.obj portbyte.obj &
        portword.obj irqoff.obj trimfrac.obj
PACKED = strcpy.obj stricmp.obj strtok.obj rtpbrk.obj isatt.obj rtbits.obj &
         d_getvec.obj d_setvec.obj chk8087.obj
ASM = __stos.obj cmp386.obj set386.obj chint386.obj intxa386.obj &
      inirt386.obj amodf386.obj fdfs386.obj ini87386.obj i64ts386.obj &
      gtime386.obj chipd32.obj crwd386.obj _8087386.obj fchop.obj modf387.obj
OBJECTS = $(PLAIN) $(PACKED) $(ASM) gferror.obj mactmath.obj rtnan.obj &
          ltoa.obj rtstrlen.obj rtconcat.obj rtmemcpy.obj rtint.obj &
          rtintx.obj rtsegr.obj rtfarcpy.obj rtdiv.obj rtsearch.obj &
          rtdrive.obj rtnicmp.obj itoa.obj rtdebug.obj $(GAME) &
          rttty.obj rtenable.obj frexp.obj getche.obj stkfree.obj psp.obj fpucw.obj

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

retail.exe : retail.lnk $(OBJECTS) $(GF1) audio.lib mact.lib
    $(LD) @retail.lnk

update.exe : update.lnk $(OBJECTS) $(GF1) audio.lib mact.lib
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

gravis : $(GF1) .SYMBOLIC
gf1detct.obj : gf1detct.c gf1drv.h
gf1wave.obj : gf1wave.c gf1abi.h gf1drv.h gf1lock.h
gf1pat1.obj : gf1pat1.c gf1abi.h gf1drv.h gf1lock.h
gf1addr.obj : gf1addr.c gf1drv.h gf1lock.h
gf1voice.obj : gf1voice.c gf1drv.h gf1lock.h
gf1dram.obj : gf1dram.c gf1drv.h gf1lock.h
voltab.obj : voltab.c
gf1scale.obj : gf1scale.c
divisor.obj : divisor.c gf1drv.h
globals.obj : globals.c
$(GFEX) : makefile
    $(CC) $*.c $(GFBASE) /d1 /otexan /fo=$@

gf1sound.obj : gf1sound.c gf1abi.h gf1drv.h gf1lock.h gf1sys.h
gf1mem.obj : gf1mem.c gf1abi.h gf1drv.h gf1lock.h gf1mem.h
$(GFOPT) : makefile
    $(CC) $*.c $(GFBASE) /d1 /otxan /fo=$@

gf1isr.obj : gf1isr.c gf1drv.h gf1lock.h gf1sys.h makefile
    $(CC) gf1isr.c $(GFBASE) /d1+ /otxan /fo=$@

gusmixer.obj : gusmixer.c
gusrec.obj : gusrec.c
gusuart.obj : gusuart.c
gustimer.obj : gustimer.c
$(GFPORT) : makefile
    $(CC) $*.c /5r /s /of+ /ot /ol /or /bt=dos /mf /r /fo=$@

rttty.obj : rttty.c crtstrm.h
rtenable.obj : rtenable.c

absval.obj : absval.c
minimum.obj : minimum.c
blkhead.obj : blkhead.c
noop.obj : noop.c
portbyte.obj : portbyte.c
portword.obj : portword.c
irqoff.obj : irqoff.c
trimfrac.obj : trimfrac.c prtfmt.h
crtupper.obj : crtupper.c
crtlower.obj : crtlower.c
rtchr.obj : rtchr.c
rtncmp.obj : rtncmp.c
rtncopy.obj : rtncopy.c
$(PLAIN) stkfree.obj psp.obj : makefile
    $(CC) $*.c $(BASE) /fo=$@

strcpy.obj : strcpy.c
stricmp.obj : stricmp.c
strtok.obj : strtok.c
rtpbrk.obj : rtpbrk.c
isatt.obj : isatt.c
rtbits.obj : rtbits.c
d_getvec.obj : d_getvec.c
d_setvec.obj : d_setvec.c
chk8087.obj : chk8087.c
$(PACKED) : makefile
    $(CC) $*.c $(RUNTIME) /fo=$@

stkfree.obj : stkfree.c
psp.obj : psp.c
getche.obj : getche.c
fpucw.obj : fpucw.c
_8087386.obj : rtseg.inc
fchop.obj : fchop.inc
modf387.obj : modf387.inc
rtnan.obj : rtnan.c
    $(CC) rtnan.c $(SMALL) /fpi87 /fo=$@

gferror.obj : gferror.c
    $(CC) gferror.c /5r /s /of+ /ot /or /bt=dos /mf /r /fo=$@

mactmath.obj : mactmath.c
    $(CC) mactmath.c /5r /s /ot /ol /or /bt=dos /mf /r /fo=$@

mact : mact.lib .SYMBOLIC
# WLIB prepends each object. Keep storage and code contributions in MACT order.
mact.lib : $(MACT_OBJECTS) mact.lbc
    $(LIBRARIAN) -q -n $@ @mact.lbc

debug.obj : debug.c _debug.h debug.h develop.h file_lib.h mactcrt.h types.h util_lib.h
tlibdos.obj : tlibdos.c
zone.obj : zone.c _zone.h debug.h develop.h linklist.h mactcrt.h types.h util_lib.h dosregs.h
vidmsdos.obj : vidmsdos.c develop.h keyboard.h mactcrt.h types.h vid.h dosregs.h
tokenlib.obj : tokenlib.c _tokenli.h develop.h file_lib.h mactcrt.h tokenlib.h types.h util_lib.h
scriplib.obj : scriplib.c _scrplib.h develop.h file_lib.h linklist.h mactcrt.h &
               scriplib.h tokenlib.h types.h util_lib.h
rgb.obj : rgb.c rgb.h
file_lib.obj : file_lib.c file_lib.h mactcrt.h types.h util_lib.h
control.obj : control.c control.h keyboard.h mactcrt.h mactmath.h mouse.h types.h util_lib.h dosregs.h
$(MACT_OBJECTS) : makefile
    $(CC) $*.c $(MACT) /fo=$@

frexp.obj : frexp.c rtdouble.h
    $(CC) frexp.c $(RUNTIME) /fpi87 /zl /of /fo=$@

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
