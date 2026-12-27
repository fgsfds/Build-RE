# Small-model CLIB3R and MATH387R. Watcom 10.5 except scale (10.0b).
CFLAGS = /4r /s /or /ms /r /zp1 /5r /bt=dos
MATHFLAGS = $(CFLAGS) /fpi87 /zl

!ifdef WASM
WASMOBJS = cstrt386.obj memalloc.obj inirt386.obj stk386.obj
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
      clock.obj div.obj dosret.obj fclose.obj fgetc.obj fgets.obj filelen.obj flush.obj flushall.obj &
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
cstrt386.obj : cstrt386.asm crtentry.inc
    $(WASM) -zq -3r -fo=$@ cstrt386.asm

memalloc.obj : memalloc.asm memalloc.inc
    $(WASM) -zq -3r -fo=$@ memalloc.asm

inirt386.obj : inirt386.asm inirt.inc rtseg.inc
    $(WASM) -zq -3r -fo=$@ inirt386.asm

stk386.obj : stk386.asm stk.inc rtseg.inc
    $(WASM) -zq -3r -fo=$@ stk386.asm
!endif

cinit.obj : cinit.c rtregion.h
    wcc386 cinit.c $(CFLAGS) /fo=$@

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
    wcc386 efgfmt.c $(CFLAGS) /fpc /ol /zl /fo=$@

scnf.obj : scnf.c rtscan.h
    wcc386 scnf.c $(CFLAGS) /fpc /ol /zl /fo=$@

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
    wcc386 grownear.c $(CFLAGS) /ol /fo=$@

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
