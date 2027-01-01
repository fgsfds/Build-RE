# Build the game, renderer and runtime in separate DOS rule spaces, then issue one link.
!ifdef CC95
CATOPT = CC95=$(CC95)
LIBS = library rtdraw.lib,rtslot.lib,rtfront.lib,rtnet.lib,rtextra.lib,rtcat.lib,graph option nodefaultlibs
!else
CATOPT =
LIBS = library graph
!endif

group : group.rsp drawbind.rsp netbind.rsp syncall.rsp initord.rsp rtlink.rsp .SYMBOLIC
    wmake groupcrt GROUPLINK=1 RTPROC=1 CRT100=1 CC105=$(CC105) $(CATOPT)
    wmake groupgfx GROUPLINK=1 GRAPH100=1 CC105=$(CC105)
    wmake groupgame GROUPLINK=1 GRAPH100=1 CRT100=1 HOSTMODE=/dWITH_MENUS CC105=$(CC105)
    wmake groupaud GROUPLINK=1 GRAPH100=1 CC=$(CC105) CC105=$(CC105)
    wmake groupnet GROUPLINK=1 GRAPH100=1 HOSTMODE=/dWITH_MENUS CC105=$(CC105)
    wmake groupsv GROUPLINK=1 GRAPH100=1 CC105=$(CC105)
    wmake groupbrd GROUPLINK=1 GRAPH100=1 CC105=$(CC105)
    wmake boardact.obj acttext.obj SCRLINK=1
    wmake actinit.obj initseq.obj sprpos.obj dragpt.obj rotpair.obj frmtime.obj animate.obj vidmsgs.obj
    # Keep the renderer targets out of the other WMAKE dependency lists.
    wmake rndhost.obj returns.obj render.obj sectwall.obj slphgt.obj align.obj HOSTMODE=/dWITH_MENUS
    wmake wallproj.obj grouscan.obj pallook.obj rot100.obj clipfour.obj map100.obj raster.obj
    wlink @group.rsp $(LIBS)
