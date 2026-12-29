# Deer gameplay and drawing, using the same 10.5 compiler as the runtime.
CFLAGS = /4r /s /or /of+ /5r /otexan /zp1 /bt=dos

all : actor.obj clrspr.obj findmark.obj forceang.obj hitwall.obj &
      invent.obj footstep.obj huntprop.obj noanimal.obj rustle.obj &
      tree.obj marktile.obj cachespr.obj cachelvl.obj &
      skipdump.obj initial.obj view.obj camera.obj resize.obj &
      keydefs.obj front.obj lvltext.obj lvlstate.obj lvlvars.obj &
      dpmitemp.obj dpmidef.obj &
      mcadjust.obj mcmarkst.obj mcmkfile.obj mclctn.obj mcctx.obj &
      mcrecord.obj mcdescr.obj mclgind.obj mclgopen.obj mclgclos.obj &
      mcreadop.obj mcloadop.obj mcparse.obj mcpat.obj mclgvar.obj mcctxbuf.obj &
      mchpmsg.obj mclgmsg.obj mcdpmsg.obj mcopmsg.obj mcvrmsg.obj mclogdef.obj mcenv.obj &
      mcerrnam.obj mcerrtab.obj mcundef.obj mcprtln.obj mclnfmt.obj &
      gameinit.obj chmenu.obj getmenu.obj escrel.obj resetmnu.obj &
      binscren.obj setfog.obj shotammo.obj riflammo.obj pistammo.obj bowammo.obj &
      menuset.obj textin.obj tictog.obj getanim.obj setanim.obj &
      actlook.obj actname.obj analog.obj cfgdefs.obj actnames.obj cfgtext.obj &
      buttons.obj dist2d.obj dist3d.obj sectorz.obj validsec.obj &
      screen.obj decimal.obj menubg.obj drawback.obj range.obj reticle.obj &
      smalltxt.obj smallflg.obj digits.obj textpair.obj glyph.obj &
      quotes.obj setquote.obj &
      menutext.obj myospal.obj myospals.obj rd2pal.obj &
      counter.obj tmstart.obj tmstop.obj &
      rd3pal.obj rdpal.obj &
      agedeer.obj ageboar.obj huntwind.obj hunclock.obj timer0.obj &
      timer1.obj timer2.obj timer3.obj togmap.obj resetmap.obj rantime.obj &
      ranclock.obj addscore.obj resetsta.obj flagstat.obj redraw.obj &
      getdecoy.obj clrdecoy.obj decoys.obj ceilspac.obj florspac.obj &
      gettime.obj score.obj scope.obj &
      fragclr.obj weapinit.obj inventry.obj prestats.obj sprqueue.obj palfade.obj &
      noise.obj wakeup.obj myos.obj &
      badguy.obj badpic.obj hitdst.obj farangle.obj farpoint.obj &
      incang.obj alterang.obj &
      icrc.obj gcrc.obj scpspr.obj waterini.obj killinfo.obj &
      huntmap.obj mirrinit.obj feedinit.obj &
      overmap.obj random.obj storslot.obj tgtspeed.obj targinit.obj &
      randspot.obj randpct.obj &
      trphyok.obj rndscore.obj reqhunt.obj getpause.obj togpause.obj &
      movespr.obj movevel.obj globalz.obj fall.obj dummy.obj &
      sndstart.obj sndstop.obj musstart.obj musstop.obj sndalloc.obj sndfree.obj &
      soundcb.obj sndlock.obj findplyr.obj plyrdist.obj plyrsect.obj setinter.obj &
      delinter.obj updinter.obj dointer.obj rstinter.obj setsec.obj &
      clrsec.obj wallmove.obj huntkeys.obj fiforst.obj predict.obj correct.obj &
      timerest.obj nettime.obj &
      special.obj alttoken.obj getlabel.obj keyword.obj conwords.obj &
      wallsw.obj unshkey.obj game7emp.obj startemp.obj startend.obj &
      cyclers.obj preweap.obj moveweap.obj playemp.obj bikein.obj &
      boatin.obj inczero.obj invzero.obj incempty.obj haskey.obj &
      cachegd.obj cdstop.obj cdstart.obj cdstub1.obj cdstub2.obj &
      cdint.obj cdalloc.obj cdfree.obj cddetect.obj cddrive.obj cdenum.obj &
      cdfind.obj cdcheck.obj cdtext.obj cddef.obj &
      netinit.obj logoff.obj sendpkt.obj dopkts.obj multifn.obj &
      netdone.obj logon.obj outsize.obj socket.obj flushpkt.obj &
      mcguard.obj mcfreeop.obj mcexnop.obj mcbtnop.obj mcrpnop.obj &
      mcmark.obj mcdisk.obj mcterr.obj mctcount.obj mctstat.obj &
      mccall.obj mctfmt.obj mctdef.obj mctmsg.obj mccback.obj &
      mccurfil.obj mccurlin.obj mcifile.obj mciline.obj mcgetop.obj &
      mcgetst.obj mcactrec.obj mclasts.obj mclastop.obj mcacount.obj &
      mcadded.obj mcremov.obj mcallocn.obj mcfreen.obj mcerrors.obj &
      mcleak.obj mcmsgon.obj mcflush.obj mcinitno.obj mcfinno.obj &
      mcheap.obj mccmp.obj mcnest.obj mcactive.obj mclogon.obj &
      mcautofl.obj mcpath.obj mcwait.obj mcrocket.obj mcrptrec.obj &
      mccheck.obj mclogen.obj mcsmall.obj mcwords.obj &
      mcnear.obj mcfar.obj mcnulls.obj &
      mcstate.obj mcmsgs.obj mcstore.obj mcnullv.obj &
      mcendop.obj mcinstk.obj mcclrstk.obj mcsetvec.obj mcsethp.obj mcsetfn.obj &
      mcheapv.obj mcstkbss.obj mcophook.obj mcfnhook.obj &
      mcorigin.obj mcopname.obj mcinital.obj mcrptstr.obj mctrcstr.obj mcopbuf.obj &
      mcrptbss.obj &
      mnudefs.obj mnustate.obj fogdefs.obj weapdefs.obj textfile.obj &
      gamedef.obj cfgstate.obj inputdef.obj huntdef.obj &
      pktdef.obj pkttext.obj pktvars.obj &
      hlogtxt.obj hsndtxt.obj troptxt.obj hacttxt.obj &
      hwldtxt.obj hststxt.obj huntvars.obj &
      huntdata.obj scordata.obj scopdata.obj gamevars.obj .SYMBOLIC

