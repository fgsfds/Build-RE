/* Adapted from Deer-RE's small-model strcpy. The pair copy checks the
   first byte before the second read. Watcom saves ECX and restores it
   after the helper. EAX returns the original destination. */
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

char *lot7p_string_copy(char *dst, const char *src)
{
    return copy_pairs(dst, src);
}
