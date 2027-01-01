# C library members used by the startup trial. WCC386 has eight-character module names.
printf.obj : printf.c rtstream.h
    $(CC105) printf.c $(LIFEFLAGS) /or /nm=printf /fo=$@

itoa.obj : itoa.c rtdigits.h
    $(CC105) itoa.c $(LIFEFLAGS) /or /nm=itoa /fo=$@

ltoa.obj : ltoa.c rtdigits.h
    $(CC105) ltoa.c $(LIFEFLAGS) /or /nm=ltoa /fo=$@

toupper.obj : toupper.c
    $(CC105) toupper.c $(LIFEFLAGS) /nm=toupper /fo=$@

fputc.obj : fputc.c rtstream.h
    $(CC105) fputc.c $(LIFEFLAGS) /nm=fputc /fo=$@

ioalloc.obj : ioalloc.c rtstream.h
    $(CC105) ioalloc.c $(LIFEFLAGS) /dFATE_ALLOC_ONLY /nm=ioalloc /fo=$@

flush.obj : flush.c rtstream.h
    $(CC105) flush.c $(LIFEFLAGS) /dFATE_FLUSH_ONLY /nm=flush /fo=$@

# Default floating-point model keeps the heap-head load before rounding.
nmalloc.obj : nmalloc.c heapreg.h
    $(CC105) nmalloc.c /4r /ms /r /s /zl /zld /bt=dos /zp1 /dFATE_CRT_MEMBER /or /nm=nmalloc /fo=$@

strnicmp.obj : strnicmp.c
    $(CC105) strnicmp.c $(LIFEFLAGS) /or /nm=strnicmp /fo=$@

seterrno.obj : seterrno.c
    $(CC105) seterrno.c $(LIFEFLAGS) /nm=seterrno /fo=$@

strlen.obj : strlen.c
    $(CC105) strlen.c $(LIFEFLAGS) /or /os /nm=strlen /fo=$@

nfree.obj : nfree.c heapreg.h
    $(CC105) nfree.c $(LIFEFLAGS) /or /nm=nfree /fo=$@

stricmp.obj : stricmp.c
    $(CC105) stricmp.c $(LIFEFLAGS) /or /nm=stricmp /fo=$@

chktty.obj : ioalloc.c rtstream.h
    $(CC105) ioalloc.c $(LIFEFLAGS) /dFATE_TERMINAL_ONLY /nm=chktty /fo=$@

qwrit.obj : qwrit.c
    $(CC105) qwrit.c $(LIFEFLAGS) /nm=qwrit /fo=$@

lseek.obj : lseek.c
    $(CC105) lseek.c $(LIFEFLAGS) /nm=lseek /fo=$@

strcpy.obj : strcpy.c
    $(CC105) strcpy.c $(LIFEFLAGS) /or /nm=strcpy /fo=$@

dosret.obj : dosret.c
    $(CC105) dosret.c $(LIFEFLAGS) /nm=dosret /fo=$@

allocfp.obj : allocfp.c getstrm.c recycle.c rtstream.h
    $(CC105) allocfp.c $(LIFEFLAGS) /or /nm=allocfp /fo=$@

fclose.obj : fclose.c shutstrm.c tempname.c doclose.c rtstream.h
    $(CC105) fclose.c $(LIFEFLAGS) /or /nm=fclose /fo=$@

isatt.obj : isatt.c
    $(CC105) isatt.c $(LIFEFLAGS) /nm=isatt /fo=$@

iomode.obj : iomode.c dosmode.h
    $(CC105) iomode.c $(LIFEFLAGS) /nm=iomode /fo=$@

strchr.obj : strchr.c
    $(CC105) strchr.c $(LIFEFLAGS) /or /nm=strchr /fo=$@

memcpy.obj : memcpy.c
    $(CC105) memcpy.c $(LIFEFLAGS) /or /nm=memcpy /fo=$@

ftell.obj : flush.c rtstream.h
    $(CC105) flush.c $(LIFEFLAGS) /dFATE_TELL_ONLY /nm=ftell /fo=$@

_clse.obj : _clse.c dosmode.h
    $(CC105) _clse.c $(LIFEFLAGS) /nm=_clse /fo=$@

tell.obj : tell.c
    $(CC105) tell.c $(LIFEFLAGS) /nm=tell /fo=$@

unlnk.obj : unlnk.c
    $(CC105) unlnk.c $(LIFEFLAGS) /nm=unlnk /fo=$@

rtfile.lib : printf.obj itoa.obj ltoa.obj toupper.obj fputc.obj ioalloc.obj &
             flush.obj nmalloc.obj strnicmp.obj seterrno.obj strlen.obj nfree.obj &
             stricmp.obj chktty.obj qwrit.obj lseek.obj strcpy.obj dosret.obj &
             allocfp.obj fclose.obj isatt.obj iomode.obj strchr.obj memcpy.obj ftell.obj &
             _clse.obj tell.obj unlnk.obj rtfile.lst
    $(AR) $@ /n /b @rtfile.lst

# The 9.5b intrinsic supplies the long conditional branch in CLIB3R 10.0a.
!ifdef CC95
strcat.obj : strcat.c
    $(CC95) strcat.c $(STRINGFLAGS) /or /nm=strcat /fo=$@

rtcat.lib : strcat.obj rtcat.lst
    $(AR) $@ /n /b @rtcat.lst

CATDEP = rtcat.lib
CATCRT = library rtcat.lib option nodefaultlibs
!else
CATDEP =
CATCRT =
!endif

# Compiler-built CLIB3R members for the startup and menu link.
!ifdef GROUPLINK
open.obj : rtmode.c open.c read.c write.c dosmode.h
    $(CC105) rtmode.c $(LIFEFLAGS) /dRT_OPEN /or /nm=open /fo=$@

read.obj : rtmode.c open.c read.c write.c dosmode.h
    $(CC105) rtmode.c $(LIFEFLAGS) /dRT_READ /or /nm=read /fo=$@

close.obj : close.c
    $(CC105) close.c $(LIFEFLAGS) /or /nm=close /fo=$@

write.obj : rtmode.c open.c read.c write.c dosmode.h
    $(CC105) rtmode.c $(LIFEFLAGS) /dRT_WRITE /or /nm=write /fo=$@

flushall.obj : flushall.c rtstream.h
    $(CC105) flushall.c $(LIFEFLAGS) /or /nm=flushall /fo=$@

strupr.obj : strupr.c
    $(CC105) strupr.c $(LIFEFLAGS) /or /nm=strupr /fo=$@

accss.obj : accss.c dosacc.c
    $(CC105) accss.c $(LIFEFLAGS) /or /nm=accss /fo=$@

fmemcpy.obj : fmemcpy.c
    $(CC105) fmemcpy.c $(LIFEFLAGS) /or /nm=fmemcpy /fo=$@

d_setvec.obj : d_setvec.c
    $(CC105) d_setvec.c $(LIFEFLAGS) /or /nm=d_setvec /fo=$@

umaskval.obj : umaskval.c
    $(CC105) umaskval.c $(LIFEFLAGS) /or /nm=umaskval /fo=$@

rtextra.lib : open.obj read.obj close.obj write.obj flushall.obj strupr.obj &
              accss.obj fmemcpy.obj d_setvec.obj umaskval.obj rtextra.lst
    $(AR) $@ /n /b @rtextra.lst
!endif
