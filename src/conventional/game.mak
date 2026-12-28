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

.c.obj:
    wcc386 $< $(CFLAGS) /fo=$@
