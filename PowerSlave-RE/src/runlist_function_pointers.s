# Reconstructed 2026-11-24 from the runlist dispatch and named LE targets.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
_funclist:
    .long FuncElev_
    .long FuncSwReady_
    .long FuncSwPause_
    .long FuncSwStepOn_
    .long FuncSwNotOnPause_
    .long FuncSwPressSector_
    .long FuncSwPressWall_
    .long FuncWallFace_
    .long FuncSlide_
    .long FuncAnubis_
    .long FuncPlayer_
    .long FuncBullet_
    .long FuncSpider_
    .long FuncCreatureChunk_
    .long FuncMummy_
    .long FuncGrenade_
    .long FuncAnim_
    .long FuncSnake_
    .long FuncFish_
    .long FuncLion_
    .long FuncBubble_
    .long FuncLava_
    .long FuncLavaLimb_
    .long FuncObject_
    .long FuncRex_
    .long FuncSet_
    .long FuncQueen_
    .long FuncQueenHead_
    .long FuncRoach_
    .long FuncQueenEgg_
    .long FuncWasp_
    .long FuncTrap_
    .long FuncFishLimb_
    .long FuncRa_
    .long FuncScorp_
    .long FuncSoul_
    .long FuncRat_
    .long FuncEnergyBlock_
.if RUNLIST_HAS_SPARK
    .long FuncSpark_
.endif
ps_module_end:
