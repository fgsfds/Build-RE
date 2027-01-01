# Apogee Sound System 1.1 production options from AUDIO.MAK.
# Use a new stage for each build. AL_11 selects the 19960116 driver layouts.
REV = /dLIBVER_ASSREV=19960116
COMMON = /zq /w4 /d1
DEFAULT = $(COMMON) /omaxnet /zp4 /5r
AUDIO = $(COMMON) /omaxne /zp4 /5r /zu
GUS = /zq /w4 /d2
GF1CC = C:\CRT\WCC386.EXE /zq /5r /s /of+ /zl /bt=dos /d1
GF1 = $(GF1CC) /otexan

all : fx_man.obj music.obj blaster.obj pas16.obj sndscape.obj guswave.obj &
      sndsrc.obj multivoc.obj user.obj ll_man.obj awe32.obj gus.obj &
      midi.obj al_midi.obj mpu401.obj gusmidi.obj dma.obj dpmi.obj &
      irq.obj debugio.obj pitch.obj mvreverb.obj mv_mix.obj mv_mix16.obj &
      gf1addr.obj gf1detct.obj gf1error.obj gf1wisr.obj &
      gf1voice.obj gf1utils.obj gf1wave.obj timer.obj gf1dram.obj gf1mem.obj &
      gf1midi.obj os.obj gf1dma.obj gf1init.obj digital.obj gf1isr.obj &
      gf1note.obj gf1patch.obj gf1frame.obj midieng.obj hardware.obj nrpn.obj sbkload.obj &
      gf1init2.obj gf1sem.obj gf1ainit.obj .SYMBOLIC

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

gf1addr.obj : gf1addr.c gf1drv.h
    $(GF1) gf1addr.c /fo=$@

gf1detct.obj : gf1detct.c gf1drv.h
    $(GF1) gf1detct.c /fo=$@

gf1error.obj : gf1error.c gf1abi.h
    $(GF1) gf1error.c /fo=$@

gf1wisr.obj : gf1wisr.c gf1drv.h
    $(GF1) gf1wisr.c /fo=$@

gf1voice.obj : gf1voice.c gf1drv.h
    $(GF1) gf1voice.c /fo=$@

gf1utils.obj : gf1utils.c gf1abi.h
    $(GF1) gf1utils.c /fo=$@

gf1wave.obj : gf1wave.c gf1drv.h gf1abi.h
    $(GF1) gf1wave.c /fo=$@

timer.obj : timer.c gf1drv.h
    $(GF1) timer.c /fo=$@

gf1dram.obj : gf1dram.c gf1drv.h
    $(GF1) gf1dram.c /fo=$@

# Keep the read and write loops as calls when traversing the block lists.
gf1mem.obj : gf1mem.c gf1drv.h gf1abi.h
    $(GF1CC) /otxan gf1mem.c /fo=$@

gf1midi.obj : gf1midi.c gf1abi.h
    $(GF1) gf1midi.c /fo=$@

# Keep the vector access wrappers as calls in the IRQ routines.
os.obj : os.c gf1drv.h
    $(GF1CC) /otxan os.c /fo=$@

gf1dma.obj : gf1dma.c gf1drv.h gf1abi.h
    $(GF1CC) /otxan gf1dma.c /fo=$@

# Keep the IRQ and interface helpers out of line during startup.
gf1init.obj : gf1init.c gf1drv.h gf1abi.h
    $(GF1CC) /otxan gf1init.c /fo=$@

# Keep the voice helpers and the interrupt callbacks out of line.
digital.obj : digital.c gf1drv.h gf1abi.h
    $(GF1CC) /otxan digital.c /fo=$@

# Keep IRQ status live across both handler chains. /d1+ also emits debug records.
gf1isr.obj : gf1isr.c gf1drv.h
    $(GF1CC) /otxan /d1+ gf1isr.c /fo=$@

# WLINK takes GF1NOTE directly. Only the exact link uses the patch loader frame.
gf1note.obj : gf1note.c gf1drv.h gf1abi.h
    $(GF1CC) /otxan gf1note.c /fo=$@

gf1patch.obj : gf1patch.c gf1drv.h gf1abi.h
    $(GF1CC) /otxan gf1patch.c /fo=$@

gf1frame.obj : gf1frame.asm
    tasm /t /ml gf1frame.asm,$@

# WLINK uses the original Creative members. The exact build retains their library DATA.
midieng.obj : midieng.asm awereg.inc
    tasm /t /ml midieng.asm,$@

hardware.obj : hardware.asm awereg.inc
    tasm /t /ml hardware.asm,$@

nrpn.obj : nrpn.asm awereg.inc
    tasm /t /ml nrpn.asm,$@

sbkload.obj : sbkload.asm awereg.inc
    tasm /t /ml sbkload.asm,$@

gf1init2.obj : gf1init2.asm gfports.inc
    tasm /t /ml gf1init2.asm,$@

gf1sem.obj : gf1sem.asm gfports.inc
    tasm /t /ml gf1sem.asm,$@

gf1ainit.obj : gf1ainit.asm
    tasm /t /ml gf1ainit.asm,$@
