# Run separately to keep the complete engine dependencies out of the
# library builds in DOS conventional memory.
fulleng.obj : fulleng.c engbase.c dpmirm.c dpmifar.c vesabios.c vesainit.c vesapage.c vesa.h dpmiregs.h &
             vidscan.c mode100.c frmtime.c clbox.c inside.c getangle.c ksqrt.c krecip.c &
             animate.c neighz.c dragpt.c lastwall.c updsect.c setview.c setxmode.c &
             viewfill.c pagefill.c pixels.c pixstore.h viewtile.c viewback.c tilerot.c viewfill.h &
             presregs.c vesares.c engheap.c rooms.c scanfull.c walfrnt.c sprfront.c bfront.c &
             wallbnch.c prepwall.c planes.c wcols.c transwal.c loadpal.c hline.c &
             loadmap.c savemap.c loadtabl.c transcol.c vidshut.c page100.c loadart.c &
             clipline.c scrncap.c sqrtinit.c tilecopy.c drawproj.c &
             sprpos.c initspr.c insert.c sprlists.c sprchang.c viewang.c &
             maskdraw.c spr100.c ceilspr.c pushmove.c rotpoint.c text16.c text256.c &
             palookmk.c palinit.c stereo.c vgavtime.c &
             setbrigh.c clpoly.c fillpoly.c cmpmir.c ceilscan.c ceilhl.c bgeom.h &
             bsprite.h scale4.h bufbyte.h vgaport.h dmul14.h buildmsg.h &
              vizporta.c hit100.c cliplins.c clipadd.c keepaway.c &
              raytrace.c mouse.c bmouse.h editunit.c codehelp.c edvideo.c lines.c line256.c &
              line16.c modes16.c clear2d.c grid2d.c screen2d.c krand.c zrange.c rot100.c &
              clipfour.c map100.c prepmir.c sectwall.c slphgt.c slpsqrt.h align.c &
              wallproj.c grouscan.c pallook.c
    wcc386 fulleng.c /4r /s /or /bt=dos /fo=$@
