# Deer gameplay and drawing, using the same 10.5 compiler as the runtime.
CFLAGS = /4r /s /or /of+ /5r /otexan /zp1 /bt=dos

all : actor.obj clrspr.obj findmark.obj forceang.obj hitwall.obj &
      invent.obj footstep.obj huntprop.obj noanimal.obj rustle.obj &
      tree.obj marktile.obj skipdump.obj initial.obj view.obj &
      buttons.obj dist2d.obj dist3d.obj sectorz.obj validsec.obj &
      screen.obj decimal.obj menubg.obj range.obj reticle.obj &
      smalltxt.obj smallflg.obj digits.obj textpair.obj glyph.obj &
      menutext.obj myospal.obj myospals.obj counter.obj rd2pal.obj &
      rd3pal.obj rdpal.obj &
      agedeer.obj ageboar.obj huntwind.obj hunclock.obj timer0.obj &
      timer1.obj timer2.obj timer3.obj togmap.obj resetmap.obj rantime.obj &
      ranclock.obj addscore.obj resetsta.obj flagstat.obj redraw.obj &
      getdecoy.obj clrdecoy.obj decoys.obj ceilspac.obj florspac.obj &
      gettime.obj score.obj scope.obj &
      fragclr.obj weapinit.obj noise.obj wakeup.obj myos.obj &
      badguy.obj badpic.obj hitdst.obj farangle.obj farpoint.obj &
      icrc.obj gcrc.obj scpspr.obj waterini.obj killinfo.obj &
      huntmap.obj &
      huntdata.obj scordata.obj scopdata.obj gamevars.obj .SYMBOLIC

.c.obj:
    wcc386 $< $(CFLAGS) /fo=$@
