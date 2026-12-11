/* Adapted from Ken Silverman's ENGINE.C (1993-1997), distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef struct { unsigned long eax,ebx,ecx,edx,esi,edi,cflag; } REG32;
typedef union {
	REG32 x;
	struct {
		unsigned char al,ah,_pad0[2],bl,bh,_pad1[2];
		unsigned char cl,ch,_pad2[2],dl,dh,_pad3[2];
	} h;
} REGS;
typedef struct { unsigned short es,cs,ss,ds,fs,gs; } SREGS;

extern unsigned long rtcopmoff;
extern unsigned short rtcopmsel,rtcormseg,rtcormoff;
int int386(int,REGS *,REGS *);
int int386x(int,REGS *,REGS *,SREGS *);
#pragma aux int386 modify exact [eax ebx edx]
#pragma aux int386x modify exact [eax ebx ecx edx]

void uninstallbistereohandlers(void)
{
	REGS r;
	SREGS sr;

	r.x.eax=0x2500+0x70;
	r.x.edx=rtcopmoff;
	sr.ds=rtcopmsel;
	sr.es=0;
	int386x(0x21,&r,&r,&sr);

	r.x.eax=0x0201;
	r.h.bl=0x70;
	r.x.ecx=(unsigned long)rtcormseg;
	r.x.edx=(unsigned long)rtcormoff;
	int386(0x31,&r,&r);
}
