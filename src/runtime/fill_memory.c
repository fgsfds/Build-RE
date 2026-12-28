/* The Watcom fill primitive advances EAX and consumes ECX. */
extern unsigned low_byte_pattern(void);
#pragma aux low_byte_pattern = value [edx] modify exact [];
/* Replicate the low input byte into the entire 32-bit pattern. */
extern unsigned char high_byte(void);
#pragma aux high_byte = value [dh] modify exact [];
extern void low_byte(unsigned char);
#pragma aux low_byte = parm [dl] modify exact [];
/* Conservatively invalidate ECX before loading the fill count. */
extern void finish_low_byte(unsigned char);
#pragma aux finish_low_byte = parm [dl] modify exact [ecx];
extern unsigned pattern_in_edx(unsigned);
#pragma aux pattern_in_edx = parm [edx] value [edx] modify exact [];
extern void fill_byte_pattern(void *, unsigned, unsigned);
#pragma aux fill_byte_pattern "__STOSB" parm [eax] [edx] [ecx] modify exact [eax edx ecx];

/* Export the DOS register entry. Its result is the original destination
 * in EAX. Reserve EDX for the helper's scratch result so Watcom saves
 * EAX and ECX across __STOSB and restores both before returning. */
void fill_memory(void *, int, unsigned);
#pragma aux fill_memory "memset_" parm [eax] [edx] [ebx] value [edx] modify exact [edx];
void fill_memory(void *destination, int value, unsigned size)
{
    unsigned pattern;
    union { unsigned word; unsigned char byte[sizeof(unsigned)]; } u;
    u.word = (unsigned)value;
    u.byte[1] = u.byte[0];
    pattern = pattern_in_edx(u.word);
    pattern = pattern_in_edx(pattern << 8);
    low_byte(high_byte());
    pattern = low_byte_pattern();
    pattern = pattern_in_edx(pattern << 8);
    finish_low_byte(high_byte());
    pattern = low_byte_pattern();
    fill_byte_pattern(destination, pattern, size);
}
