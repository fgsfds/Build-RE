/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_shift_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned long a_patch_02ac;
extern volatile unsigned long a_patch_02cb;
extern volatile unsigned long a_patch_02f6;
extern volatile unsigned long a_patch_0312;
extern volatile unsigned long a_patch_02b2;
extern volatile unsigned long a_patch_02d1;
extern volatile unsigned long a_patch_02fc;
extern volatile unsigned long a_patch_0318;

/* sethlinesizes writes the X size to the immediate at A+0x182.
 * Only the initial rotate count is six. */
unsigned long patch_rotate(unsigned long);
#pragma aux patch_rotate = "rol eax,6" parm nomemory [eax] value [eax] modify exact [eax]
unsigned char row_low(unsigned char);
#pragma aux row_low = parm nomemory [al] value [al] modify exact []

void setuphlineasm4(unsigned long xstep, unsigned long ystep);
#pragma aux setuphlineasm4 parm [eax][ebx] modify exact [eax ebx]

void setuphlineasm4(unsigned long xstep, unsigned long ystep)
{
    unsigned long rotated = patch_rotate(xstep);

    a_patch_02ac = rotated;
    a_patch_02cb = rotated;
    /* Replace BL only. The other three bytes hold the row increment. */
    *(unsigned char *)&ystep = row_low((unsigned char)rotated);
    a_patch_02f6 = rotated;
    a_patch_0312 = rotated;
    a_patch_02b2 = ystep;
    a_patch_02d1 = ystep;
    a_patch_02fc = ystep;
    a_patch_0318 = ystep;
}