# Level entry and the shared DPMI transfer buffer.
front.obj : front.c userdefs.h player.h level.h
    wcc386 front.c $(CFLAGS) /fo=$@
lvltext.obj : lvltext.c level.h
    wcc386 lvltext.c $(CFLAGS) /fo=$@
lvlstate.obj : lvlstate.c level.h
    wcc386 lvlstate.c $(CFLAGS) /fo=$@
lvlvars.obj : lvlvars.c level.h
    wcc386 lvlvars.c $(CFLAGS) /fo=$@
dpmitemp.obj : dpmitemp.c dpmimem.h dpmireg.h
    wcc386 dpmitemp.c $(CFLAGS) /fo=$@
dpmidef.obj : dpmidef.c dpmimem.h dpmireg.h
    wcc386 dpmidef.c $(CFLAGS) /fo=$@

# Menu cursors, weapon frames and fog lookups.
gameinit.obj : gameinit.c userdefs.h
    wcc386 gameinit.c $(CFLAGS) /fo=$@
chmenu.obj : chmenu.c menu.h
    wcc386 chmenu.c $(CFLAGS) /fo=$@
getmenu.obj : getmenu.c menu.h
    wcc386 getmenu.c $(CFLAGS) /fo=$@
escrel.obj : escrel.c menu.h
    wcc386 escrel.c $(CFLAGS) /fo=$@
