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
              accss.obj fmemcpy.obj d_getvec.obj d_setvec.obj umaskval.obj rtextra.lst
    $(AR) $@ /n /b @rtextra.lst

# Separate providers for the DOS front end. Keep CLIB3R names and order.
vsprintf.obj : printfmt.c rtput.h
    $(CC105) printfmt.c $(RT3FLAGS) /nm=vsprintf /fo=$@

outp.obj : outp.c
    $(CC105) outp.c $(STRINGFLAGS) /or /nm=outp /fo=$@

atoi.obj : atoi.c rtctype.h
    $(CC105) atoi.c $(STRINGFLAGS) /or /os /nm=atoi /fo=$@

memmove.obj : memmove.c
    $(CC105) memmove.c $(STRINGFLAGS) /or /nm=memmove /fo=$@

getch.obj : getch.c rtgetch.c doskey.h
    $(CC105) getch.c $(STRINGFLAGS) /or /nm=getch /fo=$@

strstr.obj : strstr.c
    $(CC95) strstr.c $(STRINGFLAGS) /or /nm=strstr /dFATE_WATCOM95 /fo=$@

strtok.obj : strtok.c
    $(CC105) strtok.c $(STRINGFLAGS) /or /ol /nm=strtok /fo=$@

segread.obj : segread.c dpmiregs.h
    $(CC105) segread.c $(STRINGFLAGS) /or /nm=segread /fo=$@

intx386.obj : dosint.c dpmiregs.h
    $(CC105) dosint.c $(STRINGFLAGS) /or /nm=intx386 /dFATE_INT386X_ONLY /fo=$@

int386.obj : dosint.c dpmiregs.h
    $(CC105) dosint.c $(STRINGFLAGS) /or /nm=int386 /dFATE_INT386_ONLY /fo=$@

istable.obj : istable.c rtctype.h
    $(CC105) istable.c $(STRINGFLAGS) /or /nm=istable /fo=$@

bits.obj : bits.c
    $(CC105) bits.c $(STRINGFLAGS) /or /nm=bits /fo=$@

intxa386.obj : intxa386.asm dosframe.inc
    $(AS) -3r -dDOS_LIBRARY -fo=$@ intxa386.asm

rtfront.lib : vsprintf.obj outp.obj atoi.obj memmove.obj getch.obj strstr.obj strtok.obj &
              segread.obj intx386.obj int386.obj istable.obj bits.obj intxa386.obj rtfront.lst
    $(AR) $@ /n /b @rtfront.lst

# Network and cache imports. CLIB3R keeps STI and CLI in separate members.
disable.obj : rtirq.c
    $(CC105) rtirq.c $(STRINGFLAGS) /or /nm=disable /dFATE_DISABLE_ONLY /fo=$@

enable.obj : rtirq.c
    $(CC105) rtirq.c $(STRINGFLAGS) /or /nm=enable /dFATE_ENABLE_ONLY /fo=$@

min.obj : min.c
    $(CC105) min.c $(STRINGFLAGS) /or /nm=min /fo=$@

filelen.obj : filelen.c
    $(CC105) filelen.c $(STRINGFLAGS) /or /nm=filelen /fo=$@

inp.obj : inp.c
    $(CC105) inp.c $(STRINGFLAGS) /or /nm=inp /fo=$@

rtnet.lib : disable.obj enable.obj min.obj filelen.obj inp.obj rtnet.lst
    $(AR) $@ /n /b @rtnet.lst

SLOTCRT = slotcrt.c rtstream.h doskey.h openflag.c rtdoopen.c rtclose.c rtfread.c rtfwrite.c rtfseek.c bufseek.c rtfgetc.c rtfillb.c rawread.c conread.c asciilow.c
fopen.obj : $(SLOTCRT)
    $(CC105) slotcrt.c $(STRINGFLAGS) /or /dFATE_DOS_SHORT_NAMES /dRT_FOPEN /nm=fopen /fo=$@

fread.obj : $(SLOTCRT)
    $(CC105) slotcrt.c $(STRINGFLAGS) /or /dFATE_DOS_SHORT_NAMES /dRT_FREAD /nm=fread /fo=$@

fwrite.obj : $(SLOTCRT)
    $(CC105) slotcrt.c $(STRINGFLAGS) /or /dFATE_DOS_SHORT_NAMES /dRT_FWRITE /nm=fwrite /fo=$@

fseek.obj : $(SLOTCRT)
    $(CC105) slotcrt.c $(STRINGFLAGS) /or /dFATE_DOS_SHORT_NAMES /dRT_FSEEK /nm=fseek /fo=$@

fgetc.obj : $(SLOTCRT)
    $(CC105) slotcrt.c $(STRINGFLAGS) /or /dFATE_DOS_SHORT_NAMES /dRT_FGETC /nm=fgetc /fo=$@

qread.obj : $(SLOTCRT)
    $(CC105) slotcrt.c $(STRINGFLAGS) /or /dFATE_DOS_SHORT_NAMES /dRT_QREAD /nm=qread /fo=$@

gtche.obj : $(SLOTCRT)
    $(CC105) slotcrt.c $(STRINGFLAGS) /or /dFATE_DOS_SHORT_NAMES /dRT_GTCHE /nm=gtche /fo=$@

tolower.obj : $(SLOTCRT)
    $(CC105) slotcrt.c $(STRINGFLAGS) /or /dFATE_DOS_SHORT_NAMES /dRT_TOLOWER /nm=tolower /fo=$@

rtslot.lib : fopen.obj fread.obj fwrite.obj fseek.obj fgetc.obj qread.obj gtche.obj tolower.obj rtslot.lst
    $(AR) $@ /n /b @rtslot.lst

# Four CRT members selected by the renderer.
strncpy.obj : strncpy.c
    $(CC105) strncpy.c $(STRINGFLAGS) /or /nm=strncpy /fo=$@
strncmp.obj : strncmp.c
    $(CC105) strncmp.c $(STRINGFLAGS) /or /nm=strncmp /fo=$@
div.obj : div.c
    $(CC105) div.c $(STRINGFLAGS) /or /nm=div /fo=$@
outpw.obj : outpw.c
    $(CC105) outpw.c $(STRINGFLAGS) /or /nm=outpw /fo=$@

rtdraw.lib : strncpy.obj strncmp.obj div.obj outpw.obj rtdraw.lst
    $(AR) $@ /n /b @rtdraw.lst
!endif
