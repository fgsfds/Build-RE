/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtmode.h"
#include "rtwrite.h"

/* Load the handle, buffer and count before the DOS service byte. */
extern void dos_prepare(int, const void *, unsigned);
#pragma aux dos_prepare = parm [ebx] [edx] [ecx] modify exact [];

/* DOS reports failure in carry. Rotate it into the sign bit. */
#pragma aux dos_seek = "int 21h" "rcl dx,1" "ror dx,1" parm [ebx] [edx] [ecx] value [edx] modify exact [eax edx];
#pragma aux dos_write = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [ebx] [edx] [ecx] value [eax] modify [eax];

long __qwrite(int fd, const void *buffer, unsigned count)
{
    DosStatus status;
    long written;

    if (__IOMode(fd) & MODE_APPEND) {
        SEEK_TO_END(fd, status);
        if (status.result < 0)
            return __set_errno_dos(status.low);
    }

    dos_prepare(fd, buffer, count);
    status.result = dos_write(0x40, fd, buffer, count);
    written = status.result;
    if (written < 0)
        return __set_errno_dos(status.low);
    if (written != count)
        __set_errno(12);
    return written;
}