resetmnu.obj : resetmnu.c menu.h
    wcc386 resetmnu.c $(CFLAGS) /fo=$@
setfog.obj : setfog.c fog.h
    wcc386 setfog.c $(CFLAGS) /fo=$@
shotammo.obj : shotammo.c weapons.h player.h
    wcc386 shotammo.c $(CFLAGS) /fo=$@
riflammo.obj : riflammo.c weapons.h player.h
    wcc386 riflammo.c $(CFLAGS) /fo=$@
pistammo.obj : pistammo.c weapons.h player.h
    wcc386 pistammo.c $(CFLAGS) /fo=$@
bowammo.obj : bowammo.c weapons.h player.h
    wcc386 bowammo.c $(CFLAGS) /fo=$@
mnudefs.obj : mnudefs.c menu.h
    wcc386 mnudefs.c $(CFLAGS) /fo=$@
mnustate.obj : mnustate.c menu.h
    wcc386 mnustate.c $(CFLAGS) /fo=$@
fogdefs.obj : fogdefs.c fog.h
    wcc386 fogdefs.c $(CFLAGS) /fo=$@
weapdefs.obj : weapdefs.c weapons.h player.h
    wcc386 weapdefs.c $(CFLAGS) /fo=$@

# The engine clock and MACT task handle share the callback declaration.
TIMEHDR = gtime.h task_man.h
counter.obj : counter.c $(TIMEHDR)
    wcc386 counter.c $(CFLAGS) /fo=$@
tmstart.obj : tmstart.c $(TIMEHDR)
    wcc386 tmstart.c $(CFLAGS) /fo=$@
tmstop.obj : tmstop.c $(TIMEHDR)
    wcc386 tmstop.c $(CFLAGS) /fo=$@
cfgstate.obj : cfgstate.c $(TIMEHDR)
    wcc386 cfgstate.c $(CFLAGS) /fo=$@

# Shared packet layout and Watcom register image.
MULTIHDR = mmulti.h dpmireg.h
netinit.obj : netinit.c $(MULTIHDR)
    wcc386 netinit.c $(CFLAGS) /fo=$@
icrc.obj : icrc.c $(MULTIHDR)
    wcc386 icrc.c $(CFLAGS) /fo=$@
nettime.obj : nettime.c $(MULTIHDR)
    wcc386 nettime.c $(CFLAGS) /fo=$@
gcrc.obj : gcrc.c $(MULTIHDR)
    wcc386 gcrc.c $(CFLAGS) /fo=$@
logoff.obj : logoff.c $(MULTIHDR)
    wcc386 logoff.c $(CFLAGS) /fo=$@
sendpkt.obj : sendpkt.c $(MULTIHDR)
    wcc386 sendpkt.c $(CFLAGS) /fo=$@
dopkts.obj : dopkts.c $(MULTIHDR)
    wcc386 dopkts.c $(CFLAGS) /fo=$@
multifn.obj : multifn.c $(MULTIHDR)
    wcc386 multifn.c $(CFLAGS) /fo=$@
pktdef.obj : pktdef.c $(MULTIHDR)
    wcc386 pktdef.c $(CFLAGS) /fo=$@
pkttext.obj : pkttext.c $(MULTIHDR)
    wcc386 pkttext.c $(CFLAGS) /fo=$@
pktvars.obj : pktvars.c $(MULTIHDR)
    wcc386 pktvars.c $(CFLAGS) /fo=$@

# The fixed-point loop uses the original /ol /ot instruction order.
INTERFLAGS = /4r /s /or /of+ /ol /ot /zp1 /bt=dos
dointer.obj : dointer.c
    wcc386 dointer.c $(INTERFLAGS) /fo=$@

# The DPMI call frame passes its data selector to int386x.
CDINTFLAGS = /4r /s /or /of+ /5r /otexan /zp1 /zgp /bt=dos
cdint.obj : cdint.c cdrom.h dpmireg.h
    wcc386 cdint.c $(CDINTFLAGS) /fo=$@

