# Isolated DOS Watcom link experiment. Run inside the stage only.
CC = wcc386
HOSTMODE =
CC105 = $(CC)
AS = wasm
AR = wlib
LD = wlink
CFLAGS = /4r /s /or /bt=dos
HOSTFLAGS = /4r /s /os /bt=dos
STREAMFLAGS = /4r /s /or /ms /r /bt=dos
STRINGFLAGS = /4r /ms /r /s /fpc /zl /zld /bt=dos
RT3FLAGS = /3r /ms /r /s /fpc /zl /zld /bt=dos /zp1
GAME = interp.obj intdraw.obj
BUILD = ksqrt.obj krand.obj slphgt.obj
SUPPORT = host.obj state.obj returns.obj

!ifdef MARKLINK
marks : marks.exe .SYMBOLIC
audglue.obj : audglue.asm
audrefs.obj : audrefs.c
    $(CC) audrefs.c $(CFLAGS) /zp1 /nm=audrefs /fo=$@
strstart.obj : strstart.asm
hmimark.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dDISTINCT_MARKERS /nm=hmimark /fo=$@
tvnoop.obj : tvnoop.c
    $(CC) tvnoop.c $(CFLAGS) /dDISTINCT_MARKERS /nm=tvnoop /fo=$@
marks.exe : audglue.obj hmimark.obj tvnoop.obj audrefs.obj strstart.obj marks.rsp
    $(LD) @marks.rsp
!else
!ifdef JOINLINK
# Sector panning, player and runtime helpers.
joins : joins.exe .SYMBOLIC
rtleaf.obj : rtleaf.c
    $(CC) rtleaf.c $(CFLAGS) /nm=rtleaf /fo=$@
rtirq.obj : rtirq.c
    $(CC) rtirq.c $(CFLAGS) /nm=rtirq /fo=$@
portio.obj : portio.c
    $(CC) portio.c $(CFLAGS) /nm=portio /fo=$@
sectpan.obj : sectpan.c
    $(CC) sectpan.c $(CFLAGS) /nm=sectpan /fo=$@
panset.obj : sectpan.c
    $(CC) sectpan.c $(CFLAGS) /dPAN_SETUP /nm=panset /fo=$@
panguard.obj : sectpan.c
    $(CC) sectpan.c $(CFLAGS) /dPAN_GUARD /nm=panguard /fo=$@
panidx.obj : sectpan.c
    $(CC) sectpan.c $(CFLAGS) /dPAN_INDEX /nm=panidx /fo=$@
actsect.obj : actsect.c bgeom.h doorreg.h doorrec.h
    $(CC) actsect.c $(CFLAGS) /nm=actsect /fo=$@
pgeom.obj : pgeom.c
    $(CC) pgeom.c $(CFLAGS) /nm=pgeom /fo=$@
pgfields.obj : pgfields.c
    $(CC) pgfields.c $(CFLAGS) /nm=pgfields /fo=$@
pentry.obj : pentry.c
    $(CC) pentry.c $(CFLAGS) /nm=pentry /fo=$@
pprefix.obj : pprefix.c
    $(CC) pprefix.c $(CFLAGS) /nm=pprefix /fo=$@
pptail.obj : pptail.c
    $(CC) pptail.c $(CFLAGS) /nm=pptail /fo=$@
movrej.obj : movrej.c
    $(CC) movrej.c $(CFLAGS) /nm=movrej /fo=$@
movsec.obj : movsec.c
    $(CC) movsec.c $(CFLAGS) /nm=movsec /fo=$@
movcmp.obj : movcmp.c
    $(CC) movcmp.c $(CFLAGS) /nm=movcmp /fo=$@
movcwde.obj : movcwde.c
    $(CC) movcwde.c $(CFLAGS) /nm=movcwde /fo=$@
joincall.obj : joincall.asm
strstart.obj : strstart.asm
jd00.obj : joindata.asm
    $(AS) -3r -dJD00 -fo=$@ joindata.asm
jd01.obj : joindata.asm
    $(AS) -3r -dJD01 -fo=$@ joindata.asm
jd02.obj : joindata.asm
    $(AS) -3r -dJD02 -fo=$@ joindata.asm
jd03.obj : joindata.asm
    $(AS) -3r -dJD03 -fo=$@ joindata.asm
jd04.obj : joindata.asm
    $(AS) -3r -dJD04 -fo=$@ joindata.asm
jd05.obj : joindata.asm
    $(AS) -3r -dJD05 -fo=$@ joindata.asm
jd06.obj : joindata.asm
    $(AS) -3r -dJD06 -fo=$@ joindata.asm
jd07.obj : joindata.asm
    $(AS) -3r -dJD07 -fo=$@ joindata.asm

joins.exe : rtleaf.obj rtirq.obj portio.obj sectpan.obj panset.obj panguard.obj &
              panidx.obj actsect.obj pgeom.obj pgfields.obj pentry.obj pprefix.obj &
              pptail.obj movrej.obj movsec.obj movcmp.obj movcwde.obj joincall.obj &
              jd00.obj jd01.obj jd02.obj jd03.obj jd04.obj jd05.obj &
              jd06.obj jd07.obj strstart.obj joins.rsp
    $(LD) @joins.rsp
!else
!ifdef PNLLINK
# Inventory, path following and menu height calculations.
panel : panel.exe .SYMBOLIC
ivpanel.obj : ivpanel.c
    $(CC) ivpanel.c $(CFLAGS) /nm=ivpanel /fo=$@
ivaction.obj : ivpanel.c
    $(CC) ivpanel.c $(CFLAGS) /dPANEL_ACTIONS /nm=ivaction /fo=$@
ivcells.obj : ivpanel.c
    $(CC) ivpanel.c $(CFLAGS) /dPANEL_GRID /nm=ivcells /fo=$@
ivgroups.obj : ivpanel.c
    $(CC) ivpanel.c $(CFLAGS) /dPANEL_GROUPS /nm=ivgroups /fo=$@
ivmasks.obj : ivpanel.c
    $(CC) ivpanel.c $(CFLAGS) /dPANEL_MASKS /nm=ivmasks /fo=$@
ivarrows.obj : ivpanel.c
    $(CC) ivpanel.c $(CFLAGS) /dPANEL_ARROWS /nm=ivarrows /fo=$@
invpan.obj : invpan.c
    $(CC) invpan.c $(CFLAGS) /nm=invpan /fo=$@
invscrl.obj : invscrl.c
    $(CC) invscrl.c $(CFLAGS) /nm=invscrl /fo=$@
invgrid.obj : invgrid.c
    $(CC) invgrid.c $(CFLAGS) /nm=invgrid /fo=$@
invdraw.obj : invdraw.c
    $(CC) invdraw.c $(CFLAGS) /nm=invdraw /fo=$@
invdrop.obj : invdrop.c
    $(CC) invdrop.c $(CFLAGS) /nm=invdrop /fo=$@
invpick.obj : invpick.c
    $(CC) invpick.c $(CFLAGS) /nm=invpick /fo=$@
pathmove.obj : pathmove.c
    $(CC) pathmove.c $(CFLAGS) /nm=pathmove /fo=$@
mvlimit.obj : pathmove.c
    $(CC) pathmove.c $(CFLAGS) /dMOVE_LIMIT /nm=mvlimit /fo=$@
mvprobe.obj : pathmove.c
    $(CC) pathmove.c $(CFLAGS) /dMOVE_PROBE /nm=mvprobe /fo=$@
mvturn.obj : pathmove.c
    $(CC) pathmove.c $(CFLAGS) /dMOVE_TURN /nm=mvturn /fo=$@
mvoff.obj : mvoff.c
    $(CC) mvoff.c $(CFLAGS) /nm=mvoff /fo=$@
mnhgtadd.obj : mnhgtadd.c
    $(CC) mnhgtadd.c $(CFLAGS) /nm=mnhgtadd /fo=$@
pnlcall.obj : pnlcall.asm
strstart.obj : strstart.asm
pd00.obj : pnldata.asm
    $(AS) -3r -dPD00 -fo=$@ pnldata.asm
pd01.obj : pnldata.asm
    $(AS) -3r -dPD01 -fo=$@ pnldata.asm
pd02.obj : pnldata.asm
    $(AS) -3r -dPD02 -fo=$@ pnldata.asm
pd03.obj : pnldata.asm
    $(AS) -3r -dPD03 -fo=$@ pnldata.asm
pd04.obj : pnldata.asm
    $(AS) -3r -dPD04 -fo=$@ pnldata.asm
pd05.obj : pnldata.asm
    $(AS) -3r -dPD05 -fo=$@ pnldata.asm
pd06.obj : pnldata.asm
    $(AS) -3r -dPD06 -fo=$@ pnldata.asm
pd07.obj : pnldata.asm
    $(AS) -3r -dPD07 -fo=$@ pnldata.asm

panel.exe : ivpanel.obj ivaction.obj ivcells.obj ivgroups.obj ivmasks.obj ivarrows.obj &
              invpan.obj invscrl.obj invgrid.obj invdraw.obj invdrop.obj invpick.obj &
              pathmove.obj mvlimit.obj mvprobe.obj mvturn.obj mvoff.obj mnhgtadd.obj &
              pnlcall.obj pd00.obj pd01.obj pd02.obj pd03.obj pd04.obj &
              pd05.obj pd06.obj pd07.obj strstart.obj panel.rsp
    $(LD) @panel.rsp
!else
!ifdef VIEWLINK
# Gameplay frame, viewport, overlay and menu passes.
display : display.exe .SYMBOLIC
entdraw.obj : entdraw.c
    $(CC) entdraw.c $(CFLAGS) /nm=entdraw /fo=$@
menurwy.obj : menurwy.c
    $(CC) menurwy.c $(CFLAGS) /nm=menurwy /fo=$@
mnplain.obj : mnplain.c
    $(CC) mnplain.c $(CFLAGS) /nm=mnplain /fo=$@
mnstep.obj : mnstep.c
    $(CC) mnstep.c $(CFLAGS) /nm=mnstep /fo=$@
mncenter.obj : mncenter.c
    $(CC) mncenter.c $(CFLAGS) /nm=mncenter /fo=$@
mnslider.obj : mnslider.c
    $(CC) mnslider.c $(CFLAGS) /nm=mnslider /fo=$@
mnspace.obj : mnspace.c
    $(CC) mnspace.c $(CFLAGS) /nm=mnspace /fo=$@
mntoggle.obj : mntoggle.c
    $(CC) mntoggle.c $(CFLAGS) /nm=mntoggle /fo=$@
mnright.obj : mnright.c
    $(CC) mnright.c $(CFLAGS) /nm=mnright /fo=$@
mnrowadv.obj : mnrowadv.c
    $(CC) mnrowadv.c $(CFLAGS) /nm=mnrowadv /fo=$@
mnhgtsum.obj : mnhgtsum.c
    $(CC) mnhgtsum.c $(CFLAGS) /nm=mnhgtsum /fo=$@
mntgrght.obj : mntgrght.c
    $(CC) mntgrght.c $(CFLAGS) /nm=mntgrght /fo=$@
mnframe.obj : mnframe.c
    $(CC) mnframe.c $(CFLAGS) /nm=mnframe /fo=$@
mnreturn.obj : mnreturn.c menutext.c drawsml.c menudraw.c drawintr.c &
               animint.c menusect.h showintr.c menurec.h
    $(CC) mnreturn.c $(CFLAGS) /dPASS_RETURN /dFATE_DOS_SHORT_NAMES /nm=mnreturn /fo=$@
mnfocus.obj : mnreturn.c menutext.c drawsml.c menudraw.c drawintr.c &
               animint.c menusect.h showintr.c menurec.h
    $(CC) mnreturn.c $(CFLAGS) /dPASS_FOCUS /nm=mnfocus /fo=$@
mnswitch.obj : mnreturn.c menutext.c drawsml.c menudraw.c drawintr.c &
               animint.c menusect.h showintr.c menurec.h
    $(CC) mnreturn.c $(CFLAGS) /dPASS_SWITCH /nm=mnswitch /fo=$@
mnbar.obj : mnreturn.c menutext.c drawsml.c menudraw.c drawintr.c &
               animint.c menusect.h showintr.c menurec.h
    $(CC) mnreturn.c $(CFLAGS) /dPASS_SLIDER /nm=mnbar /fo=$@
mnlabel.obj : mnreturn.c menutext.c drawsml.c menudraw.c drawintr.c &
               animint.c menusect.h showintr.c menurec.h
    $(CC) mnreturn.c $(CFLAGS) /dPASS_TOGGLE /nm=mnlabel /fo=$@
mnloop.obj : mnreturn.c menutext.c drawsml.c menudraw.c drawintr.c &
               animint.c menusect.h showintr.c menurec.h
    $(CC) mnreturn.c $(CFLAGS) /dPASS_LOOP /nm=mnloop /fo=$@
frcamera.obj : frcamera.c
    $(CC) frcamera.c $(CFLAGS) /dFRAME_CAMERA /nm=frcamera /fo=$@
frselect.obj : frcamera.c
    $(CC) frcamera.c $(CFLAGS) /dFRAME_SELECTION /nm=frselect /fo=$@
frover.obj : frcamera.c
    $(CC) frcamera.c $(CFLAGS) /dFRAME_OVERLAY /nm=frover /fo=$@
frviews.obj : frcamera.c
    $(CC) frcamera.c $(CFLAGS) /dFRAME_VIEWS /nm=frviews /fo=$@
frcheck.obj : frcamera.c
    $(CC) frcamera.c $(CFLAGS) /dFRAME_GRID_CHECK /nm=frcheck /fo=$@
