extern unsigned with_ebx(unsigned);
#pragma aux with_ebx = parm [ebx] value [ebx] modify exact [];

typedef union {
    unsigned word;
    unsigned char bytes[4];
} Mode;

enum { CHECKED = 0x40, DEVICE = 0x20 };

unsigned __NFiles = 20;
Mode __init_mode[20] = {{1}, {2}, {2}, {3}, {2}};
Mode *_iomode = __init_mode;
extern int isatty(int);

unsigned __IOMode(int handle)
{
    if ((unsigned)handle >= __NFiles)
        return 0;
    /* Deer probes descriptors 0 through 5 on first access. */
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
