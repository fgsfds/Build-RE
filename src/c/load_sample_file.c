#include "artio.h"

typedef char sample_model[(sizeof(int) == 4 && sizeof(void *) == 4) ? 1 : -1];
extern unsigned char *volatile lot7p_sample_cache;
extern unsigned long lot7p_seek_handle(int, unsigned long, int);
#pragma aux lot7p_seek_handle parm [eax] [edx] [ebx] value [eax] modify exact [eax ebx edx]

/* The game skips a fixed 44-byte header. Even if open or seek fails,
   it attempts the read and close and returns the read result. */
int lot7p_load_sample_file(const char *name, unsigned offset)
{
    int handle = lot7p_open_handle(name, 0x202U, 0x100U);
    int result;

    lot7p_seek_handle(handle, 44UL, 0);
    /* The flat cache address wraps at 32 bits. */
    result = lot7p_read_handle(handle, (void *)((unsigned)lot7p_sample_cache + offset), 0x8000U);
    lot7p_close_handle(handle);
    return result;
}
