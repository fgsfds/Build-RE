/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_init_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned long a_patch_148a;
extern volatile unsigned long a_patch_1483;
extern volatile unsigned long a_patch_13dc;
extern volatile unsigned long a_patch_147b;
extern volatile unsigned char a_patch_1478;
extern volatile unsigned char a_patch_1473;
/* asm1 is signed integer input; asm2 receives binary32 bits. */
extern volatile long renderer_slope_input;
extern volatile float renderer_slope_float;
typedef char renderer_float_is_32[(sizeof(float)==4)?1:-1];

#include "slopeset.h"

unsigned long negative_stride(unsigned long);
#pragma aux negative_stride = parm nomemory [ecx] value [ecx] modify exact []
unsigned char sample_shift(unsigned char);
#pragma aux sample_shift = parm nomemory [ah] value [ah] modify exact []

void setupslopevlin(unsigned long bits, unsigned long texture, unsigned long stride);
#pragma aux setupslopevlin parm [eax] [ebx] [ecx] modify exact [eax ecx edx]

void setupslopevlin(unsigned long bits, unsigned long texture, unsigned long stride)
{
    unsigned long mask;
    unsigned char x, y;

    a_patch_148a = texture;
    a_patch_1483 = stride;
    a_patch_13dc = negative_stride(0UL - stride);

    bits = packed_sizes(bits);
    mask = shift_mask(1UL, x_bits(bits)) - 1;
    a_patch_147b = shift_mask(mask, y_bits(bits));

    x = x_bits(bits);
    y = (unsigned char)(0U - y_bits(bits));
    a_patch_1478 = y;
    y = (unsigned char)(y - x);
    a_patch_1473 = sample_shift(y);
    renderer_slope_float = (float)renderer_slope_input;
}
