# Resident timer and driver entries. Build the full controls with groupaud.
AS = wasm
CC = wcc386
CFLAGS = /4r /s /or /bt=dos

resident : mixmix.obj mixxfer.obj &
           mixirq.obj hmimem.obj hmifree.obj hmicopy.obj hmitable.obj hmirec.obj hmixchg.obj &
           hmibuf.obj hmicmd11.obj sostimer.obj hmiset.obj hmirst.obj hmifar.obj &
           hmiprobe.obj hmidrop.obj hmipit.obj hmimask.obj hmiaddr.obj hmiprim.obj &
           hmisec.obj timend.obj drvbegin.obj drvend.obj mixbegin.obj mixend.obj &
           inbegin.obj inend.obj outbegin.obj outend.obj .SYMBOLIC

# Interleave driver entries with the C code that calls them.
mixmix.obj : pcmstart.asm
    $(AS) -3r -dINPUT_MIXER -fo=$@ pcmstart.asm
mixxfer.obj : pcmstart.asm
    $(AS) -3r -fo=$@ pcmstart.asm
mixirq.obj : mixserv.asm mixbody.inc
    $(AS) -3r -dHMI_SPLIT -fo=$@ mixserv.asm
hmimem.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMIMEM -fo=$@ hmiprot.asm
hmifree.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMIFREE -fo=$@ hmiprot.asm
hmicopy.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMICOPY -fo=$@ hmiprot.asm
hmitable.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMITABLE -fo=$@ hmiprot.asm
hmirec.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMIREC -fo=$@ hmiprot.asm
hmixchg.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMIXCHG -fo=$@ hmiprot.asm
hmibuf.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMIBUF -fo=$@ hmiprot.asm
hmicmd11.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMICMD11 -fo=$@ hmiprot.asm
sostimer.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_SOSTIMER -fo=$@ hmiprot.asm
hmiset.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMISET -fo=$@ hmiprot.asm
hmirst.obj : hmiprot.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMIRST -fo=$@ hmiprot.asm
hmifar.obj : audglue.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMIFAR -fo=$@ audglue.asm
hmiprobe.obj : audglue.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMIPROBE -fo=$@ audglue.asm
hmidrop.obj : audglue.asm
    $(AS) -3r -dHMI_SPLIT -dUSE_HMIDROP -fo=$@ audglue.asm
hmipit.obj : timerirq.c timdata.h
    $(CC) timerirq.c $(CFLAGS) /dPIT_ONLY /nm=hmipit /fo=$@
hmimask.obj : timerirq.c timdata.h
    $(CC) timerirq.c $(CFLAGS) /dMASK_ONLY /nm=hmimask /fo=$@
hmiaddr.obj : audiocmd.c
    $(CC) audiocmd.c $(CFLAGS) /dDOS_BUFFER /nm=hmiaddr /fo=$@
hmiprim.obj : audiocmd.c
    $(CC) audiocmd.c $(CFLAGS) /dDRIVER_PRIMARY /nm=hmiprim /fo=$@
hmisec.obj : audiocmd.c
    $(CC) audiocmd.c $(CFLAGS) /dDRIVER_SECONDARY /nm=hmisec /fo=$@
timend.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dHMI_BOUNDARY=timer_vector_noop /nm=timend /fo=$@
drvbegin.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dHMI_BOUNDARY=audio_backend_region_start /nm=drvbegin /fo=$@
drvend.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dHMI_BOUNDARY=audio_helper_region_end /nm=drvend /fo=$@
mixbegin.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dHMI_BOUNDARY=audio_empty_range_stub_66b74 /nm=mixbegin /fo=$@
mixend.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dHMI_BOUNDARY=audio_empty_range_stub_67005 /nm=mixend /fo=$@
inbegin.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dHMI_BOUNDARY=audio_input_region_start /nm=inbegin /fo=$@
inend.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dHMI_BOUNDARY=audio_input_region_end /nm=inend /fo=$@
outbegin.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dHMI_BOUNDARY=audio_output_region_start /nm=outbegin /fo=$@
outend.obj : hmimark.c
    $(CC) hmimark.c $(CFLAGS) /dHMI_BOUNDARY=audio_output_region_end /nm=outend /fo=$@
