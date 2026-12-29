// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
#include "vgaport.h"

extern long page, stereopixelwidth;
extern void setverts(long,long,long,long,long,long);
#ifndef FATE_ENGINE_UNIT
#pragma aux kinp =\
	"in al, dx",\
	parm nomemory [edx]\
	modify exact [eax]\

#endif

/* S3 stereo uses one 320x200 picture, or two portions split at the
 * end of the first 64 KiB bank. Only the destination is volatile. */
typedef struct { unsigned char pixels[320 * 200]; } StereoFrame;
typedef struct { unsigned char pixels[0x10000 - 0x4000]; } StereoFirst;
typedef struct { unsigned char pixels[sizeof(StereoFrame) - sizeof(StereoFirst)]; } StereoLast;

/* Keep the dword counts and aperture addresses in the Build copy ABI.
 * Watcom emits the transfers and shares the last one with the full frame. */
extern void stereo_count(unsigned);
#pragma aux stereo_count = "" parm [ecx] modify exact [];
extern void *stereo_window(void *);
#pragma aux stereo_window = "" parm [edi] value [edi] modify exact [];
extern const void *stereo_source(const void *);
#pragma aux stereo_source = "" parm [esi] value [esi] modify exact [];
/* Release the two port registers between the first copy and the bank switch. */
extern void stereo_bank_boundary(void);
#pragma aux stereo_bank_boundary = "" modify exact [eax edx];

void stereoinit(void)
{
	long i;

	setverts(510L,487L,0L,479L,12L,479L);

	outp(0x3d4,vga_index(0x38)); outp(0x3d5,vga_index(0x48));           //S3 Extensions enable #1
	outp(0x3d4,vga_index(0x39)); outp(0x3d5,vga_index(0xa5));           //S3 Extensions enable #2
	outp(0x3d4,vga_index(0x31)); outp(0x3d5,kinp(0x3d5)|9);   //Init for start address

	outp(0x3d4,vga_index(0x9)); outp(0x3d5,kinp(0x3d5)&(255-1));
}

#ifdef FATE_ENGINE_UNIT
/* The vertical timing routine sits between the two stereo functions. */
#include "vgavtime.c"
void stereoblit(long dastereopage, unsigned char *stereobuf)
#else
stereoblit(long dastereopage, char *stereobuf)
#endif
{
    if (stereopixelwidth >= 0)
    {
        if (dastereopage == 0)
        {
            outp(0x3d4, vga_index(0x35));
            outp(0x3d5, page);
            stereo_count(sizeof(StereoFrame) / sizeof(long));
            *(volatile StereoFrame *)stereo_window((void *)0xa0000) =
                *(const StereoFrame *)(stereobuf + stereopixelwidth);
        }
        else
        {
            outp(0x3d4, vga_index(0x35));
            outp(0x3d5, page + 1);
            stereo_count(sizeof(StereoFirst) / sizeof(long));
            *(volatile StereoFirst *)stereo_window((void *)0xa4000) =
                *(const StereoFirst *)stereobuf;
            stereo_bank_boundary();

            outp(0x3d4, vga_index(0x35));
            outp(0x3d5, page + 2);
            stereo_count(sizeof(StereoLast) / sizeof(long));
            *(volatile StereoLast *)0xa0000 =
                *(const StereoLast *)stereo_source(stereobuf + sizeof(StereoFirst));
        }
    }
}