# Audio control shares the driver headers and the packed game configuration.
AUDIOHDR = audioctl.h cfgvars.h fx_man.h music.h sndcards.h
sndstart.obj : sndstart.c $(AUDIOHDR)
    wcc386 sndstart.c $(CFLAGS) /fo=$@
sndstop.obj : sndstop.c $(AUDIOHDR)
    wcc386 sndstop.c $(CFLAGS) /fo=$@
musstart.obj : musstart.c $(AUDIOHDR)
    wcc386 musstart.c $(CFLAGS) /fo=$@
musstop.obj : musstop.c $(AUDIOHDR)
    wcc386 musstop.c $(CFLAGS) /fo=$@
sndalloc.obj : sndalloc.c usrhooks.h
    wcc386 sndalloc.c $(CFLAGS) /fo=$@
sndfree.obj : sndfree.c usrhooks.h
    wcc386 sndfree.c $(CFLAGS) /fo=$@
cfgdefs.obj : cfgdefs.c cfgvars.h fx_man.h sndcards.h player.h userdefs.h
    wcc386 cfgdefs.c $(CFLAGS) /fo=$@

# MemCheck uses size optimization. Some shared bodies require declaration order.
MCFLAGS = /4r /s /or /os /zp1 /bt=dos
MCFRAME = /4r /s /or /of+ /os /zp1 /bt=dos
MCORDER = /4r /s /of+ /os /zp1 /bt=dos
MCLOGFLAGS = /4r /s /os /bt=dos
MCPTRFLAGS = /4r /s /os /zp1 /bt=dos
MCNODE = /4r /s /of+ /os /ol /oa /zp1 /bt=dos
MCFRAMEP = /4r /s /of+ /os /zp1 /zgp /bt=dos
MCERRFLAGS = /4r /s /or /of+ /os /bt=dos
MCBLOCK = /4r /s /of /os /zp1 /bt=dos
MCSTACK = /4r /s /os /zp1 /zgp /bt=dos
MCTREE = /4r /s /os /of /zgp /zp1 /bt=dos
MCFORMAT = /4r /s /of /os /zp1 /zgp /bt=dos
mcadjust.obj : mcadjust.c mcblock.h
    wcc386 mcadjust.c $(MCBLOCK) /fo=$@
mcmarkst.obj : mcmarkst.c mcstack.h mcrun.h
    wcc386 mcmarkst.c $(MCSTACK) /fo=$@
mcmkfile.obj : mcmkfile.c mctree.h handles.h
    wcc386 mcmkfile.c $(MCTREE) /fo=$@
mclctn.obj : mclctn.c mcformat.h mcblock.h mctext.h
    wcc386 mclctn.c $(MCFORMAT) /fo=$@
mcctx.obj : mcctx.c mcformat.h mcblock.h mctext.h
    wcc386 mcctx.c $(MCFORMAT) /fo=$@
mcrecord.obj : mcrecord.c mcformat.h mcblock.h mctext.h
    wcc386 mcrecord.c $(MCFORMAT) /fo=$@
mcdescr.obj : mcdescr.c mcformat.h mcblock.h
    wcc386 mcdescr.c $(MCFRAME) /fo=$@
mclgind.obj : mclgind.c mclogio.h mctext.h
    wcc386 mclgind.c $(MCFRAME) /fo=$@
mclgopen.obj : mclgopen.c mclogio.h
    wcc386 mclgopen.c $(MCFRAME) /fo=$@
mclgclos.obj : mclgclos.c mclogio.h
    wcc386 mclgclos.c $(MCFRAME) /fo=$@
mcreadop.obj : mcreadop.c mcopt.h
    wcc386 mcreadop.c $(MCORDER) /fo=$@
mcloadop.obj : mcloadop.c mcopt.h mctext.h
    wcc386 mcloadop.c $(MCFRAME) /fo=$@
mcparse.obj : mcparse.c mcopt.h mctext.h
    wcc386 mcparse.c $(MCORDER) /fo=$@
mchpmsg.obj : mchpmsg.c mctext.h
    wcc386 mchpmsg.c $(MCFLAGS) /fo=$@
