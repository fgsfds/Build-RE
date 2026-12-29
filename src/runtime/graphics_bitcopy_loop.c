/* The aligned path shares its return with the shifted loop in the
 * driver. WCC386 duplicates RET, so the exact build retains the two
 * branches around the aligned copy in the original assembly. */
extern unsigned char next_shifted(void);
#pragma aux next_shifted = "lodsw" "dec esi" "xchg al,ah" "shr ax,cl" value [al] modify exact [eax esi];
extern void store_next(unsigned char);
#pragma aux store_next = "stosb" parm [al] modify exact [edi];
extern unsigned char get_shift(void);
#pragma aux get_shift = "" value [cl] modify exact [];
extern void copy_aligned(void);
#pragma aux copy_aligned = "xchg ebx,ecx" "rep movsb" "xchg ebx,ecx" modify exact [esi edi];

void replace_byte_run(unsigned count);
#pragma aux replace_byte_run parm [ebx] modify exact [eax ebx esi edi];
void replace_byte_run(unsigned count)
{
    if (get_shift() == 8) {
        copy_aligned();
        return;
    }
    do {
        store_next(next_shifted());
    } while (--count);
}
