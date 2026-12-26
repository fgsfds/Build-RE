# Watcom 10.5, small-model CLIB3R. Use a clean CRT directory.
CFLAGS = /4r /s /or /ms /r /zp1 /5r /bt=dos

all : bits.obj cmain386.obj div.obj filelen.obj flushall.obj &
      fmemcmp.obj fmemcpy.obj fmemset.obj fputc.obj fstrcpy.obj &
      fstrlen.obj ftell.obj getch.obj gtche.obj inp.obj &
      inpw.obj iobaddr.obj memcpy.obj min.obj nmsize.obj &
      outp.obj outpw.obj rand.obj rewind.obj strcat.obj &
      strchr.obj strlen.obj strncmp.obj strncpy.obj strtok.obj &
      tell.obj tolower.obj toupper.obj vprintf.obj .SYMBOLIC

.c.obj:
    wcc386 $< $(CFLAGS) /fo=$@
