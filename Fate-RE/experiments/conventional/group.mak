# Build the game, renderer and runtime in separate DOS rule spaces, then issue one link.
!ifdef CC95
CATOPT = CC95=$(CC95)
LIBS = library rtdraw.lib,rtslot.lib,rtfront.lib,rtnet.lib,rtextra.lib,rtcat.lib,graph option nodefaultlibs
!else
CATOPT =
LIBS = library graph
!endif

group : showintr.obj keyinput.obj pandefs.obj group.rsp drawbind.rsp netbind.rsp syncall.rsp rtlink.rsp .SYMBOLIC
    wmake groupcrt GROUPLINK=1 RTPROC=1 CRT100=1 CC105=$(CC105) $(CATOPT)
    wmake groupgfx graster.obj GROUPLINK=1 GRAPH100=1 CC105=$(CC105)
    wmake groupgame GROUPLINK=1 GRAPH100=1 CRT100=1 HOSTMODE=/dWITH_MENUS CC105=$(CC105)
    wmake -f resident.mak resident CC=$(CC105)
    wmake groupaud GROUPLINK=1 GRAPH100=1 CC=$(CC105) CC105=$(CC105)
    wmake groupnet GROUPLINK=1 GRAPH100=1 HOSTMODE=/dWITH_MENUS CC105=$(CC105)
    wmake groupsv GROUPLINK=1 GRAPH100=1 CC105=$(CC105)
    wmake groupbrd GROUPLINK=1 GRAPH100=1 CC105=$(CC105)
    wmake boardact.obj acttext.obj SCRLINK=1 JOINT=1
    wmake actinit.obj initseq.obj sprpos.obj dragpt.obj rotpair.obj frmtime.obj animate.obj vidmsgs.obj JOINT=1
    wmake -f engine.mak fulleng.obj
    wmake rndhost.obj sectwall.obj slphgt.obj align.obj HOSTMODE=/dWITH_MENUS JOINT=1
    wmake wallproj.obj grouscan.obj pallook.obj rot100.obj clipfour.obj map100.obj raster.obj JOINT=1
!ifndef CC95
    # Vendor control only. WLINK coalesces FILE requests for multiple
    # members of the same library, so pass the 41 interleaved objects
    # separately, in the same order as their source-built counterparts.
    wlib lib386\dos\clib3r.lib *strcat *outp *d_getvec *disable *d_setvec *enable *fopen *fread *fwrite
    wlib lib386\dos\clib3r.lib *open *close *write *read *atoi *memmove
    wlib lib386\dos\clib3r.lib *flushall *vsprintf *getch *strupr *strstr *strtok *segread *intx386 *int386
    wlib lib386\dos\clib3r.lib *accss *min *filelen *inp *fmemcpy *strncpy *strncmp *div *outpw
    wlib lib386\dos\clib3r.lib *tolower *fseek *qread *fgetc *bits *intxa386 *gtche *umaskval
!endif
    # Extract all three fonts unchanged so WLINK can interleave GRAPH
    # code without grouping the fonts in physical library order.
    wlib lib386\dos\graph.lib *std *font8x8 *hercfont
    wlink @group.rsp $(LIBS)

pandefs.obj : pandefs.c
    wcc386 pandefs.c /4r /s /or /zp1 /bt=dos /fo=$@

keyinput.obj : keyinput.c keydata.h menurec.h inp100.c syncin.h
    wcc386 keyinput.c /4r /s /or /bt=dos /fo=$@

showintr.obj : showintr.c
    wcc386 showintr.c /4r /s /or /bt=dos /fo=$@