rhud.obj : rhud.c
    $(CC) rhud.c $(CFLAGS) /nm=rhud /fo=$@
rview.obj : rview.c
    $(CC) rview.c $(CFLAGS) /nm=rview /fo=$@
rviewfld.obj : rviewfld.c
    $(CC) rviewfld.c $(CFLAGS) /nm=rviewfld /fo=$@
vwzfld.obj : rviewfld.c
    $(CC) rviewfld.c $(CFLAGS) /dFATE_WORLD_Z_FIELDS /nm=vwzfld /fo=$@
vport.obj : vport.c
    $(CC) vport.c $(CFLAGS) /nm=vport /fo=$@
vpcase.obj : vpcase.c
    $(CC) vpcase.c $(CFLAGS) /nm=vpcase /fo=$@
closehit.obj : closehit.c
    $(CC) closehit.c $(CFLAGS) /nm=closehit /fo=$@
rfinish.obj : rfinish.c
    $(CC) rfinish.c $(CFLAGS) /nm=rfinish /fo=$@
rmid.obj : rmid.c
    $(CC) rmid.c $(CFLAGS) /nm=rmid /fo=$@
rsetup.obj : rsetup.c
    $(CC) rsetup.c $(CFLAGS) /nm=rsetup /fo=$@
rcamera.obj : rcamera.c
    $(CC) rcamera.c $(CFLAGS) /nm=rcamera /fo=$@
rcamfld.obj : rcamfld.c
    $(CC) rcamfld.c $(CFLAGS) /nm=rcamfld /fo=$@
rangle.obj : rangle.c
    $(CC) rangle.c $(CFLAGS) /nm=rangle /fo=$@
rangsum.obj : rangsum.c
    $(CC) rangsum.c $(CFLAGS) /nm=rangsum /fo=$@
rselect.obj : rselect.c
    $(CC) rselect.c $(CFLAGS) /nm=rselect /fo=$@
rworld.obj : rworld.c
    $(CC) rworld.c $(CFLAGS) /nm=rworld /fo=$@
rtimed.obj : rtimed.c
    $(CC) rtimed.c $(CFLAGS) /nm=rtimed /fo=$@
rparam.obj : rparam.c
    $(CC) rparam.c $(CFLAGS) /nm=rparam /fo=$@
rclip.obj : rclip.c
    $(CC) rclip.c $(CFLAGS) /nm=rclip /fo=$@
rweapon.obj : rweapon.c
    $(CC) rweapon.c $(CFLAGS) /nm=rweapon /fo=$@
rlisten.obj : rlisten.c
    $(CC) rlisten.c $(CFLAGS) /nm=rlisten /fo=$@
rsector.obj : rsector.c
    $(CC) rsector.c $(CFLAGS) /nm=rsector /fo=$@
rlfinish.obj : rlfinish.c
    $(CC) rlfinish.c $(CFLAGS) /nm=rlfinish /fo=$@
viewcall.obj : viewcall.asm
strstart.obj : strstart.asm
vd00.obj : viewdata.asm
    $(AS) -3r -dVD00 -fo=$@ viewdata.asm
vd01.obj : viewdata.asm
    $(AS) -3r -dVD01 -fo=$@ viewdata.asm
vd02.obj : viewdata.asm
    $(AS) -3r -dVD02 -fo=$@ viewdata.asm
vd03.obj : viewdata.asm
    $(AS) -3r -dVD03 -fo=$@ viewdata.asm
vd04.obj : viewdata.asm
    $(AS) -3r -dVD04 -fo=$@ viewdata.asm
vd05.obj : viewdata.asm
    $(AS) -3r -dVD05 -fo=$@ viewdata.asm
vd06.obj : viewdata.asm
    $(AS) -3r -dVD06 -fo=$@ viewdata.asm
vd07.obj : viewdata.asm
    $(AS) -3r -dVD07 -fo=$@ viewdata.asm
vd08.obj : viewdata.asm
    $(AS) -3r -dVD08 -fo=$@ viewdata.asm
vd09.obj : viewdata.asm
    $(AS) -3r -dVD09 -fo=$@ viewdata.asm

display.exe : entdraw.obj menurwy.obj mnplain.obj mnstep.obj mncenter.obj mnslider.obj &
              mnspace.obj mntoggle.obj mnright.obj mnrowadv.obj mnhgtsum.obj mntgrght.obj &
              mnframe.obj mnreturn.obj mnfocus.obj mnswitch.obj mnbar.obj mnlabel.obj &
              mnloop.obj frcamera.obj frselect.obj frover.obj frviews.obj frcheck.obj &
              rhud.obj rview.obj rviewfld.obj vwzfld.obj vport.obj vpcase.obj &
              closehit.obj rfinish.obj rmid.obj rsetup.obj rcamera.obj rcamfld.obj &
              rangle.obj rangsum.obj rselect.obj rworld.obj rtimed.obj rparam.obj &
              rclip.obj rweapon.obj rlisten.obj rsector.obj rlfinish.obj viewcall.obj &
              vd00.obj vd01.obj vd02.obj vd03.obj vd04.obj vd05.obj &
              vd06.obj vd07.obj vd08.obj vd09.obj strstart.obj display.rsp
    $(LD) @display.rsp
!else
!ifdef SHOTLINK
# Sprite physics, path selection, projectiles, encounters and sequences.
missiles : missiles.exe .SYMBOLIC
startseq.obj : startseq.c seqctx.h bsprite.h bgeom.h objseq.h
    $(CC) startseq.c $(CFLAGS) /nm=startseq /fo=$@
seqmove.obj : startseq.c seqctx.h bsprite.h bgeom.h objseq.h
    $(CC) startseq.c /3r /s /ot /bt=dos /dSEQUENCE_MOVE_LAYOUT=1 /nm=seqmove /fo=$@
playproj.obj : playproj.c copybuf.h
    $(CC) playproj.c $(CFLAGS) /nm=playproj /fo=$@
ppstore.obj : playproj.c copybuf.h
    $(CC) playproj.c $(CFLAGS) /dPLAYER_SHOT_STORE=1 /nm=ppstore /fo=$@
pporig.obj : playproj.c copybuf.h
    $(CC) playproj.c $(CFLAGS) /dPLAYER_SHOT_ORIGIN=1 /nm=pporig /fo=$@
pptrace.obj : playproj.c copybuf.h
    $(CC) playproj.c $(CFLAGS) /dPLAYER_SHOT_TRACE=1 /nm=pptrace /fo=$@
ppsector.obj : playproj.c copybuf.h
    $(CC) playproj.c $(CFLAGS) /dPLAYER_SHOT_SECTOR=1 /nm=ppsector /fo=$@
ppaim.obj : playproj.c copybuf.h
    $(CC) playproj.c $(CFLAGS) /dPLAYER_SHOT_AIM=1 /nm=ppaim /fo=$@
encexit.obj : encexit.c encstate.h bgeom.h bsprite.h trigger.h
    $(CC) encexit.c $(CFLAGS) /nm=encexit /fo=$@
enclatch.obj : encexit.c encstate.h bgeom.h bsprite.h trigger.h
    $(CC) encexit.c $(CFLAGS) /dENCOUNTER_LATCH_CONTEXT=1 /nm=enclatch /fo=$@
actreset.obj : actreset.c
    $(CC) actreset.c $(CFLAGS) /nm=actreset /fo=$@
encspawn.obj : encspawn.c encstate.h bgeom.h bsprite.h trigger.h
    $(CC) encspawn.c $(CFLAGS) /nm=encspawn /fo=$@
encbyte.obj : encbyte.c
    $(CC) encbyte.c $(CFLAGS) /nm=encbyte /fo=$@
pathtarg.obj : pathtarg.c
    $(CC) pathtarg.c $(CFLAGS) /nm=pathtarg /fo=$@
ptrace.obj : pathtarg.c
    $(CC) pathtarg.c $(CFLAGS) /dPATH_TRACE=1 /nm=ptrace /fo=$@
preload.obj : pathtarg.c
    $(CC) pathtarg.c $(CFLAGS) /dPATH_TRACE=2 /nm=preload /fo=$@
pcache.obj : pathtarg.c
    $(CC) pathtarg.c $(CFLAGS) /dPATH_CACHE /nm=pcache /fo=$@
ptidx.obj : ptidx.c
    $(CC) ptidx.c $(CFLAGS) /nm=ptidx /fo=$@
movphys.obj : movphys.c
    $(CC) movphys.c $(CFLAGS) /nm=movphys /fo=$@
mpkick.obj : movphys.c
    $(CC) movphys.c $(CFLAGS) /dMOTION_KICK /nm=mpkick /fo=$@
mpfall.obj : movphys.c
    $(CC) movphys.c $(CFLAGS) /dMOTION_FALL /nm=mpfall /fo=$@
mpwall.obj : movphys.c
    $(CC) movphys.c $(CFLAGS) /dMOTION_WALL /nm=mpwall /fo=$@
mploop.obj : movphys.c
    $(CC) movphys.c $(CFLAGS) /dMOTION_LOOP /nm=mploop /fo=$@
mpfloor.obj : movphys.c
    $(CC) movphys.c $(CFLAGS) /dMOTION_FLOOR /nm=mpfloor /fo=$@
heldspr.obj : heldspr.c
    $(CC) heldspr.c $(CFLAGS) /nm=heldspr /fo=$@
heldproj.obj : heldspr.c
    $(CC) heldspr.c $(CFLAGS) /dHELD_PROJECT /nm=heldproj /fo=$@
helddx.obj : heldspr.c
    $(CC) heldspr.c $(CFLAGS) /dHELD_DELTA /nm=helddx /fo=$@
actshot.obj : actshot.c copybuf.h
    $(CC) actshot.c $(CFLAGS) /nm=actshot /fo=$@
apaim.obj : actshot.c copybuf.h
    $(CC) actshot.c $(CFLAGS) /dACTOR_AIM /nm=apaim /fo=$@
apfloor.obj : actshot.c copybuf.h
    $(CC) actshot.c $(CFLAGS) /dACTOR_ORIGIN /nm=apfloor /fo=$@
apcall.obj : actshot.c copybuf.h
    $(CC) actshot.c $(CFLAGS) /dACTOR_CALLS /nm=apcall /fo=$@
shotcall.obj : shotcall.asm
strstart.obj : strstart.asm
sm00.obj : shotdata.asm
    $(AS) -3r -dSM00 -fo=$@ shotdata.asm
sm01.obj : shotdata.asm
    $(AS) -3r -dSM01 -fo=$@ shotdata.asm
sm02.obj : shotdata.asm
    $(AS) -3r -dSM02 -fo=$@ shotdata.asm
sm03.obj : shotdata.asm
    $(AS) -3r -dSM03 -fo=$@ shotdata.asm
sm04.obj : shotdata.asm
    $(AS) -3r -dSM04 -fo=$@ shotdata.asm
sm05.obj : shotdata.asm
    $(AS) -3r -dSM05 -fo=$@ shotdata.asm
sm06.obj : shotdata.asm
    $(AS) -3r -dSM06 -fo=$@ shotdata.asm
sm07.obj : shotdata.asm
    $(AS) -3r -dSM07 -fo=$@ shotdata.asm
sm08.obj : shotdata.asm
    $(AS) -3r -dSM08 -fo=$@ shotdata.asm

missiles.exe : startseq.obj seqmove.obj playproj.obj ppstore.obj pporig.obj pptrace.obj &
              ppsector.obj ppaim.obj encexit.obj enclatch.obj actreset.obj encspawn.obj &
              encbyte.obj pathtarg.obj ptrace.obj preload.obj pcache.obj ptidx.obj &
              movphys.obj mpkick.obj mpfall.obj mpwall.obj mploop.obj mpfloor.obj &
              heldspr.obj heldproj.obj helddx.obj actshot.obj apaim.obj apfloor.obj &
              apcall.obj shotcall.obj sm00.obj sm01.obj sm02.obj sm03.obj &
              sm04.obj sm05.obj sm06.obj sm07.obj sm08.obj strstart.obj missiles.rsp
    $(LD) @missiles.rsp
!else
!ifdef MAPLINK
# Initial and destination loaders share map state, pan and interpolation.
mapload : mapload.exe .SYMBOLIC
boardset.obj : boardset.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h copybuf.h
    $(CC) boardset.c $(CFLAGS) /nm=boardset /fo=$@
bsslots.obj : boardset.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h copybuf.h
    $(CC) boardset.c $(CFLAGS) /dSETUP_SLOTS /nm=bsslots /fo=$@
bsdepth.obj : boardset.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h copybuf.h
    $(CC) boardset.c $(CFLAGS) /dSETUP_DEPTH /nm=bsdepth /fo=$@
bswalls.obj : boardset.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h copybuf.h
    $(CC) boardset.c $(CFLAGS) /dSETUP_WALLS /nm=bswalls /fo=$@
bscenter.obj : boardset.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h copybuf.h
    $(CC) boardset.c $(CFLAGS) /dSETUP_CENTER /nm=bscenter /fo=$@
bsmode.obj : boardset.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h copybuf.h
    $(CC) boardset.c $(CFLAGS) /dSETUP_MODE /nm=bsmode /fo=$@
bsheight.obj : boardset.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h copybuf.h
    $(CC) boardset.c $(CFLAGS) /dSETUP_HEIGHT /nm=bsheight /fo=$@
bsangle.obj : boardset.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h copybuf.h
    $(CC) boardset.c $(CFLAGS) /dSETUP_ANGLE /nm=bsangle /fo=$@
destload.obj : destload.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h
    $(CC) destload.c $(CFLAGS) /nm=destload /fo=$@
