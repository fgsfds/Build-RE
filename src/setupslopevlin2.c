/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_init_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned long a_patch_132c;
extern volatile unsigned long a_patch_1349;
extern volatile unsigned long a_patch_1334;
extern volatile unsigned long a_patch_1355;
extern volatile unsigned char a_patch_131d;
extern volatile unsigned char a_patch_1340;
extern volatile unsigned long a_patch_1360;
extern volatile unsigned long a_patch_1317;
extern volatile unsigned long a_patch_133a;

#include "slopeset.h"

unsigned long mask_word(unsigned long);
#pragma aux mask_word = parm nomemory [edx] value [edx] modify exact []
unsigned long rotate_mask(unsigned long, unsigned char);
#pragma aux rotate_mask = "ror edx,cl" parm nomemory [edx] [cl] value [edx] modify exact [edx]

void setupslopevlin2(unsigned long bits, unsigned long texture,
                     unsigned long palette, unsigned long stride);
#pragma aux setupslopevlin2 parm [eax] [edx] [esi] [edi] modify exact [ecx edx]

void setupslopevlin2(unsigned long bits, unsigned long texture,
                     unsigned long palette, unsigned long stride)
{
    unsigned long mask;

    a_patch_132c = texture;
    a_patch_1349 = texture;
    a_patch_1334 = palette;
    a_patch_1355 = palette;
    bits = packed_sizes(bits);
    a_patch_131d = y_bits(bits);
    a_patch_1340 = y_bits(bits);
    a_patch_1360 = stride;

    /* Both columns select the same bits across the word boundary. */
    mask = mask_word(1);
    mask = shift_mask(mask, (unsigned char)(x_bits(bits) + y_bits(bits))) - 1;
    mask = rotate_mask(mask, y_bits(bits));
    a_patch_1317 = mask;
    a_patch_133a = mask;
}
