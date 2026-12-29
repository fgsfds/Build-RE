/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_shift_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned char a_patch_04c8;
extern volatile unsigned char a_patch_04ee;
extern volatile unsigned char a_patch_0805;
extern volatile unsigned char a_patch_082a;
extern volatile unsigned char a_patch_0884;
extern volatile unsigned char a_patch_0889;
extern volatile unsigned char a_patch_0897;
extern volatile unsigned char a_patch_0892;
extern volatile unsigned char a_patch_0762;
extern volatile unsigned char a_patch_0765;
extern volatile unsigned char a_patch_07cd;
extern volatile unsigned char a_patch_07d0;
extern volatile unsigned long a_patch_080a;
extern volatile unsigned long a_patch_083e;

#include "vlsetup.h"

void setupvlineasm(unsigned char xbits);
#pragma aux setupvlineasm parm [eax] modify exact [eax ecx]

void setupvlineasm(unsigned char xbits)
{
    unsigned long mask;

    a_patch_04c8 = xbits;
    a_patch_04ee = xbits;

    save_count();
    a_patch_0805 = xbits;
    a_patch_082a = xbits;
    a_patch_0884 = xbits;
    a_patch_0889 = xbits;
    a_patch_0897 = (unsigned char)(xbits - 16);
    xbits = (unsigned char)(0UL - xbits);
    a_patch_0892 = xbits;
    a_patch_0762 = xbits;
    a_patch_0765 = xbits;
    a_patch_07cd = xbits;
    a_patch_07d0 = xbits;

    mask = mask_shift_left(1UL, xbits) - 1;
    a_patch_080a = mask;
    a_patch_083e = mask;
    restore_count();
}
