/* Adapted from Ken Silverman's VES2.H (1993-1997), distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef struct { unsigned long eax,ebx,ecx,edx,esi,edi,cflag; } DWORDREGS;
typedef struct {
	unsigned short ax,_pad0,bx,_pad1,cx,_pad2,dx,_pad3;
	unsigned short si,_pad4,di,_pad5;
	unsigned long cflag;
} WORDREGS;
typedef union { DWORDREGS x; WORDREGS w; } REGS;
extern unsigned short VESABuf_sel,ods,oes,oss;
int int386(int,const REGS *,REGS *);
#pragma aux int386 modify exact [eax ebx edx]
#pragma aux backupsegs = \
	"mov ods, ds", \
	"mov oes, es", \
	"mov oss, ss", \
	modify [eax]
#pragma aux restoresegs = \
	"mov ds, ods", \
	"mov es, oes", \
	"mov ss, oss", \
	modify [eax]

void ExitVBEBuf(void)
{
	REGS r;

	r.w.ax=0x101;
	r.w.dx=VESABuf_sel;
	backupsegs();
	int386(0x31,&r,&r);
	restoresegs();
}
