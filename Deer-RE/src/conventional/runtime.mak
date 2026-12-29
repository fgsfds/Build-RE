# Small-model CLIB3R and MATH387R. Watcom 10.5 except scale (10.0b).
COMMON = /4r /s /or /ms /r /zp1 /5r /bt=dos /zl /zld /nm=$*
CFLAGS = $(COMMON) /fpc
MATHFLAGS = $(COMMON) /fpi87

!ifdef WASM
WASMOBJS = cstrt386.obj memalloc.obj inirt386.obj stk386.obj _8087386.obj &
           __mtherr.obj __stos.obj amodf386.obj argcv386.obj chint386.obj &
           chipd32.obj chipvar.obj clockxib.obj cmp386.obj crwd386.obj dosinite.obj &
           drive386.obj environ.obj error386.obj fchop.obj fdfs386.obj file386.obj &
           fltused.obj i64ts386.obj ini87386.obj intxa386.obj io386.obj log387.obj &
           modf387.obj seg386.obj set386.obj stinit.obj stjmp386.obj
!else
WASMOBJS =
!endif

all : $(WASMOBJS) _clse.obj accss.obj allocfp.obj atexit.obj atoi.obj atol.obj bits.obj chdir.obj &
      ___argc.obj cinit.obj close.obj errno.obj gtpid.obj heapmod.obj &
      ljmphdl.obj minreal.obj nmemneed.obj remove.obj save8087.obj &
      chktty.obj cmain386.obj d_getvec.obj d_setvec.obj exit.obj fprtf.obj intd386.obj &
      chipbug.obj chk8087.obj efgfmt.obj initargv.obj setenvp.obj &
      _matherr.obj cnvs2d.obj cvt.obj floor.obj fpow10.obj frexp.obj ftos.obj &
      leadzero.obj log87e.obj math2err.obj matherr.obj nan_inf.obj scale.obj strtod.obj &
      asctime.obj gmtime.obj gtctm.obj mktime.obj hook387.obj &
      8087cw.obj amblksiz.obj hugeval.obj istable.obj umaskval.obj &
      localtim.obj noefgfmt.obj segread.obj strerror.obj strtol.obj xmsg.obj &
      clock.obj disable.obj div.obj dosret.obj enable.obj fclose.obj fgetc.obj fgets.obj filelen.obj flush.obj flushall.obj &
      fmemcmp.obj fread.obj fseek.obj isatt.obj itoa.obj lseek.obj ltoa.obj &
      fmemcpy.obj fmemset.obj fopen.obj fprintf.obj fputc.obj fputs.obj &
      fstrcpy.obj fstrlen.obj ftell.obj fwrite.obj getch.obj getenv.obj &
      gtche.obj initfile.obj inp.obj inpw.obj int386.obj intx386.obj &
      ioalloc.obj iob.obj iobaddr.obj ioexit.obj iomode.obj &
      enterdb.obj grownear.obj heapen.obj kbhit.obj memcpy.obj min.obj sbrk386.obj scnf.obj &
      nexpand.obj nfree.obj nheapwal.obj nmalloc.obj nmsize.obj nrealloc.obj &
      open.obj outp.obj outpw.obj printf.obj prtf.obj puts.obj &
      qread.obj qwrit.obj rand.obj read.obj rewind.obj setefg.obj seterrno.obj sprintf.obj &
      sscanf.obj stack386.obj strcat.obj strchr.obj strcpy.obj stricmp.obj strlen.obj &
      strncmp.obj strncpy.obj strnicmp.obj strstr.obj strtok.obj tell.obj &
      time.obj timeutil.obj tolower.obj toupper.obj tzset.obj unlnk.obj vprintf.obj &
      vsprintf.obj write.obj .SYMBOLIC

!ifdef WASM
.asm.obj:
    $(WASM) -zq -3r -fo=$@ $*.asm

cstrt386.obj : cstrt386.asm crtentry.inc
memalloc.obj : memalloc.asm memalloc.inc
inirt386.obj : inirt386.asm inirt.inc rtseg.inc
stk386.obj : stk386.asm stk.inc rtseg.inc
_8087386.obj : _8087386.asm rtseg.inc
__mtherr.obj : __mtherr.asm __mtherr.inc
__stos.obj : __stos.asm __stos.inc
amodf386.obj : amodf386.asm amodf386.inc
argcv386.obj : argcv386.asm rtseg.inc
chint386.obj : chint386.asm chint386.inc
chipd32.obj : chipd32.asm divmain.inc divreg.inc
chipvar.obj : chipvar.asm
clockxib.obj : clockxib.asm clockxib.inc rtseg.inc
cmp386.obj : cmp386.asm cmp386.inc
crwd386.obj : crwd386.asm
dosinite.obj : dosinite.asm dosinite.inc
drive386.obj : drive386.asm drive386.inc
environ.obj : environ.asm rtseg.inc
error386.obj : error386.asm error386.inc
fchop.obj : fchop.asm fchop.inc
fdfs386.obj : fdfs386.asm fdfs386.inc
file386.obj : file386.asm file386.inc
fltused.obj : fltused.asm rtseg.inc
i64ts386.obj : i64ts386.asm i64ts386.inc
ini87386.obj : ini87386.asm ini87386.inc
intxa386.obj : intxa386.asm intxa386.inc
io386.obj : io386.asm io386.inc
log387.obj : log387.asm log387.inc
modf387.obj : modf387.asm modf387.inc
seg386.obj : seg386.asm
set386.obj : set386.asm set386.inc
stinit.obj : stinit.asm rtseg.inc
stjmp386.obj : stjmp386.asm stjmp386.inc
!endif

