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

extern long comtemp, comi;
extern volatile unsigned char *comtype, *inbuf;
extern volatile short *inbufend;

/* AL holds the receive count. The final PIC acknowledgement uses the
 * full accumulator for both its port and its command. */
extern unsigned char receive_count(unsigned char);
#pragma aux receive_count = "" parm [al] value [al] modify exact [];
extern unsigned pic_command(unsigned);
#pragma aux pic_command = "" parm [eax] value [eax] modify exact [];

void interrupt far comhandler(void)
{
	do
	{
		comtemp = (kinp((*comport)+2)&7);
		if (comtemp == 2)
		{
			for(comi=(*comtype);comi>0;comi--)
			{
				if (*comresend != 0)
				{
					if ((long)*comresend == 2) WRITE_SERIAL(*serial_address_eax(comport), ESC1);
					if ((long)*comresend == 1) WRITE_SERIAL(*serial_address_edx(comport), ESC2);
					*comresend = (*comresend) - 1;
					continue;
				}
				if (*comerror != 0)
				{
					if ((long)*comerror == 2) WRITE_SERIAL(*serial_address_eax(comport), ESC1);
					if ((long)*comerror == 1) WRITE_SERIAL(*serial_address_edx(comport), receive_count(*incnt));
					*comerror = (*comerror) - 1;
					continue;
				}
				if (*outbufplc != *outbufend)
				{
					WRITE_SERIAL(*comport, (long)outbuf[*outbufplc]);
					*outbufplc = (((*outbufplc)+1)&(COMBUFSIZ-1));
					continue;
				}
				break;
			}
		}
		else if (comtemp == 4)
		{
			do
			{
				inbuf[*serial_address_eax(inbufend)] = (char)kinp(*comport);
				*inbufend = (*inbufend + 1) & (COMBUFSIZ - 1);
			} while (((long)*comtype == 16) && ((kinp((*comport)+5)&1) > 0));
		}
	}
	while ((comtemp&1) == 0);
	outp(0x20, pic_command(0x20));
}