destavg.obj : destload.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h
    $(CC) destload.c $(CFLAGS) /dBOARD_CENTER /nm=destavg /fo=$@
destaxis.obj : destload.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h
    $(CC) destload.c $(CFLAGS) /dBOARD_PIVOT /nm=destaxis /fo=$@
destcopy.obj : destload.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h
    $(CC) destload.c $(CFLAGS) /dBOARD_PLAYERS /nm=destcopy /fo=$@
desttags.obj : destload.c boardmap.h bgeom.h bsprite.h syncin.h doorreg.h doorrec.h
    $(CC) destload.c $(CFLAGS) /dBOARD_TAGS /nm=desttags /fo=$@
panreg.obj : panreg.c
interp.obj : interp.c
maphost.obj : maphost.asm
strstart.obj : strstart.asm
bm00.obj : mapstate.asm
    $(AS) -3r -dBM00 -fo=$@ mapstate.asm
bm01.obj : mapstate.asm
    $(AS) -3r -dBM01 -fo=$@ mapstate.asm
bm02.obj : mapstate.asm
    $(AS) -3r -dBM02 -fo=$@ mapstate.asm
bm03.obj : mapstate.asm
    $(AS) -3r -dBM03 -fo=$@ mapstate.asm
bm04.obj : mapstate.asm
    $(AS) -3r -dBM04 -fo=$@ mapstate.asm
bm05.obj : mapstate.asm
    $(AS) -3r -dBM05 -fo=$@ mapstate.asm
bm06.obj : mapstate.asm
    $(AS) -3r -dBM06 -fo=$@ mapstate.asm
bm07.obj : mapstate.asm
    $(AS) -3r -dBM07 -fo=$@ mapstate.asm
bm08.obj : mapstate.asm
    $(AS) -3r -dBM08 -fo=$@ mapstate.asm
bm09.obj : mapstate.asm
    $(AS) -3r -dBM09 -fo=$@ mapstate.asm
bm10.obj : mapstate.asm
    $(AS) -3r -dBM10 -fo=$@ mapstate.asm

mapload.exe : boardset.obj bsslots.obj bsdepth.obj bswalls.obj bscenter.obj bsmode.obj &
              bsheight.obj bsangle.obj destload.obj destavg.obj destaxis.obj destcopy.obj &
              desttags.obj panreg.obj interp.obj maphost.obj bm00.obj bm01.obj &
              bm02.obj bm03.obj bm04.obj bm05.obj bm06.obj bm07.obj &
              bm08.obj bm09.obj bm10.obj strstart.obj mapload.rsp
    $(LD) @mapload.rsp
!else
!ifdef ACTLINK
# Each profile is compiled in multiple contexts. Distinct module names
# let the map identify the owner of every selected interval.
actors : actors.exe .SYMBOLIC
ACTORFLAGS = /4r /s /bt=dos
actdisp.obj : actdisp.c bsprite.h boardids.h boardini.h
    $(CC) actdisp.c $(ACTORFLAGS) /fo=$@
actcomm.obj : actcomm.c bsprite.h bgeom.h boardids.h boardini.h
    $(CC) actcomm.c $(ACTORFLAGS) /fo=$@
act1m1.obj : act1m1.c
    $(CC) act1m1.c $(CFLAGS) /nm=act1m1 /fo=$@
act1turn.obj : act1m1.c
    $(CC) act1m1.c $(CFLAGS) /dPROFILE_TURN /nm=act1turn /fo=$@
act1time.obj : act1m1.c
    $(CC) act1m1.c $(CFLAGS) /dPROFILE_TIMING /nm=act1time /fo=$@
act1tile.obj : act1m1.c
    $(CC) act1m1.c $(CFLAGS) /dPROFILE_TILES /nm=act1tile /fo=$@
act1strf.obj : act1m1.c
    $(CC) act1m1.c $(CFLAGS) /dPROFILE_STRAFE /nm=act1strf /fo=$@
act1sid.obj : act1sid.c
    $(CC) act1sid.c /4r /s /orl /bt=dos /nm=act1sid /fo=$@
act1m2.obj : act1m2.c
    $(CC) act1m2.c $(CFLAGS) /nm=act1m2 /fo=$@
act1step.obj : act1m2.c
    $(CC) act1m2.c $(CFLAGS) /dPROFILE_STEP /nm=act1step /fo=$@
act1aim.obj : act1m2.c
    $(CC) act1m2.c $(CFLAGS) /dPROFILE_SAMPLE /nm=act1aim /fo=$@
act2m1.obj : act2m1.c
    $(CC) act2m1.c $(CFLAGS) /nm=act2m1 /fo=$@
act2side.obj : act2m1.c
    $(CC) act2m1.c $(CFLAGS) /dPROFILE_SIDE /nm=act2side /fo=$@
act2clk.obj : act2m1.c
    $(CC) act2m1.c $(CFLAGS) /dPROFILE_CLOCK /nm=act2clk /fo=$@
act2walk.obj : act2m1.c
    $(CC) act2m1.c /4r /s /orl /bt=dos /dPROFILE_WALK /nm=act2walk /fo=$@
act2ang.obj : act2m1.c
    $(CC) act2m1.c $(CFLAGS) /dPROFILE_ANGLE /nm=act2ang /fo=$@
act2m2.obj : act2m2.c
    $(CC) act2m2.c $(CFLAGS) /nm=act2m2 /fo=$@
act2aim.obj : act2m2.c
    $(CC) act2m2.c $(CFLAGS) /dPROFILE_SAMPLE /nm=act2aim /fo=$@
act2z.obj : act2m2.c
    $(CC) act2m2.c $(CFLAGS) /dPROFILE_HEIGHT /nm=act2z /fo=$@
PATROL = $(CC) patrol.c $(CFLAGS) /dPATROL_105
ptrl23.obj : patrol.c
    $(PATROL) /dPROFILE=2 /dMODE=3 /nm=ptrl23 /fo=$@
ptrl24.obj : patrol.c
    $(PATROL) /dPROFILE=2 /dMODE=4 /nm=ptrl24 /fo=$@
ptrl25.obj : patrol.c
    $(PATROL) /dPROFILE=2 /dMODE=5 /nm=ptrl25 /fo=$@
ptrl15.obj : patrol.c
    $(PATROL) /dPROFILE=1 /dMODE=5 /nm=ptrl15 /fo=$@
ptrl14.obj : patrol.c
    $(PATROL) /dPROFILE=1 /dMODE=4 /nm=ptrl14 /fo=$@
ptrl13.obj : patrol.c
    $(PATROL) /dPROFILE=1 /dMODE=3 /nm=ptrl13 /fo=$@
ptrl16.obj : patrol.c
    $(PATROL) /dPROFILE=1 /dMODE=6 /nm=ptrl16 /fo=$@
actmove.obj : actmove.c
intabs.obj : intabs.c
labs.obj : labs.c
    $(CC) labs.c $(RT3FLAGS) /nm=labs /fo=$@
acthost.obj : acthost.asm
actworld.obj : actworld.asm

actors.exe : actdisp.obj actcomm.obj act1m1.obj act1turn.obj act1time.obj act1tile.obj &
             act1strf.obj act1sid.obj act1m2.obj act1step.obj act1aim.obj act2m1.obj &
             act2side.obj act2clk.obj act2walk.obj act2ang.obj act2m2.obj act2aim.obj &
             act2z.obj ptrl23.obj ptrl24.obj ptrl25.obj ptrl15.obj ptrl14.obj &
             ptrl13.obj ptrl16.obj actmove.obj randcrt.obj ksqrt.obj getangle.obj &
             intabs.obj labs.obj acthost.obj actworld.obj strstart.obj actors.rsp
    $(LD) @actors.rsp
getangle.obj : getangle.c
strstart.obj : strstart.asm
ksqrt.obj : ksqrt.c
randcrt.obj : randcrt.c
    $(CC) randcrt.c $(RT3FLAGS) /nm=rand /fo=$@
!else
all : direct archive replay .SYMBOLIC

direct : direct\trial.exe .SYMBOLIC

archive : archive\trial.exe .SYMBOLIC

replay : replay\trial.exe .SYMBOLIC

game : $(GAME) .SYMBOLIC

engine : engine.lib .SYMBOLIC

# Compile the shared-return trial independently of the three link targets.
native : native.lib .SYMBOLIC

# First consecutive source modules after the CODE trap. WLIB prepends
# modules, so the response list runs in reverse physical order.
gamecore : gamecore.lib .SYMBOLIC

startgrp.obj : startgrp.c maincln.c fatemain.c
    $(CC) startgrp.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

levrest.obj : levrest.c levmods.h
levsave.obj : levsave.c levmods.h
proxupd.obj : proxupd.c
    $(CC) proxupd.c /3r /s /or /bt=dos /fo=$@

sprseq.obj : sprseq.c
    $(CC) sprseq.c /3r /s /or /bt=dos /fo=$@

plyrdist.obj : plyrdist.c
statpan.obj : statpan.c
statadj.obj : statadj.c
peffspn.obj : peffspn.c
    $(CC) peffspn.c /3r /s /or /oa /bt=dos /fo=$@

melee.obj : melee.c
blast.obj : blast.c
    $(CC) blast.c $(CFLAGS) /fpi87 /fo=$@

sprmake.obj : sprmake.c event.c reclook.c lookup.c type.c spawn.c copybuf.h sprtmpl.h bsprite.h
    $(CC) sprmake.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@
sprdefs.obj : sprdefs.c sprtmpl.h

gamecore.lib : startgrp.obj levrest.obj levsave.obj proxupd.obj sprseq.obj &
               plyrdist.obj statpan.obj statadj.obj peffspn.obj melee.obj &
               blast.obj sprmake.obj gamecore.lst
    $(AR) gamecore.lib /n /b @gamecore.lst

# Pass the whole archive to WLINK. The entry point is the game's main.
startup : startup.exe .SYMBOLIC

ksqrt.obj : ksqrt.c
# Keep the link-only callbacks distinct so a misdirected call is detectable.
gchost.obj : gchost.c
    $(CC) gchost.c /4r /s /od /bt=dos $(HOSTMODE) /fo=$@

# Shared by the startup and subsystem links. WCC386 10.5 builds
# these small-model CRT members with either version of WLINK.
RTFLAGS = $(STRINGFLAGS) /or /zp1

d_getvec.obj : d_getvec.c
    $(CC105) d_getvec.c $(RTFLAGS) /nm=d_getvec /fo=$@
chk8087.obj : chk8087.c
    $(CC105) chk8087.c $(RTFLAGS) /nm=chk8087 /fo=$@
initargv.obj : initargv.c
    $(CC105) initargv.c $(RTFLAGS) /ola /nm=initargv /fo=$@
setenvp.obj : setenvp.c
    $(CC105) setenvp.c $(RTFLAGS) /ola /nm=setenvp /fo=$@
fprtf.obj : fprtf.c rtstream.h
    $(CC105) fprtf.c $(RTFLAGS) /nm=fprtf /fo=$@
noefgfmt.obj : noefgfmt.c
    $(CC105) noefgfmt.c $(RTFLAGS) /nm=noefgfmt /fo=$@
xmsg.obj : xmsg.c
    $(CC105) xmsg.c $(RTFLAGS) /nm=xmsg /fo=$@
grownear.obj : grownear.c rtbreak.h
    $(CC105) grownear.c $(RTFLAGS) /nm=grownear /ol /fo=$@
sbrk386.obj : sbrk386.c rtbreak.h
    $(CC105) sbrk386.c $(RTFLAGS) /nm=sbrk386 /ol /fo=$@
fmtsp.obj : fmtsp.c rtput.h
    $(CC105) fmtsp.c $(RT3FLAGS) /nm=sprintf /fo=$@
prtf.obj : prtf.c
    $(CC105) prtf.c $(RT3FLAGS) /nm=prtf /fo=$@

# WASM preserves the CRT data-in-code boundaries used by WLINK 10.0.
!ifndef CRT100
ENTRYFLAGS = -dCRT105
!endif
cstrt386.obj : cstrt386.asm crtentry.inc
    $(AS) -3r $(ENTRYFLAGS) -fo=$@ cstrt386.asm

rtentry.lib : cstrt386.obj
    $(AR) $@ /n /b -+cstrt386.obj

# Keep DOS WMAKE from parsing unrelated rules for the startup link.
!ifdef RTPROC
# DOS child process, path and environment support. The stack probe is
# enabled throughout spvpe and only for the final entry of spve.
cenvarg.obj : cenvarg.c
    $(CC105) cenvarg.c $(RT3FLAGS) /nm=cenvarg /os /or /fo=$@

spl.obj : spl.c
    $(CC105) spl.c $(RT3FLAGS) /nm=spl /or /fo=$@

splp.obj : splp.c
    $(CC105) splp.c $(RT3FLAGS) /nm=splp /fo=$@

spve.obj : spve.c
    $(CC105) spve.c $(RT3FLAGS) /nm=spve /os /fo=$@

spvp.obj : spvp.c
    $(CC105) spvp.c $(RT3FLAGS) /nm=spvp /fo=$@

spvpe.obj : spvpe.c
    $(CC105) spvpe.c /3r /ms /r /fpc /zl /zld /bt=dos /zp1 /nm=spvpe /os /fo=$@

system.obj : system.c
    $(CC105) system.c $(STRINGFLAGS) /zp1 /nm=system /fo=$@

makepath.obj : makepath.c
    $(CC105) makepath.c $(RT3FLAGS) /nm=makepath /fo=$@

split2.obj : split2.c
    $(CC105) split2.c $(RT3FLAGS) /nm=split2 /fo=$@

