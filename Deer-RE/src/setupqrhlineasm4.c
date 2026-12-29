/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_init_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned long a_patch_1785;
extern volatile unsigned long a_patch_178c;
extern volatile unsigned long a_patch_17b2;
extern volatile unsigned long a_patch_17d8;
extern volatile unsigned long a_patch_17b8;
extern volatile unsigned long a_patch_17de;
extern volatile unsigned long a_patch_17be;
extern volatile unsigned long a_patch_17e4;
extern volatile unsigned long a_patch_17c4;
extern volatile unsigned long a_patch_17ca;
extern volatile unsigned long a_patch_17ea;
extern volatile unsigned long a_patch_17f0;
extern volatile unsigned long a_patch_1792;

/* Double the full fixed-point step. Keep ADD and ADC together so CF
 * crosses the word boundary. Watcom returns only one long here. Write
 * both copies of the low word before returning the high word in ECX. */
unsigned long double_row_step(unsigned long fraction, unsigned long whole);
#pragma aux double_row_step = \
    "add ebx,ebx" \
    "adc ecx,ecx" \
    "mov dword ptr a_patch_17b8,ebx" \
    "mov dword ptr a_patch_17de,ebx" \
    parm [ebx] [ecx] value [ecx] modify exact [ebx ecx]
unsigned long row_offset(unsigned long);
#pragma aux row_offset = parm nomemory [edi] value [edi] modify exact []

void setupqrhlineasm4(unsigned long unused_eax, unsigned long y_fraction,
                      unsigned long integer_step, unsigned long palette,
                      unsigned long unused_esi, unsigned long unused_edi);
#pragma aux setupqrhlineasm4 parm [eax] [ebx] [ecx] [edx] [esi] [edi] modify exact [ebx ecx edi]

void setupqrhlineasm4(unsigned long unused_eax, unsigned long y_fraction,
                      unsigned long integer_step, unsigned long palette,
                      unsigned long unused_esi, unsigned long unused_edi)
{
    unsigned long negative_step;

    a_patch_1785 = y_fraction;
    a_patch_178c = integer_step;
    negative_step = row_offset(0);
    negative_step = row_offset(negative_step - integer_step);
    a_patch_17b2 = negative_step;
    a_patch_17d8 = negative_step;

    integer_step = double_row_step(y_fraction, integer_step);
    a_patch_17be = integer_step;
    a_patch_17e4 = integer_step;
    a_patch_17c4 = palette;
    a_patch_17ca = palette;
    a_patch_17ea = palette;
    a_patch_17f0 = palette;
    a_patch_1792 = palette;
}
