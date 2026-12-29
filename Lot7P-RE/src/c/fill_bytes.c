#include "floatfmt.h"

/* Watcom emits the complete word fill and the odd trailing byte. */
void *_inline_memset(void *, int, unsigned);

void *lot7p_fill_bytes(void *output, int value, unsigned size)
{
    return _inline_memset(output, value, size);
}
