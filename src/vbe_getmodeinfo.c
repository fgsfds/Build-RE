/* Adapted from Ken Silverman's VES2.H (1993-1997), distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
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
	if (regs.x.ax == 0x004f) {
		if (modeInfo->ModeAttributes & 1) return 1;
	}
	return 0;
}
