# Watcom 10.5, small-model CLIB3R. Use a clean CRT directory.
CFLAGS = /4r /s /or /ms /r /zp1 /5r /bt=dos

all : _clse.obj accss.obj allocfp.obj atexit.obj atoi.obj atol.obj bits.obj chdir.obj &
      chktty.obj cmain386.obj d_getvec.obj d_setvec.obj exit.obj fprtf.obj intd386.obj &
      chk8087.obj initargv.obj setenvp.obj &
      asctime.obj gmtime.obj gtctm.obj mktime.obj hook387.obj &
      8087cw.obj amblksiz.obj hugeval.obj istable.obj umaskval.obj &
      localtim.obj noefgfmt.obj segread.obj strerror.obj strtol.obj xmsg.obj &
      clock.obj div.obj dosret.obj fclose.obj fgetc.obj fgets.obj filelen.obj flush.obj flushall.obj &
      fmemcmp.obj fread.obj fseek.obj isatt.obj itoa.obj lseek.obj ltoa.obj &
      fmemcpy.obj fmemset.obj fopen.obj fprintf.obj fputc.obj fputs.obj &
      fstrcpy.obj fstrlen.obj ftell.obj fwrite.obj getch.obj getenv.obj &
      gtche.obj initfile.obj inp.obj inpw.obj int386.obj intx386.obj &
      ioalloc.obj iob.obj iobaddr.obj ioexit.obj iomode.obj &
      kbhit.obj memcpy.obj min.obj &
      nfree.obj nheapwal.obj nmalloc.obj nmsize.obj nrealloc.obj &
      open.obj outp.obj outpw.obj printf.obj puts.obj &
      qread.obj qwrit.obj rand.obj read.obj rewind.obj setefg.obj seterrno.obj sprintf.obj &
      sscanf.obj stack386.obj strcat.obj strchr.obj stricmp.obj strlen.obj &
      strncmp.obj strncpy.obj strnicmp.obj strstr.obj strtok.obj tell.obj &
      time.obj tolower.obj toupper.obj unlnk.obj vprintf.obj &
      vsprintf.obj write.obj .SYMBOLIC

initargv.obj : initargv.c
    wcc386 initargv.c $(CFLAGS) /ola /fo=$@

setenvp.obj : setenvp.c
    wcc386 setenvp.c $(CFLAGS) /ola /fo=$@

atexit.obj : atexit.c rtexit.h
    wcc386 atexit.c $(CFLAGS) /ol /fo=$@

strtol.obj : strtol.c
    wcc386 strtol.c $(CFLAGS) /ol /fo=$@

atoi.obj : atoi.c rtparse.h
    wcc386 atoi.c $(CFLAGS) /ol /fo=$@

atol.obj : atol.c rtparse.h
    wcc386 atol.c $(CFLAGS) /ol /fo=$@

.c.obj:
    wcc386 $< $(CFLAGS) /fo=$@
