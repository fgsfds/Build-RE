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
#pragma aux koutp = "out dx, al", parm [edx][eax]
#pragma aux kinp = "in al, dx", parm [edx]

/* The two ESC1 paths load the volatile port via different base registers. */
extern volatile short *port_from_eax(volatile short *);
#pragma aux port_from_eax = "" parm [eax] value [eax] modify exact [];
extern volatile short *port_from_edx(volatile short *);
#pragma aux port_from_edx = "" parm [edx] value [edx] modify exact [];

startcom()
{
	if ((kinp((*comport)+5)&0x40) == 0) return;

	if (*comresend != 0)
	{
		if ((long)*comresend == 2) koutp(*port_from_eax(comport),ESC1);
		if ((long)*comresend == 1) WRITE_SERIAL(*comport, ESC2);
		*comresend = (*comresend) - 1;
	}
	else if (*comerror != 0)
	{
		if ((long)*comerror == 2) koutp(*port_from_edx(comport),ESC1);
		if ((long)*comerror == 1) WRITE_SERIAL(*comport, *incnt);
		*comerror = (*comerror) - 1;
	}
	else if (*outbufplc != *outbufend)
	{
		WRITE_SERIAL(*comport, (long)outbuf[*outbufplc]);
		*outbufplc = (((*outbufplc)+1)&(COMBUFSIZ-1));
	}
}
