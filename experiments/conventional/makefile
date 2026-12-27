# Watcom 10.5 DOS subsystem build. Stage sources and headers in one
# scratch directory and invoke WMAKE there. No production EXE is linked.
CC = wcc386
AR = wlib
BUILD = /4r /s /or /bt=dos
GF = /5r /s /of+
BASE = $(GF) /zl /bt=dos
FAST = $(BASE) /d1 /otexan
PLAY = $(BASE) /d1 /otxan
PORT = $(GF) /ot /ol /or /bt=dos
MIX = $(PORT) /mf /r

# Order of the recovered GF1 members in both EPB releases.
OBJECTS = os.obj gusmixer.obj gusrec.obj gusuart.obj &
          gf1midi.obj gustimer.obj digpos.obj guspause.obj &
          digital.obj gf1wave.obj gf1addr.obj gusdma.obj &
          gf1dma.obj gf1voice.obj gf1dram.obj gf1mem.obj &
          gf1detct.obj gf1isr.obj gf1init.obj gusirq.obj

all : cache1d.obj mmulti.obj gf1.lib .SYMBOLIC

# WLIB prepends additions. The response file lists members in reverse.
gf1.lib : $(OBJECTS) gf1.lst makefile
    $(AR) gf1.lib /n /b @gf1.lst

.c.obj:
    $(CC) $< $(PLAY) /fo=$@

cache1d.obj : cache1d.c makefile
    $(CC) cache1d.c $(BUILD) /fo=$@

mmulti.obj : mmulti.c mmulti.h makefile
    $(CC) mmulti.c $(BUILD) /fo=$@

os.obj : os.c gf1drv.h gf1lock.h gf1sys.h makefile

gusmixer.obj : gusmixer.c makefile
    $(CC) gusmixer.c $(MIX) /fo=$@

gusrec.obj : gusrec.c makefile
    $(CC) gusrec.c $(MIX) /fo=$@

gusuart.obj : gusuart.c makefile
    $(CC) gusuart.c $(MIX) /fo=$@

gf1midi.obj : gf1midi.c gf1abi.h makefile
    $(CC) gf1midi.c $(FAST) /fo=$@

gustimer.obj : gustimer.c makefile
    $(CC) gustimer.c $(MIX) /fo=$@

digpos.obj : digpos.c gf1abi.h gf1drv.h gf1lock.h gf1play.h makefile

guspause.obj : guspause.c gf1abi.h gf1drv.h gf1lock.h gf1play.h makefile

digital.obj : digital.c gf1abi.h gf1drv.h gf1lock.h gf1mem.h gf1play.h gf1sys.h makefile

gf1wave.obj : gf1wave.c gf1abi.h gf1drv.h gf1lock.h makefile
    $(CC) gf1wave.c $(FAST) /fo=$@

gf1addr.obj : gf1addr.c gf1drv.h gf1lock.h makefile
    $(CC) gf1addr.c $(FAST) /fo=$@

gusdma.obj : gusdma.c gf1dma.h makefile
    $(CC) gusdma.c $(MIX) /fo=$@

gf1dma.obj : gf1dma.c gf1abi.h gf1dma.h gf1drv.h gf1lock.h gf1sys.h makefile

gf1voice.obj : gf1voice.c gf1drv.h gf1lock.h makefile
    $(CC) gf1voice.c $(FAST) /fo=$@

gf1dram.obj : gf1dram.c gf1drv.h gf1lock.h makefile
    $(CC) gf1dram.c $(FAST) /fo=$@

gf1mem.obj : gf1mem.c gf1abi.h gf1drv.h gf1lock.h gf1mem.h makefile

gf1detct.obj : gf1detct.c gf1drv.h makefile
    $(CC) gf1detct.c $(FAST) /fo=$@

gf1isr.obj : gf1isr.c gf1drv.h gf1lock.h gf1sys.h makefile
    $(CC) gf1isr.c $(BASE) /d1+ /otxan /fo=$@

gf1init.obj : gf1init.c gf1abi.h gf1drv.h gf1lock.h gf1sys.h makefile

gusirq.obj : gusirq.c makefile
    $(CC) gusirq.c $(PORT) /ms /r /fo=$@