enterdb.obj : enterdb.c
    $(CC105) enterdb.c $(STRINGFLAGS) /zp1 /or /nm=enterdb /fo=$@

save8087.obj : save8087.c
    $(CC105) save8087.c $(RT3FLAGS) /nm=save8087 /fo=$@

getenv.obj : getenv.c
    $(CC105) getenv.c $(RT3FLAGS) /nm=getenv /fo=$@

rtproc.lib : cenvarg.obj spl.obj splp.obj spve.obj spvp.obj spvpe.obj &
             system.obj makepath.obj split2.obj enterdb.obj save8087.obj getenv.obj rtproc.lst
    $(AR) $@ /n /b @rtproc.lst

!include rtstate.mak
!include rtfile.mak

# Preserve private entries and packed FILE offsets in the CRT members.
LIFEFLAGS = $(STRINGFLAGS) /zp1 /dFATE_CRT_MEMBER
cmain386.obj : cmain386.c
    $(CC105) cmain386.c $(LIFEFLAGS) /nm=cmain386 /fo=$@
exit.obj : exit.c
    $(CC105) exit.c $(LIFEFLAGS) /nm=exit /fo=$@
initfile.obj : initfile.c rtstream.h
    $(CC105) initfile.c $(LIFEFLAGS) /nm=initfile /fo=$@
ioexit.obj : ioexit.c rtstream.h
    $(CC105) ioexit.c $(LIFEFLAGS) /nm=ioexit /fo=$@

# The explicit DS prefix belongs to the instruction. Keep it in the same
# LEDATA record as the surrounding CODE.
spawn386.obj : spawn386.asm execbody.inc
    $(AS) -3r -c -fo=$@ spawn386.asm

rtlife.lib : cmain386.obj exit.obj spawn386.obj initfile.obj ioexit.obj rtlife.lst
    $(AR) $@ /n /b @rtlife.lst

inirt386.obj : inirt386.asm rtseg.inc
    $(AS) -3r -fo=$@ inirt386.asm

find386.obj : find386.asm
    $(AS) -3r -fo=$@ find386.asm

memalloc.obj : memalloc.asm memalloc.inc
    $(AS) -3r -fo=$@ memalloc.asm

rtbase.lib : inirt386.obj find386.obj memalloc.obj rtbase.lst
    $(AR) $@ /n /b @rtbase.lst

rtsvc.lib : chk8087.obj initargv.obj setenvp.obj fprtf.obj noefgfmt.obj xmsg.obj &
            grownear.obj sbrk386.obj fmtsp.obj prtf.obj rtsvc.lst
    $(AR) $@ /n /b @rtsvc.lst

startup.exe : gamecore.lib ksqrt.obj sprdefs.obj gchost.obj rtproc.lib rtbase.lib &
              rtstate.lib rtlife.lib rtsvc.lib rtentry.lib rtfile.lib $(CATDEP) &
              startup.rsp rtlink.rsp
    $(LD) @startup.rsp name control\startup.exe option map=control\startup.map
    $(LD) @startup.rsp name startup.exe option map=startup.map @rtlink.rsp $(CATCRT)

!else
startup.exe : .SYMBOLIC
    wmake startup.exe RTPROC=1 CC105=$(CC105)

# DOS WMAKE runs out of rule space if the board scripts, streams and
# GRAPH providers are all visible. Parse only the requested subsystem.
!ifndef SCRLINK
!ifndef GRAPH100
!ifdef DOORLINK
# The puzzle and sector functions each have two exact compiler contexts.
sectors : sectors.exe .SYMBOLIC
puzact.obj : sectpuz.c bgeom.h bsprite.h trigger.h
    $(CC) sectpuz.c $(CFLAGS) /dPUZZLE_ACTIVATION_CONTEXT=1 /nm=puzact /fo=$@
sectpuz.obj : sectpuz.c bgeom.h bsprite.h trigger.h
actsect.obj : actsect.c bgeom.h doorreg.h doorrec.h
actframe.obj : actsect.c bgeom.h doorreg.h doorrec.h
    $(CC) actsect.c $(CFLAGS) /dACTIVATION_FRAME /nm=actframe /fo=$@
neighz.obj : neighz.c bgeom.h
labs.obj : labs.c
    $(CC) labs.c $(RT3FLAGS) /nm=labs /fo=$@
doorhost.obj : doorhost.asm
doorwrld.obj : doorwrld.asm

sectors.exe : puzact.obj sectpuz.obj actsect.obj actframe.obj anim.obj interp.obj &
              neighz.obj krand.obj labs.obj doorhost.obj doorwrld.obj strstart.obj sectors.rsp
    $(LD) @sectors.rsp
!endif

!ifdef PLAYLINK
# Call the three player continuations with a common frame. As with the
# numeric trial, the DOS entry exits without invoking the test code.
players : players.exe motion.exe .SYMBOLIC

pmotion.obj : pmotion.c plgeom.h
pturn.obj : pturn.c
walkhost.obj : walkhost.asm

motion.exe : walkhost.obj pmotion.obj pturn.obj strstart.obj motion.rsp
    $(LD) @motion.rsp

pvpose.obj : pvpose.c plgeom.h
    $(CC) pvpose.c /3r /s /or /bt=dos /fo=$@
pactiv.obj : pactiv.c plgeom.h
    $(CC) pactiv.c /3r /s /or /bt=dos /fo=$@
pweap.obj : pweap.c
labs.obj : labs.c
    $(CC) labs.c $(RT3FLAGS) /nm=labs /fo=$@
plframe.obj : plframe.asm
plworld.obj : plworld.asm

players.exe : pvpose.obj pactiv.obj pweap.obj krand.obj labs.obj plframe.obj plworld.obj strstart.obj players.rsp
    $(LD) @players.rsp
!endif

paths : paths.exe routes.exe .SYMBOLIC

# Keep each board entry intact without coalescing common instruction tails.
brdpath.obj : brdpath.c navdata.h navtypes.h
    $(CC) brdpath.c /4r /s /zm /bt=dos /fo=$@

navdata.obj : navdata.c navdata.h

pathhost.obj : pathhost.c navtypes.h
    $(CC) pathhost.c $(HOSTFLAGS) /fo=$@

paths.lib : brdpath.obj navdata.obj
    $(AR) paths.lib /n /b +navdata.obj +brdpath.obj

paths.exe : pathhost.obj paths.lib paths.rsp
    $(LD) @paths.rsp

# Link the actual dispatcher against the same 25 providers as the control.
routesec.obj : routesec.c routes.h bsprite.h navtypes.h

rtehost.obj : rtehost.c routes.h bsprite.h navtypes.h
    $(CC) rtehost.c $(HOSTFLAGS) /fo=$@

routes.exe : rtehost.obj routesec.obj paths.lib routes.rsp
    $(LD) @routes.rsp

defaults : defaults.exe .SYMBOLIC

actinit.obj : actinit.c boardini.h
initseq.obj : initseq.c objseq.h
sprpos.obj : sprpos.c bsprite.h
dragpt.obj : dragpt.c lastwall.c bgeom.h
rotpair.obj : rotpair.c clipline.c rotpoint.c dmul14.h

crushers.obj : crushers.c crush.h
flatsp.obj : flatsp.c crush.h
crushvw.obj : crushvw.c
animstep.obj : animstep.c
anim.obj : anim.c
prestep.obj : prestep.c

inithost.obj : inithost.c boardini.h objseq.h crush.h
    $(CC) inithost.c $(HOSTFLAGS) /fo=$@

defaults.lib : actinit.obj initseq.obj crushers.obj flatsp.obj crushvw.obj &
               animstep.obj anim.obj prestep.obj defaults.lst
    $(AR) defaults.lib /n /b @defaults.lst

defaults.exe : defaults.lib interp.obj statadj.obj inithost.obj defaults.rsp
    $(LD) @defaults.rsp

# Self-contained string and memory routines. Keep the CODE order in strings.rsp.
strings : strings.exe .SYMBOLIC

rtstrcpy.obj : rtstrcpy.c
    $(CC) rtstrcpy.c $(STRINGFLAGS) /or /nm=strcpy /fo=$@
rtstrlen.obj : rtstrlen.c
    $(CC) rtstrlen.c $(STRINGFLAGS) /or /os /nm=strlen /fo=$@
rtatoi.obj : rtatoi.c rtctype.h
    $(CC) rtatoi.c $(STRINGFLAGS) /os /nm=atoi /fo=$@
rtitoa.obj : rtitoa.c rtdigits.h
    $(CC) rtitoa.c $(STRINGFLAGS) /or /nm=itoa /fo=$@
rtmemmv.obj : rtmemmv.c
    $(CC) rtmemmv.c $(STRINGFLAGS) /or /nm=memmove /fo=$@
rtstric.obj : rtstric.c
    $(CC) rtstric.c $(STRINGFLAGS) /or /nm=stricmp /fo=$@
rtfill.obj : rtfill.asm rtfill.inc
strstart.obj : strstart.asm
rtstrupr.obj : rtstrupr.c
    $(CC) rtstrupr.c $(STRINGFLAGS) /or /nm=strupr /fo=$@
!ifdef CC95
CATOBJ = cat95.obj
CATLINK = file cat95.obj
cat95.obj : cat95.c
    $(CC95) cat95.c $(STRINGFLAGS) /or /nm=strcat /fo=$@
strfind.obj : strfind.c
    $(CC95) strfind.c $(STRINGFLAGS) /or /nm=strstr /dFATE_WATCOM95 /fo=$@
!else
strfind.obj : strfind.c
    $(CC) strfind.c $(STRINGFLAGS) /or /nm=strstr /fo=$@
!endif
rttok.obj : rttok.c
    $(CC) rttok.c $(STRINGFLAGS) /or /ol /nm=strtok /fo=$@
# /ot keeps the instructions but changes both alignments to paragraph.
# /or alone reproduces the byte-aligned CODE in the historical library.
rtmemcpy.obj : rtmemcpy.c
    $(CC) rtmemcpy.c $(STRINGFLAGS) /or /nm=memcpy /fo=$@
rtfmemcp.obj : rtfmemcp.c
    $(CC) rtfmemcp.c $(STRINGFLAGS) /or /nm=fmemcpy /fo=$@
rtncpy.obj : rtncpy.c
    $(CC) rtncpy.c $(STRINGFLAGS) /or /nm=strncpy /fo=$@
rtncmp.obj : rtncmp.c
    $(CC) rtncmp.c $(STRINGFLAGS) /or /nm=strncmp /fo=$@
rtctype.obj : rtctype.c rtctype.h
    $(CC) rtctype.c $(STRINGFLAGS) /or /nm=istable /fo=$@
delimmap.obj : delimmap.c
    $(CC) delimmap.c $(STRINGFLAGS) /or /nm=bits /fo=$@
rtltoa.obj : rtltoa.c rtdigits.h
    $(CC) rtltoa.c $(STRINGFLAGS) /or /nm=ltoa /fo=$@
rtnicmp.obj : rtnicmp.c
    $(CC) rtnicmp.c $(STRINGFLAGS) /or /nm=strnicmp /fo=$@
rtstrchr.obj : rtstrchr.c
    $(CC) rtstrchr.c $(STRINGFLAGS) /or /nm=strchr /fo=$@
strings.exe : $(CATOBJ) rtstrcpy.obj rtstrlen.obj rtmemst.obj rtatoi.obj rtitoa.obj rtmemmv.obj &
              rtstric.obj asciiup.obj rtfill.obj rtstrupr.obj strfind.obj rttok.obj &
              rtfmove.obj rtmemcpy.obj rtfmemcp.obj rtncpy.obj rtncmp.obj rtctype.obj &
              delimmap.obj rtltoa.obj rtnicmp.obj rtstrchr.obj strstart.obj strings.rsp
    $(LD) $(CATLINK) @strings.rsp

# The signed conversion has a short branch into the unsigned entry.
# Keep both objects adjacent in numeric.rsp and check that transfer after linking.
numeric : numeric.exe .SYMBOLIC
rtdiv.obj : rtdiv.c
    $(CC) rtdiv.c $(STREAMFLAGS) /fo=$@
fltint.obj : fltint.c
    $(CC) fltint.c /4r /s /bt=dos /fo=$@
flttrunc.obj : flttrunc.c
u32float.obj : u32float.c
i32float.obj : i32float.c
fltwiden.obj : fltwiden.c
fltedge.obj : fltedge.c
numeric.exe : rtdiv.obj fltint.obj flttrunc.obj u32float.obj i32float.obj fltwiden.obj fltedge.obj strstart.obj numeric.rsp
    $(LD) @numeric.rsp

# Stream services stay in demo order, including adjacent helper entries.
streams : streams.exe .SYMBOLIC

openflag.obj : openflag.c
rtdoopen.obj : rtdoopen.c rtstream.h
rtclose.obj : rtclose.c rtstream.h
rtfread.obj : rtfread.c rtstream.h
    $(CC) rtfread.c $(STREAMFLAGS) /fo=$@
rtfclose.obj : rtfclose.c rtstream.h
rttmp.obj : rttmp.c
rtdocls.obj : rtdocls.c rtstream.h
rtfwrite.obj : rtfwrite.c rtstream.h
    $(CC) rtfwrite.c $(STREAMFLAGS) /fo=$@
nearmal.obj : nearmal.c heapreg.h
    $(CC) nearmal.c $(STREAMFLAGS) /fo=$@
rtmemst.obj : rtmemst.c
    $(CC) rtmemst.c $(STREAMFLAGS) /ot /fo=$@
dosfree.obj : dosfree.c heapreg.h
    $(CC) dosfree.c $(STREAMFLAGS) /ol /fo=$@
