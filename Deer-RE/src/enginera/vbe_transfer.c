// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// From enginera/VES2.H in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#include "../vesregs.h"

extern long VESABuf_sel, VESABuf_rseg, VESABuf_len;
extern const char allocate_real_segment_message[];
int int386(int, const union REGS *, union REGS *);
long DPMI_int86x(long, RMREGS *, RMREGS *, RMSREGS *);
void __far *_fmemcpy(void __far *, const void __far *, unsigned);
int printf(const char *, ...);
void exit(int);
int atexit(void (*)(void));
void ExitVBEBuf(void);
#define MK_FP(segment,offset) (((unsigned short)(segment)):>((void __near *)(offset)))

void VBE_callESDI(RMREGS *regs, void *buffer, long size)
{
	RMSREGS sregs;
	union REGS r;

	if (!VESABuf_sel)  //Init Real mode buffer
	{
		r.w.ax = 0x100; r.w.bx = (VESABuf_len+15)>>4;
		backupsegs();
		int386(0x31, &r, &r);
		restoresegs();
		if (r.w.cflag)
		{
			printf(allocate_real_segment_message);
			exit(0);
		}
		VESABuf_sel = r.w.dx;
		VESABuf_rseg = r.w.ax;
		atexit(ExitVBEBuf);
	}
	sregs.es = VESABuf_rseg;
	regs->x.di = 0;
	_fmemcpy(MK_FP(VESABuf_sel,0),buffer,size);
	DPMI_int86x(0x10,regs,regs,&sregs);
	_fmemcpy(buffer,MK_FP(VESABuf_sel,0),size);
}
