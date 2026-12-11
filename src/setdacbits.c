/* Adapted from Ken Silverman's VES2.H (1993-1997), distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
#pragma pack(push,1)
typedef struct {
	char VESASignature[4];
	short VESAVersion;
	long OemStringPtr,Capabilities,VideoModePtr;
} VBE_vgaInfo;
#pragma pack(pop)
typedef struct { unsigned short ax,bx,cx,dx,si,di,cflag; } RMWORD;
typedef struct { unsigned char al,ah,bl,bh,cl,ch,dl,dh; } RMBYTE;
typedef union { RMWORD x; RMBYTE h; } RMREGS;
extern VBE_vgaInfo vgaInfo;
long DPMI_int86(long,RMREGS *,RMREGS *);
long setdacbits(long newdacbits)
{
	RMREGS regs;
	if ((vgaInfo.Capabilities&1)==0) return 6L;
	regs.x.ax=0x4f08;
	regs.x.bx=(((long)newdacbits)<<8);
	DPMI_int86(0x10,&regs,&regs);
	return (long)regs.h.bh;
}