heapvars.obj : heapvars.c heapreg.h
rtopen.obj : rtopen.c dosmode.h
    $(CC) rtopen.c $(STREAMFLAGS) /fo=$@
rtlseek.obj : rtlseek.c
    $(CC) rtlseek.c /4r /s /bt=dos /fo=$@
rtread.obj : rtread.c dosmode.h
    $(CC) rtread.c $(STREAMFLAGS) /fo=$@
clthunk.obj : clthunk.c
rtwrite.obj : rtwrite.c dosmode.h
!ifdef CC95
    $(CC95) rtwrite.c $(STRINGFLAGS) /or /nm=write /dFATE_WATCOM95 /fo=$@
!else
    $(CC) rtwrite.c $(STREAMFLAGS) /fo=$@
!endif
rtstack.obj : rtstack.c
    $(CC) rtstack.c $(RT3FLAGS) /nm=stack386 /fo=$@
asciiup.obj : asciiup.c
stdwrap.obj : stdwrap.c rtstream.h
asciilow.obj : asciilow.c
errno.obj : errno.c
alstream.obj : alstream.c rtstream.h
rtrecycl.obj : rtrecycl.c rtstream.h
rtfseek.obj : rtfseek.c bufseek.c rtstream.h
    $(CC) rtfseek.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@
strmbuf.obj : strmbuf.c rtstream.h
rtfgetc.obj : rtfgetc.c rtfillb.c rtstream.h
    $(CC) rtfgetc.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@
pspsel.obj : pspsel.c
    $(CC) pspsel.c $(RT3FLAGS) /nm=gtpid /fo=$@
rtflush.obj : rtflush.c rtstream.h
rtfputc.obj : rtfputc.c rtstream.h
doserrno.obj : doserrno.c
erraddr.obj : erraddr.c
    $(CC) erraddr.c $(RT3FLAGS) /nm=errno /fo=$@
rttell.obj : rttell.c
dwrite.obj : dwrite.c
    $(CC) dwrite.c $(STREAMFLAGS) /fo=$@
iohost.obj : iohost.c rtstream.h
    $(CC) iohost.c $(HOSTFLAGS) /fo=$@
errvals.obj : errvals.c

rtgetch.obj : rtgetch.c doskey.h
rtflen.obj : rtflen.c
rawread.obj : rawread.c
    $(CC) rawread.c $(STREAMFLAGS) /fo=$@
cldesc.obj : cldesc.c dosmode.h
remove.obj : remove.c
    $(CC) remove.c $(RT3FLAGS) /nm=remove /fo=$@
isatty.obj : isatty.c
iomode.obj : iomode.c dosmode.h
conread.obj : conread.c doskey.h
dosunlnk.obj : dosunlnk.c
dosdesc.obj : dosdesc.c dosmode.h
    $(CC) dosdesc.c /4r /s /or /os /bt=dos /fo=$@

segread.obj : segread.c dpmiregs.h
dosint.obj : dosint.c dpmiregs.h
dosacc.obj : dosacc.c
dosframe.obj : dosframe.asm dosframe.inc
dosio.obj : dosio.asm dosio.inc
dossstat.obj : dossstat.c

streams.exe : openflag.obj rtdoopen.obj rtclose.obj rtfread.obj rtfclose.obj rttmp.obj rtdocls.obj rtfwrite.obj &
              nearmal.obj rtmemst.obj rtopen.obj rtlseek.obj rtread.obj dosfree.obj clthunk.obj rtwrite.obj &
              asciiup.obj rtfill.obj stdwrap.obj rtgetch.obj segread.obj dosint.obj rtfmove.obj dosacc.obj rtflen.obj &
              asciilow.obj errno.obj alstream.obj rtrecycl.obj rtfseek.obj strmbuf.obj rawread.obj rtfgetc.obj &
              pspsel.obj rtflush.obj cldesc.obj remove.obj rtfputc.obj isatty.obj doserrno.obj iomode.obj rtstack.obj &
              dosframe.obj erraddr.obj rttell.obj conread.obj dwrite.obj dosunlnk.obj dosio.obj dossstat.obj &
              iohost.obj errvals.obj dosdesc.obj heapvars.obj streams.rsp write.rsp
    $(LD) @write.rsp @streams.rsp

!endif
!endif

# Small model keeps the caller's selectors. Loop optimization uses the
# ascending word-copy path and backward byte loop in the same function.
rtfmove.obj : rtfmove.c
    $(CC) rtfmove.c /4r /s /or /ol /ms /r /fpc /zl /zld /nm=fmemmove /bt=dos /fo=$@

# Level hooks have distinct entry points even when they share a body.
scripts : scripts.exe .SYMBOLIC

!ifdef SCRLINK
lvlstub.obj : lvlstub.c
    $(CC) lvlstub.c $(CFLAGS) /zm /fo=$@
boards.obj : boards.c board5.c board7.c bsprite.h bgeom.h boardids.h boardini.h
    $(CC) boards.c $(CFLAGS) /zm /dFATE_DOS_SHORT_NAMES /fo=$@
brdsp.obj : brdsp.c boardids.h boardini.h
boardact.obj : boardact.c gamerr.c boardids.h boardini.h bgeom.h bsprite.h acttempl.h copybuf.h objseq.h
    $(CC) boardact.c /4r /s /or /bt=dos /dFATE_DOS_SHORT_NAMES /fo=$@
numboard.obj : numboard.c boardids.h boardini.h bgeom.h bsprite.h
adjpstat.obj : adjpstat.c bsprite.h
prjhit.obj : prjhit.c projup.c bsprite.h bgeom.h boardids.h boardini.h
    $(CC) prjhit.c /3r /s /or /bt=dos /dFATE_DOS_SHORT_NAMES /fo=$@
floupd.obj : floupd.c floatnew.c bsprite.h bgeom.h
    $(CC) floupd.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@
telterm.obj : telterm.c terminal.h
savboard.obj : savboard.c disboard.c bsprite.h boardids.h boardini.h
    $(CC) savboard.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@
gamup.obj : gamup.c bsprite.h bgeom.h boardids.h boardini.h doorreg.h doorrec.h
# These two adjacent functions use the Watcom 486 register convention
# without /or. Both access the same actor, tile and sprite records.
ACTORFLAGS = /4r /s /bt=dos
actdisp.obj : actdisp.c bsprite.h boardids.h boardini.h
    $(CC) actdisp.c $(ACTORFLAGS) /fo=$@
actcomm.obj : actcomm.c bsprite.h bgeom.h boardids.h boardini.h
    $(CC) actcomm.c $(ACTORFLAGS) /fo=$@
# Both profiles use the same source. Keep the seven patrols and movement
# in demo order, with the destination modes between the waypoint modes.
PATROL = $(CC) patrol.c $(CFLAGS) /dPATROL_105
ptrl23.obj : patrol.c
    $(PATROL) /dPROFILE=2 /dMODE=3 /fo=$@
ptrl24.obj : patrol.c
    $(PATROL) /dPROFILE=2 /dMODE=4 /fo=$@
ptrl25.obj : patrol.c
    $(PATROL) /dPROFILE=2 /dMODE=5 /fo=$@
ptrl15.obj : patrol.c
    $(PATROL) /dPROFILE=1 /dMODE=5 /fo=$@
ptrl14.obj : patrol.c
    $(PATROL) /dPROFILE=1 /dMODE=4 /fo=$@
ptrl13.obj : patrol.c
    $(PATROL) /dPROFILE=1 /dMODE=3 /fo=$@
ptrl16.obj : patrol.c
    $(PATROL) /dPROFILE=1 /dMODE=6 /fo=$@
actmove.obj : actmove.c
intabs.obj : intabs.c
panreg.obj : panreg.c
advance.obj : advance.c seqctx.h bsprite.h bgeom.h objseq.h
termdata.obj : termdata.c terminal.h
modtext.obj : modtext.c levmods.h
seqtexts.obj : seqtexts.c
chgtext.obj : chgtext.c
acttext.obj : acttext.c
loadtext.obj : loadtext.c
hlttext.obj : hlttext.c
scrhost.obj : scrhost.c boardids.h boardini.h bgeom.h bsprite.h objseq.h
    $(CC) scrhost.c $(HOSTFLAGS) /fo=$@

scripts.exe : lvlstub.obj boards.obj brdsp.obj boardact.obj numboard.obj adjpstat.obj &
              prjhit.obj floupd.obj telterm.obj savboard.obj gamup.obj actdisp.obj actcomm.obj &
              ptrl23.obj ptrl24.obj ptrl25.obj ptrl15.obj ptrl14.obj ptrl13.obj ptrl16.obj actmove.obj &
              panreg.obj advance.obj sprmake.obj sprdefs.obj &
              inside.obj updsect.obj krand.obj ksqrt.obj getangle.obj statadj.obj randcrt.obj intabs.obj &
              actstate.obj termdata.obj modtext.obj seqtexts.obj chgtext.obj acttext.obj &
              loadtext.obj hlttext.obj scrhost.obj scripts.rsp
    $(LD) @scripts.rsp
!else
scripts.exe : .SYMBOLIC
    wmake scripts.exe SCRLINK=1
!endif

# Board updates, input and slot transfers. Both directions use the same
# record declarations and the same storage for the initialized fields.
updates : updates.exe .SYMBOLIC

pickup.obj : pickup.c
wanim.obj : wanim.c animrow.h syncin.h
sprview.obj : sprview.c
tagcode.obj : tagcode.c
hitdisp.obj : hitdisp.c
gamekeys.obj : gamekeys.c netlead.c syncin.h kbdinst.c kbdrest.c kbdvect.h &
               kbdirq.c sectport.c bgeom.h
krand.obj : krand.c
animdefs.obj : animdefs.c
framedat.obj : framedat.c animrow.h
boardent.obj : boardent.c copybuf.h
playrec.obj : playrec.c syncin.h
    $(CC) playrec.c /3r /s /or /bt=dos /fo=$@
boardvp.obj : boardvp.c
spawnpos.obj : spawnpos.c
telepdst.obj : telepdst.c
telepspr.obj : telepspr.c bsprite.h copybuf.h
ripinit.obj : ripinit.c
ripflow.obj : ripflow.c
cfgdata.obj : cfgdata.c
frmtime.obj : frmtime.c
randcrt.obj : randcrt.c
    $(CC) randcrt.c $(RT3FLAGS) /nm=rand /fo=$@
sprlists.obj : sprlists.c initspr.c insert.c sprchang.c bsprite.h
krecip.obj : krecip.c
actstate.obj : actstate.c actstate.h acttempl.h
svtext.obj : svtext.c svtext.h
SVHEADERS = svfields.h trigger.h syncin.h boardini.h actstate.h acttempl.h bsprite.h sprtmpl.h doorreg.h doorrec.h
loadslot.obj : svgame.c svtext.h bgeom.h $(SVHEADERS)
    $(CC) svgame.c $(CFLAGS) /dLOAD_GAME /fo=$@
saveslot.obj : svgame.c svtext.h bgeom.h $(SVHEADERS)
    $(CC) svgame.c $(CFLAGS) /fo=$@
svhost.obj : svhost.c $(SVHEADERS)
    $(CC) svhost.c $(HOSTFLAGS) /fo=$@
sprret.obj : mirret.asm
    $(AS) -3r -dSPRITE_RETURN -fo=$@ mirret.asm
uphost.obj : uphost.c inithost.c boardini.h objseq.h crush.h syncin.h kbdvect.h
    $(CC) uphost.c $(HOSTFLAGS) /fo=$@

updates.lib : pickup.obj wanim.obj sprview.obj tagcode.obj hitdisp.obj updates.lst
    $(AR) updates.lib /n /b @updates.lst

d_setvec.obj : d_setvec.c
    $(CC105) d_setvec.c $(RTFLAGS) /nm=d_setvec /fo=$@

rtsrc.lib : d_getvec.obj d_setvec.obj fprtf.obj noefgfmt.obj xmsg.obj
    $(AR) $@ /n /b -+xmsg.obj -+noefgfmt.obj -+fprtf.obj -+d_setvec.obj -+d_getvec.obj

# Each consumer resolves its own startup entry through WLINK library search.

rtstart.lib : chk8087.obj initargv.obj setenvp.obj
    $(AR) $@ /n /b -+setenvp.obj -+initargv.obj -+chk8087.obj

updates.exe : updates.lib rtsrc.lib actinit.obj initseq.obj crushers.obj flatsp.obj crushvw.obj &
              inpsnap.obj boardent.obj playrec.obj boardvp.obj spawnpos.obj telepdst.obj telepspr.obj &
              ripinit.obj ripflow.obj animstep.obj anim.obj gamekeys.obj loadslot.obj saveslot.obj &
              prestep.obj frmtime.obj inside.obj updsect.obj randcrt.obj cfgdata.obj vidmsgs.obj &
              interp.obj statadj.obj clbox.obj krand.obj getangle.obj ksqrt.obj krecip.obj sprlists.obj &
              animdefs.obj framedat.obj actstate.obj svtext.obj sprdefs.obj svhost.obj uphost.obj sprret.obj updates.rsp
    $(LD) @updates.rsp

pcm : pcm.exe .SYMBOLIC

pcmpair : pcm.exe pcmsos.exe .SYMBOLIC

pcmsos.exe : pcmhost.obj sosw1cr.lib pcmsos.rsp
    $(LD) @pcmsos.rsp

pcminput.obj : pcminput.c mixstate.h
    $(CC) pcminput.c /3r /s /bt=dos /fo=$@

pcmaudio.obj : pcmaudio.c
    $(CC) pcmaudio.c /4r /s /bt=dos /fo=$@