cinit.obj : cinit.c rtregion.h
    wcc386 cinit.c $(CFLAGS) /fo=$@

# The x87 helpers require inline FP support. Keep the same scheduling
# for the five routines whose instruction order also depends on it.
chk8087.obj : chk8087.c
    wcc386 chk8087.c $(COMMON) /fo=$@

fseek.obj : fseek.c rtstream.h
    wcc386 fseek.c $(COMMON) /fo=$@

hook387.obj : hook387.c
    wcc386 hook387.c $(COMMON) /fo=$@

nmalloc.obj : nmalloc.c rtregion.h
    wcc386 nmalloc.c $(COMMON) /fo=$@

open.obj : open.c rtargs.h rtmode.h
    wcc386 open.c $(COMMON) /fo=$@

chipbug.obj : chipbug.c
    wcc386 chipbug.c $(MATHFLAGS) /of /fo=$@

prtf.obj : prtf.c rtput.h
    wcc386 prtf.c $(CFLAGS) /ol /fo=$@

fprtf.obj : fprtf.c rtstream.h rtput.h
    wcc386 fprtf.c $(CFLAGS) /fo=$@

sprintf.obj : sprintf.c rtargs.h rtput.h
    wcc386 sprintf.c $(CFLAGS) /fo=$@

vsprintf.obj : vsprintf.c rtput.h
    wcc386 vsprintf.c $(CFLAGS) /fo=$@

efgfmt.obj : efgfmt.c rtcvt.h rtput.h
    wcc386 efgfmt.c $(CFLAGS) /ol /fo=$@

scnf.obj : scnf.c rtscan.h
    wcc386 scnf.c $(CFLAGS) /ol /fo=$@

sscanf.obj : sscanf.c rtargs.h rtscan.h
    wcc386 sscanf.c $(CFLAGS) /fo=$@

strtod.obj : strtod.c rtcvt.h
    wcc386 strtod.c $(MATHFLAGS) /of /ol /fo=$@

_matherr.obj : _matherr.c rterror.h rtstream.h
    wcc386 _matherr.c $(MATHFLAGS) /of /fo=$@

cnvs2d.obj : cnvs2d.c
    wcc386 cnvs2d.c $(MATHFLAGS) /of /fo=$@

cvt.obj : cvt.c rtcvt.h
    wcc386 cvt.c $(MATHFLAGS) /of /fo=$@

ftos.obj : ftos.c rtcvt.h
    wcc386 ftos.c $(MATHFLAGS) /of /ol /fo=$@

scale.obj : scale.c rtcvt.h
    C:\AUDIO\WCC386.EXE scale.c $(MATHFLAGS) /of /fpd /oi /ol /fo=$@

floor.obj : floor.c
    wcc386 floor.c $(MATHFLAGS) /of /fo=$@

frexp.obj : frexp.c rtdouble.h
    wcc386 frexp.c $(MATHFLAGS) /of /fo=$@

leadzero.obj : leadzero.c
    wcc386 leadzero.c $(MATHFLAGS) /of /fo=$@

log87e.obj : log87e.c rterror.h
    wcc386 log87e.c $(MATHFLAGS) /of /fo=$@

matherr.obj : matherr.c rterror.h
    wcc386 matherr.c $(MATHFLAGS) /of /fo=$@

math2err.obj : math2err.c rterror.h
    wcc386 math2err.c $(MATHFLAGS) /of /fo=$@

nan_inf.obj : nan_inf.c rtdouble.h rtcvt.h
    wcc386 nan_inf.c $(MATHFLAGS) /fo=$@

fpow10.obj : fpow10.c
    wcc386 fpow10.c $(MATHFLAGS) /of /fo=$@

initargv.obj : initargv.c
    wcc386 initargv.c $(CFLAGS) /ola /fo=$@

setenvp.obj : setenvp.c
    wcc386 setenvp.c $(CFLAGS) /ola /fo=$@

grownear.obj : grownear.c rtregion.h rtbreak.h
    wcc386 grownear.c $(COMMON) /ol /fo=$@

nexpand.obj : nexpand.c rtregion.h
    wcc386 nexpand.c $(CFLAGS) /ol /fo=$@

sbrk386.obj : sbrk386.c rtbreak.h
    wcc386 sbrk386.c $(CFLAGS) /ol /fo=$@

atexit.obj : atexit.c rtexit.h
    wcc386 atexit.c $(CFLAGS) /ol /fo=$@

strtol.obj : strtol.c
    wcc386 strtol.c $(CFLAGS) /ol /fo=$@

atoi.obj : atoi.c rtparse.h
    wcc386 atoi.c $(CFLAGS) /ol /fo=$@

atol.obj : atol.c rtparse.h
    wcc386 atol.c $(CFLAGS) /ol /fo=$@

timeutil.obj : timeutil.c rttime.h
    wcc386 timeutil.c $(CFLAGS) /fo=$@

tzset.obj : tzset.c rttime.h
    wcc386 tzset.c $(CFLAGS) /ol /fo=$@

.c.obj:
    wcc386 $< $(CFLAGS) /fo=$@
