// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// From enginera/VES2.H in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#include "vesregs.h"

long DPMI_int86x(long intno, RMREGS *in, RMREGS *out, RMSREGS *sregs)
{
	_RMREGS rmregs;
	union REGS r;
	struct SREGS sr;

	memset(&rmregs, 0, sizeof(rmregs));
	rmregs.eax = in->x.ax;
	rmregs.ebx = in->x.bx;
	rmregs.ecx = in->x.cx;
	rmregs.edx = in->x.dx;
	rmregs.esi = in->x.si;
	rmregs.edi = in->x.di;
	rmregs.es = sregs->es;
	rmregs.ds = sregs->ds;

	segread(&sr);
	r.w.ax = 0x300;
	r.h.bl = intno;
	r.h.bh = 0;
	r.w.cx = 0;
	sr.es = sr.ds;
	r.x.edi = (unsigned)&rmregs;
	backupsegs();
	int386x(0x31, &r, &r, &sr);
	restoresegs();

	out->x.ax = rmregs.eax;
	out->x.bx = rmregs.ebx;
	out->x.cx = rmregs.ecx;
	out->x.dx = rmregs.edx;
	out->x.si = rmregs.esi;
	out->x.di = rmregs.edi;
	sregs->es = rmregs.es;
	sregs->cs = rmregs.cs;
	sregs->ss = rmregs.ss;
	sregs->ds = rmregs.ds;
	out->x.cflag = rmregs.flags & 1;
	return out->x.ax;
}