pcmhost.obj : pcmhost.c
    $(CC) pcmhost.c $(HOSTFLAGS) /fo=$@

pcm.lib : pcminput.obj pcmaudio.obj
    $(AR) pcm.lib /n /b +pcmaudio.obj +pcminput.obj

pcm.exe : pcmhost.obj pcm.lib pcm.rsp
    $(LD) @pcm.rsp

# Consecutive interpolation, presentation, audio, configuration and video.
frontend : front.exe .SYMBOLIC
frontail : front.exe frontail.exe .SYMBOLIC

# GRAPH 10.5 imports _SetRows_ from its own setrowsr.
!ifdef GRAPH100
GRAPHDEP = rtgraph.lib rtdos.lib
GRAPHLIB = library rtdos.lib library rtgraph.lib

GRCOMMON = /s /ms /r /bt=dos /fpc /zp1 /zl /zld
GRAPHBASE = $(GRCOMMON) /nt=graph_text
GRAPHFLAGS = /3r $(GRAPHBASE)
GRCONV = /4r $(GRCOMMON) /nt=math_text /or

GRDOS = /4r $(GRAPHBASE) /ors

gstklowr.obj : gstklowr.c grstack.c
    $(CC105) gstklowr.c $(GRDOS) /nm=gstklowr /fo=$@

seginitr.obj : seginitr.c gfxdos.c
    $(CC105) seginitr.c $(GRDOS) /nm=seginitr /fo=$@

fast256r.obj : fast256r.c upal.c
    $(CC105) fast256r.c $(GRDOS) /nm=fast256r /fo=$@

rtdos.lib : gstklowr.obj seginitr.obj fast256r.obj rtdos.lst
    $(AR) $@ /n /b @rtdos.lst

svgainfo.obj : svgainfo.c
    $(CC105) svgainfo.c $(GRAPHFLAGS) /orls /nm=svgainfor /fo=$@
grsvga.obj : grsvga.c grdev.h grstate.h
    $(CC105) grsvga.c $(GRAPHFLAGS) /orls /nm=grsvgar /fo=$@
setmode.obj : setmode.c
    $(CC105) setmode.c $(GRAPHFLAGS) /ors /nm=setmoder /fo=$@
grcga.obj : grcga.c grdev.h grstate.h pixregs.h
    $(CC105) grcga.c /4r $(GRAPHBASE) /ors /nm=grcgar /fo=$@
setrows.obj : setrows.c
    $(CC105) setrows.c $(GRAPHFLAGS) /oars /nm=setrowsr /fo=$@
outtext.obj : outtext.c
    $(CC105) outtext.c $(GRAPHFLAGS) /ors /nm=outtextr /fo=$@

gclipwr.obj : gclipwr.c
    $(CC105) gclipwr.c $(GRAPHFLAGS) /orls /nm=l1liner /fo=$@

gspan.obj : gspan.c
    $(CC105) gspan.c $(GRAPHFLAGS) /orls /nm=l1fillr /fo=$@

gclrect.obj : gclrect.c
    $(CC105) gclrect.c $(GRAPHFLAGS) /ors /nm=l1clipr /fo=$@

txtchr.obj : txtchr.c
    $(CC105) txtchr.c $(GRAPHFLAGS) /orls /nm=putcharr /fo=$@

txtscrl.obj : txtscrl.c
!ifdef CC95
    $(CC95) txtscrl.c $(GRAPHFLAGS) /ors /nm=scrollwr /dFATE_WATCOM95 /fo=$@
!else
    $(CC105) txtscrl.c $(GRAPHFLAGS) /ors /nm=scrollwr /fo=$@
!endif

txtpos.obj : txtpos.c
    $(CC105) txtpos.c $(GRAPHFLAGS) /ors /nm=textposr /fo=$@

txtcolor.obj : txtcolor.c
    $(CC105) txtcolor.c $(GRAPHFLAGS) /ors /nm=textcolr /fo=$@

txtwind.obj : txtwind.c
    $(CC105) txtwind.c $(GRAPHFLAGS) /ors /nm=textwindr /fo=$@

txtclear.obj : txtclear.c
    $(CC105) txtclear.c $(GRAPHFLAGS) /ors /nm=clearscrr /fo=$@

txtcurs.obj : txtcurs.c
    $(CC105) txtcurs.c $(GRAPHFLAGS) /ors /nm=dispcursr /fo=$@

gkernel.obj : gkernel.c
    $(CC105) gkernel.c $(GRAPHFLAGS) /ors /nm=l0drwlinr /fo=$@

chsize.obj : chsize.c grstate.h
    $(CC105) chsize.c $(GRAPHFLAGS) /ors /nm=setchsizr /fo=$@

txorient.obj : txorient.c grstate.h
    $(CC105) txorient.c $(GRAPHFLAGS) /ors /nm=settxtorr /fo=$@

txpath.obj : txpath.c grstate.h
    $(CC105) txpath.c $(GRAPHFLAGS) /ors /nm=settxpthr /fo=$@

chspace.obj : chspace.c grstate.h
    $(CC105) chspace.c $(GRAPHFLAGS) /ors /nm=setchspcr /fo=$@

txalign.obj : txalign.c grstate.h
    $(CC105) txalign.c $(GRAPHFLAGS) /ors /nm=settxtalr /fo=$@

gfxcolor.obj : gfxcolor.c grstate.h
    $(CC105) gfxcolor.c $(GRAPHFLAGS) /ors /nm=colorr /fo=$@

bkgcolor.obj : bkgcolor.c grstate.h
    $(CC105) bkgcolor.c $(GRAPHFLAGS) /ors /nm=bkcolorr /fo=$@

gfxfill.obj : gfxfill.c
    $(CC105) gfxfill.c $(GRAPHFLAGS) /ors /nm=fillmaskr /fo=$@

oldpal.obj : oldpal.c
    $(CC105) oldpal.c $(GRAPHFLAGS) /ors /nm=cnvcolorr /fo=$@

drawact.obj : drawact.c
    $(CC105) drawact.c $(GRAPHFLAGS) /ors /nm=plotactnr /fo=$@

gfxblock.obj : gfxblock.c
    $(CC105) gfxblock.c $(GRAPHFLAGS) /ors /nm=l1blockr /fo=$@

gsetclip.obj : gsetclip.c grstate.h
    $(CC105) gsetclip.c $(GRAPHFLAGS) /ors /nm=clipr /fo=$@

gfxdev.obj : gfxdev.c grstate.h
    $(CC105) gfxdev.c $(GRAPHFLAGS) /ors /nm=devutilsr /fo=$@

vpbits.obj : vpbits.c grstate.h
    $(CC105) vpbits.c $(GRAPHFLAGS) /ors /nm=imagesizr /fo=$@

palrepl.obj : palrepl.c grstate.h
    $(CC105) palrepl.c $(GRAPHFLAGS) /ors /nm=remappalr /fo=$@

sysmtype.obj : sysmtype.c
    $(CC105) sysmtype.c $(GRAPHFLAGS) /ors /nm=sysmtyper /fo=$@

rtgraph.lib : svgainfo.obj grsvga.obj setrows.obj outtext.obj gclipwr.obj gspan.obj gclrect.obj txtchr.obj txtscrl.obj &
    txtpos.obj txtcolor.obj txtwind.obj txtclear.obj txtcurs.obj gkernel.obj &
    chsize.obj txorient.obj txpath.obj chspace.obj txalign.obj gfxcolor.obj bkgcolor.obj &
    gfxfill.obj oldpal.obj drawact.obj gfxblock.obj gsetclip.obj gfxdev.obj vpbits.obj palrepl.obj sysmtype.obj &
    grcga.obj setmode.obj rtgraph.lst
    $(AR) $@ /n /b @rtgraph.lst
!else
GRAPHDEP =
GRAPHLIB =
!endif

rtheap.lib : grownear.obj sbrk386.obj
    $(AR) $@ /n /b -+sbrk386.obj -+grownear.obj

printfmt.obj : printfmt.c rtput.h
    $(CC105) printfmt.c $(RT3FLAGS) /nm=vsprintf /fo=$@

rtprint.lib : fmtsp.obj printfmt.obj prtf.obj
    $(AR) $@ /n /b -+prtf.obj -+printfmt.obj -+fmtsp.obj

interp.obj : interp.c
intdraw.obj : intdraw.c
sttext.obj : sttext.c
viewbdf.obj : viewbdf.c
presgrp.obj : presgrp.c bsprite.h audatten.c audiocfg.c audiopan.c audshut.c &
             avol.c cfgabi.h sndstub.c dispres.c distime.c dosio.h &
             gametime.c audinit.c sndinit.c sndindex.c playsnd.c sndslot.h &
             sndstop.c updaudio.c
    $(CC) presgrp.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

dispatch.obj : dispatch.c
audset.obj : audset.c audflags.c audlevel.c
    $(CC) audset.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

cfgunit.obj : cfgunit.c cfgins.c cfgapnd.c cfgapval.c cfgabi.h cfgbool.c &
             cfgclose.c cfgkey.c cfgopen.c cfgread.c cfgrem.c cfgsect.c &
             cfgcopy.c dosio.h hexdigit.c hexparse.c cfgparse.c cfgline.c &
             cfgnumb.c cfgvalue.c
    $(CC) cfgunit.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

vidcfg.obj : vidcfg.c viddefs.h vidload.c vidset.c dosio.h
    $(CC) vidcfg.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

vidsetup.obj : vidsetup.c viddefs.h vidtext.c vidparse.c vidprmpt.c applyvid.c cmdhelp.c launch.c
    $(CC) vidsetup.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

setupdat.obj : setupdat.c viddefs.h
cdaudio.obj : cdaudio.c dosio.h dpmiregs.h
weapover.obj : weapover.c

fronthst.obj : fronthst.c palhost.c palfade.h sndslot.h bsprite.h
    $(CC) fronthst.c /4r /s /od /bt=dos $(HOSTMODE) /fo=$@

front.lib : interp.obj intdraw.obj sttext.obj viewbdf.obj presgrp.obj &
           dispatch.obj audset.obj cfgunit.obj presinp.obj palfade.obj &
           vidcfg.obj vidsetup.obj cdaudio.obj prestep.obj weapover.obj front.lst
    $(AR) front.lib /n /b @front.lst

FRONTDEPS = setupdat.obj front.lib animdefs.obj ksqrt.obj getangle.obj mouse.obj &
           vgapal.obj rtfmove.obj fronthst.obj rtstart.lib rtheap.lib rtprint.lib $(GRAPHDEP) frtunits.rsp

front.exe : $(FRONTDEPS) front.rsp
    $(LD) $(GRAPHLIB) @front.rsp

!ifdef GRAPH100
graster.obj : raster.asm
    tasm /ml /dGRAPH_RASTER raster.asm,graster.obj

rasdata.obj : rasdata.asm
    tasm /ml rasdata.asm

cgautils.obj : cgautils.asm cgapix.inc cgaspans.inc
    tasm /ml cgautils.asm

bit.obj : bit.asm bitops.inc bitblit.inc
    tasm /ml bit.asm

gfxbits.obj : gfxbits.c
    $(CC105) gfxbits.c /4r $(GRCOMMON) /nt=bitops_text /or /nm=gfxbits /zdf /fo=$@

bmpmasks.obj : bmpmasks.c
    $(CC105) bmpmasks.c /4r $(GRAPHBASE) /or /nm=bmpmasks /fo=$@

rtvideo.lib : hgcutils.obj egautils.obj vgautils.obj svgautil.obj rtvideo.lst
    $(AR) $@ /n /b @rtvideo.lst

rtbits.lib : cgautils.obj bit.obj gfxbits.obj bmpmasks.obj rtbits.lst
    $(AR) $@ /n /b @rtbits.lst

fdfs386.obj : fdfs386.asm fdfs386.inc
    $(AS) -3r -fo=$@ fdfs386.asm

grmath.obj : grmath.asm grmath.inc
    tasm /ml grmath.asm

fsi386.obj : fsi386.c fltint.c flttrunc.c
    $(CC105) fsi386.c $(GRCONV) /nm=fsi386 /fo=$@

ifs386.obj : ifs386.c u32float.c i32float.c
    $(CC105) ifs386.c $(GRCONV) /nm=ifs386 /fo=$@

fsfd386.obj : fsfd386.c fltwiden.c
    $(CC105) fsfd386.c $(GRCONV) /nm=fsfd386 /fo=$@

dummyr.obj : dummyr.c fltedge.c
    $(CC105) dummyr.c $(GRCONV) /nm=dummyr /fo=$@

rmath.lib : fdfs386.obj grmath.obj fsi386.obj ifs386.obj fsfd386.obj dummyr.obj rmath.lst
    $(AR) $@ /n /b @rmath.lst

# Load the software math providers on demand from the coordinate member.
# Eager linker aliases move DUMMYR's marker words ahead of GRAPH state.
windfunc.obj : windfunc.c grstate.h
    $(CC105) windfunc.c $(GRDOS) /nm=windfuncr /fo=$@

gcursor.obj : gcursor.c grstate.h
    $(CC105) gcursor.c $(GRDOS) /nm=cursorr /fo=$@

gfxconf.obj : gfxconf.c grstate.h
    $(CC105) gfxconf.c $(GRDOS) /nm=getconfr /fo=$@

vidmode.obj : vidmode.c grstate.h
    $(CC105) vidmode.c $(GRDOS) /nm=setvideor /fo=$@

grhgc.obj : grhgc.c grdev.h grstate.h pixregs.h
    $(CC105) grhgc.c $(GRDOS) /nm=grhgcr /fo=$@

grega.obj : grega.c grdev.h grstate.h
    $(CC105) grega.c $(GRDOS) /nm=gregar /fo=$@

