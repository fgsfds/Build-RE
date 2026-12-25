// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Adapted from enginera/VES2.H in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

typedef struct { unsigned short ax,bx,cx,dx,si,di,cflag; } RMWORD;
typedef struct { unsigned char al,ah,bl,bh,cl,ch,dl,dh; } RMBYTE;
typedef union { RMWORD x; RMBYTE h; } RMREGS;
typedef struct { short ModeAttributes; char reserved[254]; } VBE_modeInfo;
extern void VBE_callESDI(RMREGS *,void *,long);

long VBE_getModeInfo(long mode,VBE_modeInfo *modeInfo)
{
	RMREGS regs;

	regs.x.ax = 0x4f01;
	regs.x.cx = mode;
	VBE_callESDI(&regs,modeInfo,sizeof(VBE_modeInfo));
#if __WATCOMC__ >= 1100
	if (regs.x.ax != 0x004f) return 0;
	if (!(modeInfo->ModeAttributes & 1)) return 0;
	return 1;
#else
	if (regs.x.ax == 0x004f) {
		if (modeInfo->ModeAttributes & 1) return 1;
	}
	return 0;
#endif
}
