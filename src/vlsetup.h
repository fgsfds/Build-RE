/* Both A.ASM vertical paths save ECX after patching the shared column
 * instructions. A compiler frame would save it before the two stores.
 * The variable shift consumes the low five bits of CL, including when the
 * byte negation wraps. */
void save_count(void);
#pragma aux save_count = "push ecx" modify exact []
void restore_count(void);
#pragma aux restore_count = "pop ecx" modify exact []

unsigned long mask_shift_left(unsigned long, unsigned char);
#pragma aux mask_shift_left = "shl eax,cl" parm nomemory [eax] [cl] value [eax] modify exact [eax]