grvga.obj : grvga.c grdev.h grstate.h pixregs.h
    $(CC105) grvga.c $(GRDOS) /nm=grvgar /fo=$@

grglobal.obj : grglobal.c grstate.h
    $(CC105) grglobal.c $(GRDOS) /nm=globalr /fo=$@

rtview.lib : windfunc.obj gcursor.obj gfxconf.obj vidmode.obj grhgc.obj grega.obj grvga.obj grglobal.obj rtview.lst
    $(AR) $@ /n /b @rtview.lst

frontail.exe : $(FRONTDEPS) rtview.lib rtvideo.lib rtbits.lib rmath.lib rasdata.obj graster.obj frontail.rsp
    $(LD) @frontail.rsp
!endif

# Preserve the cross-function epilogues and switch table alignment.
menus : menus.exe .SYMBOLIC

menuunit.obj : menuunit.c trimtext.c gamemenu.c menugly.c statusbn.c &
               mnreturn.c menutext.c drawsml.c menudraw.c drawintr.c &
               animint.c showintr.c menusect.h menuanim.c mkrdraw.c menusel.c ctile.c mnuframe.c &
               menuloop.c setmenu.c savename.c svprev.c savmenu.c cfmact.c &
               mainmenu.c menurec.h menucall.h saverow.h dosio.h
    $(CC) menuunit.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

keyunit.obj : keyunit.c keyvalid.c cfmreset.c keybind.c keyset.c keydata.h &
              bindmenu.h menuinit.h menurec.h menurows.h menucall.h
    $(CC) keyunit.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

itemsel.obj : itemsel.c dosio.h
gamecfg.obj : gamecfg.c dosio.h gameset.h
demomenu.obj : demomenu.c menuinit.h menurec.h
helpmenu.obj : helpmenu.c menuinit.h menucall.h menurec.h
mouseui.obj : mouseui.c menuinit.h menurec.h keydata.h gameset.h bindmenu.h menucall.h &
              mouscale.c mouseact.c mousesen.c mousebtn.c mouseset.c
    $(CC) mouseui.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@
diffmenu.obj : diffmenu.c menuinit.h menurec.h
audmenu.obj : audmenu.c menuinit.h menucall.h menurec.h
ctlmenu.obj : ctlmenu.c menuinit.h menucall.h menurec.h
arcdefs.obj : arcdefs.c
menudefs.obj : menudefs.c
lvldefs.obj : lvldefs.c
shutstat.obj : shutstat.c subsys.h
gameinit.obj : gameinit.c pretiles.c subsys.h
    $(CC) gameinit.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@
frameprf.obj : frameprf.c shutdown.c selmap.c gameloop.c bgeom.h subsys.h
    $(CC) frameprf.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@
capmain.obj : capmain.c menurows.h menurec.h
cfgmenu.obj : cfgmenu.c menurows.h menurec.h mousedef.c
    $(CC) cfgmenu.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@
dlgstate.obj : dlgstate.c menurows.h menurec.h gameset.h

menuhost.obj : menuhost.c saverow.h menurec.h bgeom.h bsprite.h
    $(CC) menuhost.c /4r /s /od /bt=dos $(HOSTMODE) /fo=$@

# Run the NASM rules with host WMAKE before starting DOS WMAKE.
NASM = binnt\nasm.exe -f obj -Ox -Werror
videoasm : hgcutils.obj egautils.obj vgautils.obj svgautil.obj .SYMBOLIC

hgcutils.obj : hgcutils.asm hgcmove.inc
    $(NASM) -o $@ hgcutils.asm

egautils.obj : egautils.asm rr.inc egapix.inc egawrite.inc egaread.inc egascan.inc
    $(NASM) -o $@ egautils.asm

vgautils.obj : vgautils.asm rr.inc vgapix.inc
    $(NASM) -o $@ vgautils.asm

svgautil.obj : svgautil.asm rr.inc vgapage.inc svgapage.inc svgamove.inc svgadraw.inc
    $(NASM) -o $@ svgautil.asm

# Reuse the same CRT, graphics and emulator rules in a second startup link.
initasm : 386inite.obj emu387.obj dosinite.obj .SYMBOLIC

initord : hook387.obj initord.rsp .SYMBOLIC
    wmake startup.exe RTPROC=1 CRT100=1 CC105=$(CC105)
    wmake bit.obj bmpmasks.obj GRAPH100=1 CC105=$(CC105)
    $(LD) @startup.rsp name joined.exe option map=joined.map @initord.rsp @rtlink.rsp

menuasm : 386inite.obj emu387.obj dosinite.obj fchop.obj stk386.obj __stos.obj ini87386.obj .SYMBOLIC

stk386.obj : stk386.asm
    $(NASM) -o $@ stk386.asm

__stos.obj : __stos.asm rtfill.inc
    $(NASM) -o $@ __stos.asm

ini87386.obj : ini87386.asm ini87386.inc
    $(NASM) -o $@ ini87386.asm

rtasm.lib : stk386.obj __stos.obj ini87386.obj
    $(AR) $@ /n /b -+ini87386.obj -+__stos.obj -+stk386.obj

emu387.obj : emu387.asm
    $(NASM) -o $@ emu387.asm

386inite.obj : 386inite.asm
    $(NASM) -o $@ 386inite.asm

dosinite.obj : dosinite.asm
    $(NASM) -o $@ dosinite.asm

fchop.obj : fchop.asm fchop.inc
    $(NASM) -o $@ fchop.asm

lib386\math387r.lib : dosinite.obj fchop.obj
    $(AR) $@ /n /b -+fchop.obj -+dosinite.obj

lib386\dos\emu387.lib : 386inite.obj emu387.obj
    $(AR) $@ /n /b -+emu387.obj -+386inite.obj

hook387.obj : hook387.c
    $(CC105) hook387.c $(STRINGFLAGS) /or /nm=hook387 /fo=$@

hooks.lib : hook387.obj
    $(AR) $@ /n /b -+hook387.obj

menus.lib : menuunit.obj keyunit.obj demomenu.obj helpmenu.obj mouseui.obj diffmenu.obj audmenu.obj ctlmenu.obj menus.lst
    $(AR) menus.lib /n /b @menus.lst

menus.exe : itemsel.obj gamecfg.obj animdefs.obj arcdefs.obj menudefs.obj &
            capmain.obj menus.lib cfgmenu.obj dlgstate.obj gameinit.obj shutstat.obj &
            frameprf.obj lvldefs.obj audset.obj menuhost.obj &
            lib386\dos\emu387.lib lib386\math387r.lib hooks.lib rtstart.lib rtasm.lib rtentry.lib menus.rsp
    $(LD) @menus.rsp

# The 11 complete HMI C modules retain the unoptimized 386 calling convention.
hmi : hmi.exe .SYMBOLIC

HMIFLAGS = /3r /s /od /bt=dos
timercb.obj : timercb.c hmitimer.h timdata.h
    $(CC) timercb.c $(HMIFLAGS) /fo=$@

hmictrl.obj : hmictrl.c hmidrv.h
    $(CC) hmictrl.c $(HMIFLAGS) /fo=$@

drvinit.obj : drvinit.c hmidrv.h
    $(CC) drvinit.c $(HMIFLAGS) /fo=$@

audstart.obj : audstart.c hmisamp.h hmidrv.h
    $(CC) audstart.c $(HMIFLAGS) /fo=$@

audctrl.obj : audctrl.c hmisamp.h hmidrv.h
    $(CC) audctrl.c $(HMIFLAGS) /fo=$@

hmilock.obj : hmilock.c
    $(CC) hmilock.c $(HMIFLAGS) /fo=$@

hmiimage.obj : hmiimage.c hmidrv.h
    $(CC) hmiimage.c $(HMIFLAGS) /fo=$@

hmiwork.obj : hmiwork.c hmidrv.h
    $(CC) hmiwork.c $(HMIFLAGS) /fo=$@

hmicaps.obj : hmicaps.c hmidrv.h
    $(CC) hmicaps.c $(HMIFLAGS) /fo=$@

hmindet.obj : hmindet.c hmidrv.h
    $(CC) hmindet.c $(HMIFLAGS) /fo=$@

hmierr.obj : hmierr.c hmidrv.h
    $(CC) hmierr.c $(HMIFLAGS) /fo=$@

timerirq.obj : timerirq.c timdata.h
audiocmd.obj : audiocmd.c
windi.obj : windi.c
gdt.obj : gdt.c
sdc.obj : sdc.c
qwin.obj : qwin.c
rds.obj : rds.c
audcmds.obj : audcmds.c
# Keep the resident-range markers distinct until their hardware modules link.
hmimark.obj : hmimark.c
    $(CC) hmimark.c $(HMIFLAGS) /fo=$@
tvnoop.obj : tvnoop.c
    $(CC) tvnoop.c $(HMIFLAGS) /fo=$@
timstate.obj : timstate.c timdata.h
hmidata.obj : hmidata.c hmidrv.h hmitimer.h timdata.h
dmstate.obj : dmstate.c
mixstate.obj : mixstate.c mixstate.h
mixserv.obj : mixserv.asm mixbody.inc
hmiprot.obj : hmiprot.asm
hmihost.obj : hmihost.c
    $(CC) hmihost.c /4r /s /od /bt=dos /fo=$@

hmi.lib : timercb.obj hmictrl.obj drvinit.obj audstart.obj audctrl.obj &
          hmilock.obj hmiimage.obj hmiwork.obj hmicaps.obj hmindet.obj hmierr.obj hmi.lst
    $(AR) hmi.lib /n /b @hmi.lst

hmi.exe : hmi.lib timerirq.obj hmimark.obj tvnoop.obj mixserv.obj pcm.lib &
          audiocmd.obj windi.obj gdt.obj sdc.obj qwin.obj rds.obj audcmds.obj &
          hmiprot.obj dosio.obj dossstat.obj &
          timstate.obj hmidata.obj dmstate.obj mixstate.obj hmihost.obj rtstart.lib hmi.rsp
    $(LD) @hmi.rsp

# Runtime callbacks, cache, networking and the two DPMI entry points.
netlink : netlink.exe .SYMBOLIC

rtprint.obj : rtprint.c rtstream.h
exitcb.obj : exitcb.c
exitreg.obj : exitreg.c

cacheunt.obj : cacheunt.c cacheprf.c initcach.c allocach.c agecache.c report.c &
               initgr.c uninitgr.c kopen4.c kread.c klseek.c kfilelen.c kclose.c &
               msgconst.c cachemsg.c cacheglo.c cache.h
    $(CC) cacheunt.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

initnet.obj : initnet.c netstop.c ipxctx.c serialin.c ipxsock.h
serstop.obj : serstop.c
netsend.obj : netsend.c
comsend.obj : comsend.c
startcom.obj : startcom.c serport.h
comhandl.obj : comhandl.c serport.h

netinitc.obj : netinitc.c netuninc.c sendpack.c getpkt.c initcrc.c getcrc.c &
               convallo.c simint.c instbico.c uninstbc.c netctrl.c netregs.h netpkt.h
    $(CC) netinitc.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /ms /fo=$@

joinnet.obj : joinnet.c
netready.obj : netready.c
outqueue.obj : outqueue.c
ipxsock.obj : ipxsock.c ipxsock.h
dpmirm.obj : dpmirm.c dpmiregs.h
dpmifar.obj : dpmifar.c dpmiregs.h
engheap.obj : engheap.c
netstate.obj : netstate.c netpkt.h netdefs.c

nethost.obj : nethost.c netpkt.h
    $(CC) nethost.c $(HOSTFLAGS) $(HOSTMODE) /fo=$@

netlink.lib : rtprint.obj exitcb.obj exitreg.obj cacheunt.obj initnet.obj &
              serstop.obj netsend.obj comsend.obj startcom.obj comhandl.obj &
              netinitc.obj joinnet.obj netready.obj outqueue.obj ipxsock.obj &
              dpmirm.obj dpmifar.obj netlink.lst
    $(AR) netlink.lib /n /b @netlink.lst

netlink.exe : netlink.lib engheap.obj netstate.obj nethost.obj netlink.rsp netalias.rsp
    $(LD) @netlink.rsp

# Watcom 10.0a preserves both complete input collection and map drawing.
syncplay : syncplay.exe .SYMBOLIC

add.obj : add.c
movelist.obj : movelist.c movement.h bsprite.h
inpsnap.obj : inpsnap.c syncin.h
procfram.obj : procfram.c syncin.h bsprite.h copybuf.h
inp100.obj : inp100.c syncin.h
faketick.obj : faketick.c syncin.h
recvpkt.obj : recvpkt.c syncin.h
ov100.obj : ov100.c
mvspr.obj : mvspr.c movement.h bsprite.h
netrsync.obj : netrsync.c
gamesum.obj : gamesum.c bsprite.h
boardfin.obj : boardfin.c

synchost.obj : synchost.c bgeom.h bsprite.h syncin.h inpstate.c
    $(CC) synchost.c $(HOSTFLAGS) $(HOSTMODE) /fo=$@

syncplay.exe : add.obj movelist.obj inpsnap.obj procfram.obj inp100.obj faketick.obj &
               recvpkt.obj ov100.obj mvspr.obj netrsync.obj gamesum.obj boardfin.obj &
               netlink.lib engheap.obj netstate.obj nethost.obj synchost.obj &
               syncplay.rsp netalias.rsp syncbind.rsp
    $(LD) @syncplay.rsp

palette : palette.exe .SYMBOLIC

palfade.obj : palfade.c palfade.h fadetab.c fadeloop.c palstart.c &
              fadeinen.c paladj.c fadeupd.c vgapal.h
    $(CC) palfade.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

