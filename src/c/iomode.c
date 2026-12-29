/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
#include "rtmode.h"

extern unsigned with_ebx(unsigned);
#pragma aux with_ebx = parm [ebx] value [ebx] modify exact [];

unsigned __NFiles = 20;
DescriptorMode __init_mode[20] = {{1}, {2}, {2}, {3}, {2}};
DescriptorMode *_iomode = __init_mode;
extern int isatty(int);

unsigned __IOMode(int handle)
{
    if ((unsigned)handle >= __NFiles)
        return 0;
    /* The first query probes descriptors 0 through 5 for device status. */
    if (handle <= 5 && !(_iomode[handle].bytes[1] & CHECKED)) {
        _iomode[handle].bytes[1] |= CHECKED;
        if (isatty(handle))
            _iomode[handle].bytes[1] |= DEVICE;
    }
    return _iomode[handle].word;
}

void __SetIOMode(int handle, unsigned mode)
{
    mode |= CHECKED << 8;
    _iomode[handle].word = with_ebx(mode);
}
