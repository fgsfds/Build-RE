/* A.ASM receives the two sizes in AL and AH. Bind the packed word
 * before reading either byte so both remain available in AX. */
unsigned long packed_sizes(unsigned long);
#pragma aux packed_sizes = parm nomemory [eax] value [eax] modify exact []
unsigned char x_bits(unsigned long);
#pragma aux x_bits = parm nomemory [eax] value [al] modify exact []
unsigned char y_bits(unsigned long);
#pragma aux y_bits = parm nomemory [eax] value [ah] modify exact []

/* Hardware takes the low five bits of CL even for a zero or wrapped
 * count. Avoid undefined full-width shifts in C. */
unsigned long shift_mask(unsigned long, unsigned char);
#pragma aux shift_mask = "shl edx,cl" parm nomemory [edx] [cl] value [edx] modify exact [edx]
