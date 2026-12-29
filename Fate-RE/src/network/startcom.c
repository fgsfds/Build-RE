// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "../engine/BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
#include "serport.h"

#define COMBUFSIZ 16384
#define ESC1 0x83
#define ESC2 0x8f
extern volatile short *comport, *outbufplc, *outbufend;
extern volatile unsigned char *comresend, *comerror, *incnt, *outbuf;
#pragma aux kinp = "in al, dx", parm [edx]

/* The queued byte is fetched before reading the port address. */
extern unsigned char queued_byte(unsigned char);
#pragma aux queued_byte = "" parm [dl] value [dl] modify exact [];

startcom()
{
	if ((kinp((*comport)+5)&0x40) == 0) return;

	if (*comresend != 0)
	{
		if ((long)*comresend == 2) WRITE_SERIAL(*serial_address_eax(comport), ESC1);
		if ((long)*comresend == 1) WRITE_SERIAL(*comport, ESC2);
		*comresend = (*comresend) - 1;
	}
	else if (*comerror != 0)
	{
		if ((long)*comerror == 2) WRITE_SERIAL(*serial_address_edx(comport), ESC1);
		if ((long)*comerror == 1) WRITE_SERIAL(*serial_address_edx(comport), *incnt);
		*comerror = (*comerror) - 1;
	}
	else if (*outbufplc != *outbufend)
	{
		WRITE_SERIAL(*serial_address_eax(comport), (long)queued_byte(outbuf[*outbufplc]));
		*outbufplc = (((*outbufplc)+1)&(COMBUFSIZ-1));
	}
}