mclgmsg.obj : mclgmsg.c mctext.h
    wcc386 mclgmsg.c $(MCFLAGS) /fo=$@
mcdpmsg.obj : mcdpmsg.c mctext.h
    wcc386 mcdpmsg.c $(MCFLAGS) /fo=$@
mcopmsg.obj : mcopmsg.c mctext.h
    wcc386 mcopmsg.c $(MCFLAGS) /fo=$@
mcvrmsg.obj : mcvrmsg.c mctext.h
    wcc386 mcvrmsg.c $(MCFLAGS) /fo=$@
mclogdef.obj : mclogdef.c mclogio.h
    wcc386 mclogdef.c $(MCFLAGS) /fo=$@
mcenv.obj : mcenv.c mcopt.h
    wcc386 mcenv.c $(MCFLAGS) /fo=$@
mclgvar.obj : mclgvar.c mclogio.h
    wcc386 mclgvar.c $(MCFLAGS) /fo=$@
mcctxbuf.obj : mcctxbuf.c mcformat.h mcblock.h
    wcc386 mcctxbuf.c $(MCFLAGS) /fo=$@
mcpat.obj : mcpat.c
    wcc386 mcpat.c $(MCFLAGS) /fo=$@
mcerrnam.obj : mcerrnam.c mcerror.h
    wcc386 mcerrnam.c $(MCERRFLAGS) /fo=$@
mcerrtab.obj : mcerrtab.c mcerror.h
    wcc386 mcerrtab.c $(MCFLAGS) /fo=$@
mcundef.obj : mcundef.c mcerror.h
    wcc386 mcundef.c $(MCFLAGS) /fo=$@
mcprtln.obj : mcprtln.c
    wcc386 mcprtln.c $(MCFRAMEP) /fo=$@
mclnfmt.obj : mclnfmt.c
    wcc386 mclnfmt.c $(MCFLAGS) /fo=$@
mcguard.obj : mcguard.c mcblock.h
    wcc386 mcguard.c $(MCFRAME) /fo=$@
mcfreeop.obj : mcfreeop.c mcblock.h
    wcc386 mcfreeop.c $(MCFRAME) /fo=$@
mcexnop.obj : mcexnop.c
    wcc386 mcexnop.c $(MCFLAGS) /fo=$@
mcbtnop.obj : mcbtnop.c
    wcc386 mcbtnop.c $(MCFLAGS) /fo=$@
mcrpnop.obj : mcrpnop.c
    wcc386 mcrpnop.c $(MCFLAGS) /fo=$@
mcmark.obj : mcmark.c handles.h
    wcc386 mcmark.c $(MCFRAME) /fo=$@
mcdisk.obj : mcdisk.c mctree.h handles.h
    wcc386 mcdisk.c $(MCFRAME) /fo=$@
mcterr.obj : mcterr.c mctree.h handles.h
    wcc386 mcterr.c $(MCFRAME) /fo=$@
mctcount.obj : mctcount.c mctree.h handles.h
    wcc386 mctcount.c $(MCFLAGS) /fo=$@
mctstat.obj : mctstat.c mctree.h handles.h
    wcc386 mctstat.c $(MCFLAGS) /fo=$@
mccall.obj : mccall.c mcblock.h mctrack.h
    wcc386 mccall.c $(CFLAGS) /fo=$@
mctfmt.obj : mctfmt.c
    wcc386 mctfmt.c $(MCFLAGS) /fo=$@
mctdef.obj : mctdef.c mctree.h handles.h
    wcc386 mctdef.c $(MCFLAGS) /fo=$@
mctmsg.obj : mctmsg.c
    wcc386 mctmsg.c $(MCFLAGS) /fo=$@
mccback.obj : mccback.c mcblock.h mctrack.h
    wcc386 mccback.c $(MCFLAGS) /fo=$@
mccurfil.obj : mccurfil.c mcstate.h mcrun.h
    wcc386 mccurfil.c $(MCFLAGS) /fo=$@