vgapal.obj : vgapal.c vgapal.h waitret.c
    $(CC) vgapal.c $(CFLAGS) /os /dFATE_DOS_SHORT_NAMES /fo=$@

presinp.obj : presinp.c bmouse.h
mouse.obj : mouse.c bmouse.h

palhost.obj : palhost.c palfade.h
    $(CC) palhost.c $(HOSTFLAGS) /fo=$@

palette.lib : presinp.obj palfade.obj vgapal.obj mouse.obj
    $(AR) palette.lib /n /b +presinp.obj +palfade.obj +vgapal.obj +mouse.obj

palette.exe : palhost.obj palette.lib palette.rsp
    $(LD) @palette.rsp

slopes : slopes.exe .SYMBOLIC

grouscan.obj : grouscan.c bgeom.h scale4.h
pallook.obj : pallook.c
animate.obj : animate.c
slphgt.obj : slphgt.c slpsqrt.h

slhost.obj : slhost.c bgeom.h
    $(CC) slhost.c $(HOSTFLAGS) /fo=$@

slopes.lib : grouscan.obj pallook.obj animate.obj slphgt.obj
    $(AR) slopes.lib /n /b +grouscan.obj +pallook.obj +animate.obj +slphgt.obj

slopes.exe : slhost.obj returns.obj slopes.lib slopes.rsp
    $(LD) @slopes.rsp

# Retain the adjacent engine blocks in source order. The two utility
# members can be pulled from their library on demand.
geometry : geometry.exe .SYMBOLIC

cmpmir.obj : cmpmir.c bgeom.h
sectwall.obj : sectwall.c bgeom.h
align.obj : align.c bgeom.h
wallproj.obj : wallproj.c bgeom.h

geohost.obj : geohost.c slhost.c bgeom.h
    $(CC) geohost.c $(HOSTFLAGS) /fo=$@

geometry.lib : pallook.obj animate.obj
    $(AR) geometry.lib /n /b +pallook.obj +animate.obj

geometry.exe : geohost.obj returns.obj mirret.obj cmpmir.obj &
               sectwall.obj slphgt.obj align.obj &
               wallproj.obj grouscan.obj geometry.lib geometry.rsp
    $(LD) @geometry.rsp

editor : editor.exe .SYMBOLIC

editunit.obj : editunit.c codehelp.c edvideo.c lines.c line256.c line16.c modes16.c &
               clear2d.c grid2d.c screen2d.c bgeom.h bsprite.h vgaport.h pixstore.h
    $(CC) editunit.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

edhost.obj : edhost.c bgeom.h bsprite.h
    $(CC) edhost.c $(HOSTFLAGS) /fo=$@

editor.lib : editunit.obj
    $(AR) editor.lib /n /b +editunit.obj

editor.exe : edhost.obj editor.lib editor.rsp
    $(LD) @editor.rsp

# The joint game uses engine.mak. Do not retain the standalone renderer
# prerequisites in memory during other DOS passes of the joint build.
!ifndef GROUPLINK
!ifndef JOINT
# The 10.0a compiler chooses the shared exits across the ordered renderer.
render : render.exe .SYMBOLIC

render.obj : render.c engbase.c dpmirm.c dpmifar.c vesabios.c vesainit.c vesapage.c vesa.h dpmiregs.h &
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
             bsprite.h scale4.h bufbyte.h vgaport.h dmul14.h buildmsg.h
!endif
!endif

rndhost.obj : rndhost.c bgeom.h bsprite.h vesa.h dpmiregs.h buildmsg.h
    $(CC) rndhost.c $(HOSTFLAGS) $(HOSTMODE) /fo=$@

rot100.obj : rot100.c
clipfour.obj : clipfour.c
map100.obj : map100.c bgeom.h bsprite.h
clbox.obj : clbox.c bgeom.h
updsect.obj : updsect.c bgeom.h
getangle.obj : getangle.c

# One pass retains the historical branch reservations and ALIGN fills.
raster.obj : raster.asm
    tasm /ml raster.asm

vidmsgs.obj : vidmsgs.c buildmsg.h

# WLIB prepends each addition. Match the callback and cache order in netlink.lib.
render.lib : exitcb.obj exitreg.obj cacheunt.obj
    $(AR) render.lib /n /b +cacheunt.obj +exitreg.obj +exitcb.obj

returns.obj : returns.asm

render.exe : rndhost.obj returns.obj vidmsgs.obj &
             render.obj sectwall.obj slphgt.obj align.obj &
             wallproj.obj grouscan.obj pallook.obj rot100.obj clipfour.obj &
             map100.obj raster.obj render.lib render.rsp
    $(LD) @render.rsp

# The collision trial uses the 10.0a compiler for all engine sources.
# Movement stays in its own archive to preserve the shared compiler return.
collide : collide.exe .SYMBOLIC

hit100.obj : hit100.c bgeom.h bsprite.h
inside.obj : inside.c bgeom.h
clipline.obj : clipline.c
clipadd.obj : clipadd.c
keepaway.obj : keepaway.c
raytrace.obj : raytrace.c

mvhost.obj : mvhost.c bgeom.h bsprite.h
    $(CC) mvhost.c $(HOSTFLAGS) /fo=$@

collide.lib : clipline.obj inside.obj hit100.obj clipadd.obj keepaway.obj raytrace.obj &
              slphgt.obj clbox.obj updsect.obj getangle.obj collide.lst
    $(AR) collide.lib /n /b @collide.lst

collide.exe : mvhost.obj returns.obj keepret.obj movement.lib collide.lib collide.rsp
    $(LD) @collide.rsp

movement : movement.lib .SYMBOLIC

moveunit.obj : moveunit.c bgeom.h bsprite.h tilecopy.c vizporta.c cliplins.c &
               pushmove.c zrange.c prepmir.c

movement.lib : moveunit.obj
    $(AR) movement.lib /n /b +moveunit.obj

# This stage uses the 10.0a compiler for the whole translation unit.
walls : walls.lib .SYMBOLIC

wallunit.obj : wallunit.c wcols.c text16.c

walls.lib : wallunit.obj
    $(AR) walls.lib /n /b +wallunit.obj

engunit.obj : engunit.c bgeom.h dmul14.h scale4.h bufbyte.h vgaport.h &
             walfrnt.c planes.c transcol.c loadart.c clipline.c scrncap.c maskdraw.c &
             ceilspr.c ceilscan.c ceilhl.c rotpoint.c &
             palinit.c setbrigh.c fillpoly.c tilecopy.c pushmove.c

native.lib : engunit.obj
    $(AR) native.lib /n /b +engunit.obj

!endif

!endif

!endif

!endif

!endif

!endif

!endif

!endif

.c.obj :
    $(CC) $< $(CFLAGS) /fo=$@

.asm.obj :
    $(AS) -3r -fo=$@ $<

# Keep the link harness on separate flags.
host.obj : host.c
    $(CC) host.c $(HOSTFLAGS) /fo=$@

state.obj : slpsqrt.h

engine.lib : $(BUILD) engine.lst
    $(AR) engine.lib /n /b @engine.lst

direct\trial.exe : $(GAME) $(BUILD) $(SUPPORT) direct.rsp common.rsp
    $(LD) @direct.rsp

archive\trial.exe : $(GAME) engine.lib $(SUPPORT) archive.rsp common.rsp
    $(LD) @archive.rsp

# Same explicit objects in the order observed in archive\trial.map.
replay\trial.exe : $(GAME) $(BUILD) $(SUPPORT) replay.rsp common.rsp
    $(LD) @replay.rsp

# Alternate DATA contributions. Keep the control link and its map intact.
SPLITFLAGS = $(CFLAGS) /dFATE_DOS_SHORT_NAMES /dFATE_SPLIT_DATA

joined.obj : joined.c menudefs.c capmain.c menurows.h menurec.h
    $(CC) joined.c $(CFLAGS) /dFATE_DOS_SHORT_NAMES /fo=$@

demo.obj : cfgmenu.c menurows.h menurec.h mousedef.c
    $(CC) cfgmenu.c $(SPLITFLAGS) /dFATE_DEMO /fo=$@

help.obj : cfgmenu.c menurows.h menurec.h mousedef.c
    $(CC) cfgmenu.c $(SPLITFLAGS) /dFATE_HELP /fo=$@

mcap.obj : cfgmenu.c menurows.h menurec.h mousedef.c
    $(CC) cfgmenu.c $(SPLITFLAGS) /dFATE_MOUSE_LABELS /fo=$@

mset.obj : cfgmenu.c menurows.h menurec.h mousedef.c
    $(CC) cfgmenu.c $(SPLITFLAGS) /dFATE_MOUSE_SETTINGS /fo=$@

diff.obj : dlgstate.c menurows.h menurec.h gameset.h
    $(CC) dlgstate.c $(SPLITFLAGS) /dFATE_DIFFICULTY /fo=$@

audio.obj : dlgstate.c menurows.h menurec.h gameset.h
    $(CC) dlgstate.c $(SPLITFLAGS) /dFATE_AUDIO /fo=$@

limits.obj : dlgstate.c menurows.h menurec.h gameset.h
    $(CC) dlgstate.c $(SPLITFLAGS) /dFATE_LIMITS /fo=$@

setup.obj : setupdat.c viddefs.h
    $(CC) setupdat.c $(SPLITFLAGS) /dFATE_SETUP /fo=$@

video.obj : setupdat.c viddefs.h
    $(CC) setupdat.c $(SPLITFLAGS) /dFATE_VIDEO /fo=$@

menuord : menus.exe joined.obj demo.obj help.obj mcap.obj mset.obj &
          diff.obj audio.obj limits.obj ordered.rsp .SYMBOLIC
    $(LD) @ordered.rsp

frontord : front.exe setup.obj video.obj ordered.rsp ordunits.rsp .SYMBOLIC
    $(LD) $(GRAPHLIB) @ordered.rsp

tailord : frontail setup.obj video.obj ordered.rsp ordunits.rsp .SYMBOLIC
    $(LD) @ordered.rsp

# The startup + menu link uses the original entry and both sets of providers.
# Keep the runtime, graphics and audio profiles in separate DOS rule spaces.
!ifdef GROUPLINK
!ifdef RTPROC
!ifdef CC95
GROUPCRT = rtcat.lib rtextra.lib rtfront.lib rtnet.lib rtslot.lib rtdraw.lib
!else
GROUPCRT =
!endif
groupcrt : rtproc.lib rtbase.lib rtstate.lib rtlife.lib rtsvc.lib rtentry.lib rtfile.lib $(GROUPCRT) .SYMBOLIC
!else
groupgfx : setup.obj video.obj rtgraph.lib rtdos.lib rtview.lib rtvideo.lib &
           rtbits.lib rmath.lib bit.obj bmpmasks.obj .SYMBOLIC

# The joint link needs word-aligned VGA entry points. Retain vgapal.obj
# as an independent C control for both procedures.
whasm.obj : whasm.asm
    $(AS) -3r -fo=$@ whasm.asm
intabs.obj : intabs.c
    $(CC105) intabs.c /4r /s /or /bt=dos /fo=$@

groupgame : gamecore.lib ksqrt.obj sprdefs.obj gchost.obj menuhost.obj whasm.obj intabs.obj &
            front.lib getangle.obj mouse.obj vgapal.obj rtfmove.obj fronthst.obj &
            itemsel.obj gamecfg.obj animdefs.obj arcdefs.obj joined.obj menus.lib &
            demo.obj help.obj mcap.obj mset.obj diff.obj audio.obj limits.obj &
            gameinit.obj shutstat.obj frameprf.obj lvldefs.obj hook387.obj .SYMBOLIC

netgame.lib : exitcb.obj exitreg.obj cacheunt.obj initnet.obj &
              serstop.obj netsend.obj comsend.obj startcom.obj comhandl.obj &
              netinitc.obj joinnet.obj netready.obj outqueue.obj ipxsock.obj &
              netgame.lst
    $(AR) netgame.lib /n /b @netgame.lst

groupnet : netgame.lib engheap.obj netstate.obj nethost.obj synchost.obj &
           add.obj movelist.obj inpsnap.obj procfram.obj inp100.obj faketick.obj &
           recvpkt.obj ov100.obj mvspr.obj netrsync.obj gamesum.obj boardfin.obj .SYMBOLIC

crshdef.obj : crshdef.c
crshtext.obj : crshtext.c
slothost.obj : slothost.c crush.h $(SVHEADERS)
    $(CC) slothost.c $(HOSTFLAGS) /fo=$@

groupsv : boardent.obj animstep.obj anim.obj loadslot.obj saveslot.obj &
          crushers.obj flatsp.obj crushvw.obj svtext.obj crshdef.obj crshtext.obj slothost.obj .SYMBOLIC

brdhost.obj : brdhost.c crush.h kbdvect.h objseq.h
    $(CC) brdhost.c /4r /s /od /bt=dos /fo=$@

groupbrd : updates.lib krand.obj clbox.obj inside.obj updsect.obj sprlists.obj &
           gamekeys.obj spawnpos.obj telepdst.obj telepspr.obj ripinit.obj ripflow.obj &
           framedat.obj sprret.obj brdhost.obj .SYMBOLIC

groupaud : hmi.lib timerirq.obj hmimark.obj tvnoop.obj mixserv.obj pcm.lib &
           timstate.obj hmidata.obj dmstate.obj mixstate.obj audiocmd.obj windi.obj &
           gdt.obj sdc.obj qwin.obj rds.obj audcmds.obj hmiprot.obj dosio.obj dossstat.obj .SYMBOLIC
!endif
!endif
