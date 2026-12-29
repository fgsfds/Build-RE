# CRT state in startup extraction order. The common .asm.obj rule uses WASM.
labs.obj : labs.c
    $(CC) labs.c $(RT3FLAGS) /nm=labs /fo=$@

rand.obj : rand.c
    $(CC) rand.c $(RT3FLAGS) /nm=rand /fo=$@

argcv386.obj : argcv386.asm rtseg.inc

_8087386.obj : _8087386.asm rtseg.inc

iob.obj : iob.c rtstream.h
    $(CC) iob.c $(RT3FLAGS) /nm=iob /fo=$@

seg386.obj : seg386.asm

crwd386.obj : crwd386.asm

stinit.obj : stinit.asm rtseg.inc

stack386.obj : stack386.c
    $(CC) stack386.c $(RT3FLAGS) /nm=stack386 /fo=$@

cinit.obj : cinit.c
    $(CC) cinit.c $(RT3FLAGS) /nm=cinit /fo=$@

___argc.obj : ___argc.c
    $(CC) ___argc.c $(RT3FLAGS) /nm=___argc /fo=$@

environ.obj : environ.asm rtseg.inc

stk386.obj : stk386.asm rtseg.inc stk.inc

errno.obj : errno.c
    $(CC) errno.c $(RT3FLAGS) /nm=errno /fo=$@

8087cw.obj : 8087cw.c
    $(CC) 8087cw.c $(RT3FLAGS) /nm=8087cw /fo=$@

amblksiz.obj : amblksiz.c
    $(CC) amblksiz.c $(RT3FLAGS) /nm=amblksiz /fo=$@

nmemneed.obj : nmemneed.c
    $(CC) nmemneed.c $(RT3FLAGS) /nm=nmemneed /fo=$@

heapmod.obj : heapmod.c
    $(CC) heapmod.c $(RT3FLAGS) /nm=heapmod /fo=$@

minreal.obj : minreal.c
    $(CC) minreal.c $(RT3FLAGS) /nm=minreal /fo=$@

heapen.obj : heapen.c
    $(CC) heapen.c $(RT3FLAGS) /nm=heapen /fo=$@

gtpid.obj : gtpid.c
    $(CC) gtpid.c $(RT3FLAGS) /nm=gtpid /fo=$@

remove.obj : remove.c
    $(CC) remove.c $(RT3FLAGS) /nm=remove /fo=$@

fchop.obj : fchop.asm fchop.inc

ini87386.obj : ini87386.asm ini87386.inc

error386.obj : error386.asm

set386.obj : set386.c
    $(CC) set386.c $(RT3FLAGS) /or /ot /nm=set386 /fo=$@

__stos.obj : __stos.asm rtfill.inc

rtstate.lib : labs.obj rand.obj argcv386.obj fchop.obj _8087386.obj iob.obj seg386.obj &
              crwd386.obj stinit.obj stack386.obj cinit.obj ___argc.obj environ.obj &
              stk386.obj errno.obj 8087cw.obj ini87386.obj amblksiz.obj nmemneed.obj &
              heapmod.obj error386.obj minreal.obj heapen.obj set386.obj gtpid.obj &
              remove.obj __stos.obj rtstate.lst
    $(AR) $@ /n /b @rtstate.lst