mccurlin.obj : mccurlin.c mcstate.h mcrun.h
    wcc386 mccurlin.c $(MCFLAGS) /fo=$@
mcifile.obj : mcifile.c mcstate.h mcrun.h
    wcc386 mcifile.c $(MCFLAGS) /fo=$@
mciline.obj : mciline.c mcstate.h mcrun.h
    wcc386 mciline.c $(MCFLAGS) /fo=$@
mcgetop.obj : mcgetop.c mcstate.h mcrun.h
    wcc386 mcgetop.c $(MCFLAGS) /fo=$@
mcgetst.obj : mcgetst.c mcstate.h mcrun.h
    wcc386 mcgetst.c $(MCFLAGS) /fo=$@
mcactrec.obj : mcactrec.c mcstate.h mcrun.h
    wcc386 mcactrec.c $(MCFLAGS) /fo=$@
mclasts.obj : mclasts.c mcstate.h mcrun.h
    wcc386 mclasts.c $(MCFLAGS) /fo=$@
mclastop.obj : mclastop.c mcstate.h mcrun.h
    wcc386 mclastop.c $(MCFLAGS) /fo=$@
mcacount.obj : mcacount.c mcstate.h mcrun.h
    wcc386 mcacount.c $(MCFLAGS) /fo=$@
mcadded.obj : mcadded.c mcstate.h mcrun.h
    wcc386 mcadded.c $(MCFLAGS) /fo=$@
mcremov.obj : mcremov.c mcstate.h mcrun.h
    wcc386 mcremov.c $(MCFLAGS) /fo=$@
mcallocn.obj : mcallocn.c mcstate.h mcrun.h
    wcc386 mcallocn.c $(MCFLAGS) /fo=$@
mcfreen.obj : mcfreen.c mcstate.h mcrun.h
    wcc386 mcfreen.c $(MCFLAGS) /fo=$@
mcerrors.obj : mcerrors.c mcstate.h mcrun.h
    wcc386 mcerrors.c $(MCFLAGS) /fo=$@
mcleak.obj : mcleak.c mcstate.h mcrun.h
    wcc386 mcleak.c $(MCFLAGS) /fo=$@
mcmsgon.obj : mcmsgon.c mcstate.h mcrun.h
    wcc386 mcmsgon.c $(MCFLAGS) /fo=$@
mcflush.obj : mcflush.c
    wcc386 mcflush.c $(MCFLAGS) /fo=$@
mcinitno.obj : mcinitno.c
    wcc386 mcinitno.c $(MCFLAGS) /fo=$@
mcfinno.obj : mcfinno.c
    wcc386 mcfinno.c $(MCFLAGS) /fo=$@
mcheap.obj : mcheap.c mcrun.h
    wcc386 mcheap.c $(MCFRAME) /fo=$@
mccmp.obj : mccmp.c handles.h
    wcc386 mccmp.c $(MCFRAME) /fo=$@
mcnest.obj : mcnest.c mcrun.h
    wcc386 mcnest.c $(MCFLAGS) /fo=$@
mcactive.obj : mcactive.c mcrun.h
    wcc386 mcactive.c $(MCFLAGS) /fo=$@
mclogon.obj : mclogon.c mcrun.h
    wcc386 mclogon.c $(MCFLAGS) /fo=$@
mcautofl.obj : mcautofl.c mcrun.h
    wcc386 mcautofl.c $(MCFRAME) /fo=$@
mcpath.obj : mcpath.c mcrun.h
    wcc386 mcpath.c $(MCFRAME) /fo=$@
mcwait.obj : mcwait.c mcrun.h
    wcc386 mcwait.c $(MCFRAME) /fo=$@
mcrocket.obj : mcrocket.c mcrun.h
    wcc386 mcrocket.c $(MCFLAGS) /fo=$@
mcrptrec.obj : mcrptrec.c mcblock.h
    wcc386 mcrptrec.c $(MCORDER) /fo=$@
mccheck.obj : mccheck.c mcrun.h
    wcc386 mccheck.c $(MCFLAGS) /fo=$@
