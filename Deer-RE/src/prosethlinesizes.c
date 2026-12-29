/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_shift_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned long a_patch_03b1;
extern volatile unsigned char a_patch_03a2;
extern volatile unsigned long a_patch_03a9;
extern volatile unsigned char a_patch_03a7;

/* A.ASM shifts by the low five bits of each count. The remaining
 * bindings keep the full-width counts live across the byte patches. */
unsigned long line_mask_right(unsigned long, unsigned long);
#pragma aux line_mask_right = "shr eax,cl" parm nomemory [eax] [ecx] value [eax] modify exact [eax]
unsigned long line_mask_left(unsigned long, unsigned long);
#pragma aux line_mask_left = "shl eax,cl" parm nomemory [eax] [ecx] value [eax] modify exact [eax]
unsigned long x_count(unsigned long);
#pragma aux x_count = parm nomemory [ecx] value [ecx] modify exact []
unsigned long x_delta(unsigned long);
#pragma aux x_delta = parm nomemory [eax] value [eax] modify exact []
unsigned long y_count(unsigned long);
#pragma aux y_count = parm nomemory [ebx] value [ebx] modify exact []

void prosethlinesizes(unsigned long xbits, unsigned long ybits, unsigned long buffer);
#pragma aux prosethlinesizes parm [eax][ebx][ecx] modify exact [eax ebx ecx]

void prosethlinesizes(unsigned long xbits, unsigned long ybits, unsigned long buffer)
{
    unsigned long count;

    a_patch_03b1 = buffer;
    xbits = 0UL - xbits;
    count = x_count(xbits);
    a_patch_03a2 = (unsigned char)x_delta(xbits - ybits);
    a_patch_03a9 = line_mask_left(line_mask_right(0xffffffffUL, count), ybits);
    a_patch_03a7 = (unsigned char)y_count(0UL - ybits);
}
