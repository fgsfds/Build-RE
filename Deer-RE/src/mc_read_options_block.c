/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCOPT.H"

int __cdecl mc_io_open(const char *, unsigned, ...);
#pragma aux (__cdecl) mc_io_open modify exact [eax]
int mc_io_read(int, void *, unsigned);
#pragma aux mc_io_read modify exact [eax edx ebx]
int mc_io_close(int);
#pragma aux mc_io_close modify exact [eax edx ebx]

int __cdecl mc_read_options_block(const char *filename, void *buffer, unsigned short length)
{
    int status = -1;
    int fd = mc_io_open(filename, 0x200);  /* Watcom O_BINARY | O_RDONLY */

    if (fd >= 0) {
        if (mc_io_read(fd, buffer, length) == length)
            status = 0;
        mc_io_close(fd);
    }
    return status;
}
