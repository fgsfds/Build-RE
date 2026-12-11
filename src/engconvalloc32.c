/* Adapted from Ken Silverman's ENGINE.C (1993-1997), distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef struct { unsigned long eax,ebx,ecx,edx,esi,edi,cflag; } REGS;
extern long int386(long,REGS *,REGS *);

void *engconvalloc32(unsigned long size)
{
	REGS r;

	r.eax = 0x0100;
	r.ebx = ((size+15)>>4);
	int386(0x31,&r,&r);

	if (r.cflag != 0)
		return (void *)0;
	return (void *)((r.eax&0xffff)<<4);
}
