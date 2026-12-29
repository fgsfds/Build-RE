// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// From enginera/ENGINE.C and VES2.H in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#include "../vesregs.h"

#define RTCBUFSIZ 16
extern unsigned short rtcopmsel, rtcormseg, rtcormoff;
extern unsigned long rtcopmoff;
extern char rtcrmbuffer[RTCBUFSIZ];
extern const char low_memory_error[];
int int386(int, const union REGS *, union REGS *);
int printf(const char *, ...);
void exit(int);
void *engconvalloc32(long bytes);
void *memcpy(void *, const void *, unsigned);
#define FP_OFF(address) ((unsigned)(address))
unsigned short FP_SEG(const volatile void __far *);
#pragma aux FP_SEG = parm caller [eax dx] value [dx];

void installbistereohandlers(void __far *stereohan)
{
	union REGS r;
	struct SREGS sr;
	void *lowp;

	// Get old protected mode handler
	r.x.eax = 0x3500+0x70;   /* DOS get vector 70h */
	sr.ds = sr.es = 0;
	int386x(0x21,&r,&r,&sr);
	rtcopmsel = (unsigned short)sr.es;
	rtcopmoff = r.x.ebx;

	// Get old real mode handler
	r.x.eax = 0x0200;   /* DPMI get real mode vector */
	r.h.bl = 0x70;
	int386(0x31,&r,&r);
	rtcormseg = (unsigned short)r.x.ecx;
	rtcormoff = (unsigned short)r.x.edx;

	// Allocate memory in low memory to store real mode handler
	if ((lowp = engconvalloc32(RTCBUFSIZ)) == 0)
	{
		printf(low_memory_error);
		exit(1);
	}

	memcpy(lowp,(void *)rtcrmbuffer,RTCBUFSIZ);

	// Set new protected mode handler
	r.x.eax = 0x2500+0x70;   /* DOS set vector 70h */
	r.x.edx = FP_OFF(stereohan);
	sr.ds = FP_SEG(stereohan);      //DS:EDX == &handler
	sr.es = 0;
	int386x(0x21,&r,&r,&sr);

	// Set new real mode handler (must be after setting protected mode)
	r.x.eax = 0x0201;
	r.h.bl = 0x70;              //CX:DX == real mode &handler
	r.x.ecx = ((((long)lowp)>>4)&0xffff);   //D32realseg
	r.x.edx = (((long)lowp)&0xf);           //D32realoff
	int386(0x31,&r,&r);
}
