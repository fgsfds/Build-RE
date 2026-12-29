/* Deer 1.06, CLIB3R small-model strcpy at 0x61e18 and 0x62682.
 * Copy the pair in order so an even-position NUL ends the read immediately.
 * Watcom saves ECX around the helper. EDX advances and EAX returns unchanged. */
extern char *copy_pairs(char *dst, const char *src);
#pragma aux copy_pairs = \
    "push eax" \
    "copy_next:" \
    "mov cl,[edx]" \
    "mov [eax],cl" \
    "cmp cl,0" \
    "je short copy_done" \
    "mov cl,[edx+1]" \
    "add edx,2" \
    "mov [eax+1],cl" \
    "add eax,2" \
    "cmp cl,0" \
    "jne short copy_next" \
    "copy_done:" \
    "pop eax" \
    parm [eax] [edx] value [eax] modify exact [ecx edx];

char *strcpy(char *dst, const char *src)
{
    return copy_pairs(dst, src);
}
