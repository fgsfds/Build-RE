// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
#include "vgaport.h"
#include "pixstore.h"

extern char *pixel_address(long address);
#pragma aux pixel_address = "" parm nomemory [edi] value [edi] modify exact [eax];

/* The planar path keeps x in ESI through the write-mask call. */
extern long pixel_column(long x);
#pragma aux pixel_column = "" parm [esi] value [esi] modify exact [];

extern char chainstat;
extern long chainplace, frameplace, ylookup[];
/* The write mask calls the runtime port helper. The read plane uses
 * the Watcom OUT intrinsic in the same function as the memory read. */
extern unsigned set_write_plane(unsigned, unsigned);
#pragma aux set_write_plane "outpw_";

void plotpixel(long x, long y, char col)
{
	if (chainstat != 0)
	{
		set_write_plane(0x3c4,2+(0x100<<(x&3)));
		bind_pixel(ylookup[y]+(pixel_column(x)>>2)+chainplace,(long)col);
	}
	else
		bind_pixel(ylookup[y]+x+frameplace,(long)col);
	*pixel_destination() = pixel_byte();
}

char getpixel(long x, long y)
{
	if (chainstat != 0)
	{
		outpw(0x3ce,4+((x&3)<<8));
		return(*pixel_address(ylookup[y]+(x>>2)+chainplace));
	}
	else
		return(*pixel_address(ylookup[y]+x+frameplace));
}
