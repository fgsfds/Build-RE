# Named stored scalar globals reconstructed from original symbols and direct consumers.
# Each selected field retains its owning module even when symbols share a spelling.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if NAMED_SCALAR_DEFAULT_FIELD == 0
# ruins.c
_nCDTracks:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 1
# ruins.c
_nCDTrackLength:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 2
# ruins.c
_bMapMode:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 3
# ruins.c
_bCamera:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 4
# ruins.c
_bNoCreatures:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 5
# ruins.c
_nCreaturesLeft:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 6
# ruins.c
_bNoSound:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 7
# ruins.c
_nTotalPlayers:
    .word 1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 8
# ruins.c
_socket:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 9
# ruins.c
_nFirstPassword:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 10
# ruins.c
_nFirstPassInfo:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 11
# ruins.c
_nPasswordCount:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 12
# ruins.c
_nSnakeCam:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 13
# ruins.c
_bSnakeCam:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 14
# ruins.c
_bRecord:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 15
# ruins.c
_bPlayback:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 16
# ruins.c
_bPause:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 17
# ruins.c
_bInDemo:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 18
# ruins.c
_bSlipMode:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 19
# ruins.c
_bDoFlashes:
    .word 1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 20
# ruins.c
_bHolly:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 21
# ruins.c
_bSerialPlay:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 22
# ruins.c
_bModemPlay:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 23
# ruins.c
_lCountDown:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 24
# ruins.c
_nEnergyTowers:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 25
# ruins.c
_nGamma:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 26
# ruins.c
_forcelevel:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 27
# ruins.c
_bCoordinates:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 28
# ruins.c
_bHiRes:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 29
# ruins.c
_bNoCDCheck:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 30
# ruins.c
_nNetTime:
    .long -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 31
# ruins.c
_nCfgNetPlayers:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 32
# ruins.c
_vcrfp:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 33
# ruins.c
_nCodeMin:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 34
# ruins.c
_nCodeMax:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 35
# ruins.c
_nCodeIndex:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 36
# ruins.c
_nTalkTime:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 37
# ruins.c
_nPupData:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 38
# ruins.c
_headfd:
    .long -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 39
# init.c
_levelnum:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 40
# init.c
_nScreenWidth:
    .word 320
.elseif NAMED_SCALAR_DEFAULT_FIELD == 41
# init.c
_nScreenHeight:
    .word 200
.elseif NAMED_SCALAR_DEFAULT_FIELD == 42
# init.c
_ototalclock:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 43
# move.c
_NearCount:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 44
# move.c
_nCurChunkNum:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 45
# move.c
_nCurBodyNum:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 46
# move.c
_nChunkTotal:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 47
# move.c
_nBodyTotal:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 48
# view.c
_bgpages:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 49
# view.c
_nEnemyPal:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 50
# view.c
_bClip:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 51
# view.c
_bSubTitles:
    .word 1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 52
# switch.c
_LinkCount:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 53
# switch.c
_SwitchCount:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 54
# sequence.c
_sequences:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 55
# sequence.c
_frames:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 56
# sequence.c
_chunks:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 57
# sequence.c
_nShadowWidth:
    .word 1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 58
# sequence.c
_nFlameHeight:
    .word 1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 59
# anubis.c
_AnubisSprite:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 60
# spider.c
_SpiderSprite:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 61
# sound.c
_gMusicVolume:
    .word 200
.elseif NAMED_SCALAR_DEFAULT_FIELD == 62
# sound.c
_gFXVolume:
    .word 200
.elseif NAMED_SCALAR_DEFAULT_FIELD == 63
# sound.c
_nSoundsPlaying:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 64
# sound.c
_nAmbientChannel:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 65
# sound.c
_nLocalChan:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 66
# sound.c
_nLocalSectFlags:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 67
# bullet.c
_nBulletCount:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 68
# bullet.c
_nRadialBullet:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 69
# config.c
_lMouseSens:
    .long 32
.elseif NAMED_SCALAR_DEFAULT_FIELD == 70
# grenade.c
_nGrenadeCount:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 71
# mono.c
_rowCur:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 72
# mono.c
_colCur:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 73
# mono.c
_fMonoOpen:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 74
# anims.c
_nMagicSeq:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 75
# anims.c
_nPreMagicSeq:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 76
# anims.c
_nSavePointSeq:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 77
# anims.c
_nAnimsFree:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 78
# snake.c
_nSnakeCount:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 79
# fish.c
_FishSprite:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 80
# map.c
_bShowTowers:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 81
# bubbles.c
_BubbleCount:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 82
# lavadude.c
_LavaSprite:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 83
# lavadude.c
_LavaCount:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 84
# timer.c
_htimer:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 85
# roach.c
_RoachSprite:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 86
# cdaudio.c
_CDstatus:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 87
# cdaudio.c
_ErrorCount:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 88
# cdaudio.c
_CDunit:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 89
# cdaudio.c
_dossegment:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 90
# cdaudio.c
_selector:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 91
# cdaudio.c
_dossegmentb:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 92
# cdaudio.c
_selectorb:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 93
# cdaudio.c
_curtrack:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 94
# cdaudio.c
_lasttrack:
    .word -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 95
# cdaudio.c
_nLastVolumeSet:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 96
# stream.c
_nFrames:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 97
# stream.c
_banktail:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 98
# stream.c
_lSoundBytesRead:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 99
# stream.c
_lSoundBytesUsed:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 100
# stream.c
_bReadFrame:
    .word 1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 101
# status.c
_ammopages:
    .word 4
.elseif NAMED_SCALAR_DEFAULT_FIELD == 102
# cache1d.c
_cachestart:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 103
# cache1d.c
_cachesize:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 104
# cache1d.c
_cacheplc:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 105
# cache1d.c
_cachelistplc:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 106
# cache1d.c
_cachelistend:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 107
# cache1d.c
_groupfil:
    .long -1
.elseif NAMED_SCALAR_DEFAULT_FIELD == 108
# joystick.ASM
_Joy_xb:
    .byte 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 109
# joystick.ASM
_Joy_yb:
    .byte 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 110
# joystick.ASM
_Joy_xs:
    .byte 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 111
# joystick.ASM
_Joy_ys:
    .byte 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 112
# joystick.ASM
_Joy_x:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 113
# joystick.ASM
_Joy_y:
    .word 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 114
# ailxdig.c
_locked:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 115
# ailsfile.c
_locked:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 116
# ail.c
_entry:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 117
# ail.c
_locked:
    .long 0
.elseif NAMED_SCALAR_DEFAULT_FIELD == 118
# dllload.c
_disk_err:
    .long 0
.else
    .error "invalid named scalar default field"
.endif
ps_module_end:
