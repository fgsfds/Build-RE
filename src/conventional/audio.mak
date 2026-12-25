# Apogee Sound System 1.1 production options from AUDIO.MAK.
# Use a new stage for each build. AL_11 selects the 19960116 driver layouts.
REV = /dLIBVER_ASSREV=19960116
COMMON = /zq /w4 /d1
DEFAULT = $(COMMON) /omaxnet /zp4 /5r
AUDIO = $(COMMON) /omaxne /zp4 /5r /zu
GUS = /zq /w4 /d2

all : fx_man.obj music.obj blaster.obj pas16.obj sndscape.obj guswave.obj &
      sndsrc.obj multivoc.obj user.obj ll_man.obj awe32.obj gus.obj &
      midi.obj al_midi.obj mpu401.obj gusmidi.obj dma.obj dpmi.obj &
      irq.obj debugio.obj pitch.obj mvreverb.obj mv_mix.obj mv_mix16.obj .SYMBOLIC

.c.obj:
    wcc386 $(DEFAULT) $< $(REV) /fo=$@

.asm.obj:
    tasm /t /zi /p /mx /w2 $(REV) $<,$@

music.obj : music.c
    wcc386 $(AUDIO) music.c $(REV) /fo=$@

multivoc.obj : multivoc.c
    wcc386 $(AUDIO) multivoc.c $(REV) /fo=$@

midi.obj : midi.c
    wcc386 $(DEFAULT) /zu midi.c $(REV) /fo=$@

al_midi.obj : al_midi.c
    wcc386 $(DEFAULT) /zu al_midi.c $(REV) /fo=$@

gus.obj : gus.c
    wcc386 $(GUS) gus.c $(REV) /fo=$@

gusmidi.obj : gusmidi.c
    wcc386 $(GUS) gusmidi.c $(REV) /fo=$@
