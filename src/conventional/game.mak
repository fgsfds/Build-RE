# Deer gameplay and drawing, using the same 10.5 compiler as the runtime.
CFLAGS = /4r /s /or /of+ /5r /otexan /zp1 /bt=dos

all : actor.obj clrspr.obj findmark.obj forceang.obj hitwall.obj &
      invent.obj footstep.obj huntprop.obj noanimal.obj rustle.obj &
      tree.obj marktile.obj cachespr.obj cachelvl.obj &
      skipdump.obj initial.obj view.obj camera.obj resize.obj &
      menuset.obj textin.obj tictog.obj getanim.obj setanim.obj &
      actlook.obj actname.obj analog.obj cfgdefs.obj actnames.obj cfgtext.obj &
      buttons.obj dist2d.obj dist3d.obj sectorz.obj validsec.obj &
      screen.obj decimal.obj menubg.obj drawback.obj range.obj reticle.obj &
      smalltxt.obj smallflg.obj digits.obj textpair.obj glyph.obj &
      quotes.obj setquote.obj &
      menutext.obj myospal.obj myospals.obj counter.obj rd2pal.obj &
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
      netdone.obj logon.obj outsize.obj socket.obj flushpkt.obj &
      mcguard.obj mcfreeop.obj mcexnop.obj mcbtnop.obj mcrpnop.obj &
      mcmark.obj mcdisk.obj mcterr.obj mctcount.obj mctstat.obj &
      mccall.obj mctfmt.obj mctdef.obj mctmsg.obj mccback.obj &
      gamedef.obj cfgstate.obj inputdef.obj pktdef.obj huntdef.obj &
      huntdata.obj scordata.obj scopdata.obj gamevars.obj .SYMBOLIC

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

# MemCheck uses packed literals and size optimization, with two frame policies.
MCFLAGS = /4r /s /or /os /zp1 /bt=dos
MCFRAME = /4r /s /or /of+ /os /zp1 /bt=dos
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

.c.obj:
    wcc386 $< $(CFLAGS) /fo=$@
