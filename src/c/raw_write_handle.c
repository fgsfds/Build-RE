/* The raw writer handles append mode but skips CRLF conversion. */
#include "doswrite.h"

int lot7p_raw_write_handle(int handle, const void *buffer, unsigned count)
{
    long status;
    int written;

    if (lot7p_get_handle_flags(handle) & 0x80) {
        status = dos_seek(handle, 0, 2);
        if (status < 0)
            return lot7p_set_dos_error((unsigned short)status);
    }
    written = status = dos_write(handle, buffer, count);
    if (status < 0)
        return lot7p_set_dos_error((unsigned short)status);
    if ((unsigned)written != count)
        *lot7p_errno_address() = 12;
    return written;
}