mclogen.obj : mclogen.c mcstate.h mcrun.h
    wcc386 mclogen.c $(MCLOGFLAGS) /fo=$@
mcsmall.obj : mcsmall.c mcnull.h mcrun.h
    wcc386 mcsmall.c $(MCPTRFLAGS) /fo=$@
mcwords.obj : mcwords.c handles.h
    wcc386 mcwords.c $(MCNODE) /fo=$@
mcnear.obj : mcnear.c mcnull.h mcrun.h
    wcc386 mcnear.c $(MCFRAME) /fo=$@
mcfar.obj : mcfar.c mcnull.h mcrun.h
    wcc386 mcfar.c $(MCFRAME) /fo=$@
mcnulls.obj : mcnulls.c mcnull.h mcrun.h
    wcc386 mcnulls.c $(MCFLAGS) /fo=$@
mcstore.obj : mcstore.c handles.h
    wcc386 mcstore.c $(MCFLAGS) /fo=$@
mcnullv.obj : mcnullv.c mcnull.h mcrun.h
    wcc386 mcnullv.c $(MCFLAGS) /fo=$@
mcendop.obj : mcendop.c mcops.h mcrun.h
    wcc386 mcendop.c $(MCFLAGS) /fo=$@
mcinstk.obj : mcinstk.c mcstack.h mcrun.h
    wcc386 mcinstk.c $(MCFRAME) /fo=$@
mcclrstk.obj : mcclrstk.c mcstack.h mcrun.h
    wcc386 mcclrstk.c $(MCFLAGS) /fo=$@
mcsetvec.obj : mcsetvec.c mcrun.h
    wcc386 mcsetvec.c $(MCFRAME) /fo=$@
mcsethp.obj : mcsethp.c mcops.h mcrun.h
    wcc386 mcsethp.c $(MCFRAME) /fo=$@
mcsetfn.obj : mcsetfn.c mcrun.h
    wcc386 mcsetfn.c $(MCFRAMEP) /fo=$@
mcheapv.obj : mcheapv.c mcops.h mcrun.h
    wcc386 mcheapv.c $(MCFLAGS) /fo=$@
mcstkbss.obj : mcstkbss.c mcstack.h mcrun.h
    wcc386 mcstkbss.c $(MCFLAGS) /fo=$@
mcophook.obj : mcophook.c mcops.h mcrun.h
    wcc386 mcophook.c $(MCFLAGS) /fo=$@
mcfnhook.obj : mcfnhook.c mcrun.h
    wcc386 mcfnhook.c $(MCFLAGS) /fo=$@
mcorigin.obj : mcorigin.c mcformat.h mcblock.h
    wcc386 mcorigin.c $(MCFLAGS) /fo=$@
mcopname.obj : mcopname.c mcformat.h mcblock.h mcfar.h
    wcc386 mcopname.c $(MCORDER) /fo=$@
mcinital.obj : mcinital.c mcformat.h mcblock.h mcfar.h
    wcc386 mcinital.c $(MCORDER) /fo=$@
mcrptstr.obj : mcrptstr.c
    wcc386 mcrptstr.c $(MCFLAGS) /fo=$@
mctrcstr.obj : mctrcstr.c mcnames.h
    wcc386 mctrcstr.c $(MCFLAGS) /fo=$@
mcrptbss.obj : mcrptbss.c mcleak.h mcblock.h
    wcc386 mcrptbss.c $(MCFLAGS) /fo=$@
mcopbuf.obj : mcopbuf.c mcformat.h mcblock.h
    wcc386 mcopbuf.c $(MCFLAGS) /fo=$@
mcstate.obj : mcstate.c mcstate.h mcrun.h
    wcc386 mcstate.c $(MCFLAGS) /fo=$@
mcmsgs.obj : mcmsgs.c mcstate.h mcrun.h
    wcc386 mcmsgs.c $(MCFLAGS) /fo=$@

.c.obj:
    wcc386 $< $(CFLAGS) /fo=$@
