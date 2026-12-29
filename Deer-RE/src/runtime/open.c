/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtargs.h"
#include "rtmode.h"

enum { ACCESS_MASK = 3, APPEND = 0x10, CREATE = 0x20, TRUNCATE = 0x40,
       NO_INHERIT = 0x80, BINARY = 0x200, EXCLUSIVE = 0x400,
       DOS_MISSING = 2, ALREADY_EXISTS = 7 };

typedef union {
    int value;
    unsigned short low;
    unsigned char bytes[4];
} DosResult;

extern unsigned __umaskval;
extern unsigned _fmode;
extern int isatty(int);
extern void __set_errno(int);
extern int __set_errno_dos(unsigned);

/* Preserve the DOS carry flag as the sign bit of each result. */
extern int dos_open(unsigned char, const char *, unsigned char);
#pragma aux dos_open = "int 21h" "rcl eax,1" "ror eax,1" parm [al] [edx] [ah] value [eax] modify exact [eax];
extern int dos_close(int, unsigned char);
#pragma aux dos_close = "int 21h" "rcl eax,1" "ror eax,1" parm [ebx] [ah] value [eax] modify exact [eax];
extern int dos_truncate(void *, int, unsigned, unsigned char);
#pragma aux dos_truncate = "int 21h" "rcl eax,1" "ror eax,1" parm [edx] [ebx] [ecx] [ah] value [eax] modify exact [eax ebx];
extern int dos_create(const char *, unsigned, unsigned char);
#pragma aux dos_create = "int 21h" "rcl eax,1" "ror eax,1" parm [edx] [ecx] [ah] value [eax] modify exact [eax edx];

/* Select DOS IOCTL query without changing the flags. */
extern unsigned char get_request(void);
#pragma aux get_request = "mov al,0" value [al] modify exact [al ah];
extern int get_device_info(int, unsigned char, unsigned char);
#pragma aux get_device_info = "int 21h" "rcl edx,1" "ror edx,1" parm [ebx] [al] [ah] value [edx] modify exact [eax ebx ecx edx];
extern int set_device_info(int, unsigned, unsigned char, unsigned char);
#pragma aux set_device_info = "int 21h" "rcl edx,1" "ror edx,1" parm [ebx] [edx] [al] [ah] value [edx] modify exact [eax ebx ecx edx];

/* The empty pragmas constrain register assignment without emitting code.
 * Keep the path in EDX and the first handle in EDI across the open. */
extern unsigned in_edi(unsigned);
#pragma aux in_edi = parm [edi] value [edi] modify exact [];
extern unsigned char share_in_ah(unsigned char);
#pragma aux share_in_ah = parm [ah] value [ah] modify exact [];
extern unsigned char translate_in_bl(unsigned char);
#pragma aux translate_in_bl = parm [bl] value [bl] modify exact [];
extern unsigned char in_al(unsigned char);
#pragma aux in_al = parm [al] value [al] modify exact [];
extern unsigned char share_in_ch(unsigned char);
#pragma aux share_in_ch = parm [ch] value [ch] modify exact [];
extern const char *open_path(const char *);
#pragma aux open_path = parm [edx] value [edx] modify exact [edi];
extern int first_handle(int);
#pragma aux first_handle = parm [edi] value [edi] modify exact [ah];
extern int handle_in_ebx(int);
#pragma aux handle_in_ebx = parm [ebx] value [ebx] modify exact [ah];
extern unsigned attr_in_ecx(unsigned);
#pragma aux attr_in_ecx = parm [ecx] value [ecx] modify exact [ah];
extern void *prepare_truncate(void *, int, unsigned);
#pragma aux prepare_truncate = parm [edx] [ebx] [ecx] value [edx] modify exact [ah];

extern unsigned char in_dl(unsigned char);
#pragma aux in_dl = parm [dl] value [dl] modify exact [];

/* IOCTL set uses only DX. Its high byte is always zero. */
extern unsigned device_word(unsigned char);
#pragma aux device_word = "mov dh,0" parm [dl] value [edx] modify exact [eax dh];
extern unsigned in_eax(unsigned);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];
extern unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm [ebx] value [ebx] modify exact [];

extern const char *open_path_in_ebx(const char *);
#pragma aux open_path_in_ebx = parm [ebx] value [ebx] modify exact [];

int sopen(const char *, int, int, ...);
#pragma aux sopen parm caller [] modify exact [eax];
int open(const char *, int, ...);
#pragma aux open parm caller [] modify exact [eax];

int open(const char *path, int flags, ...)
{
    /* Forward the Watcom stack slot. sopen uses the mode only for creation. */
    RuntimeArguments args;
    START_ARGUMENTS(args, flags);
    return sopen(open_path_in_ebx(path), flags, 0, in_eax(NEXT_INT_ARGUMENT(args)));
}

int sopen(const char *path, int flags, int share, ...)
{
    struct {
        DosResult result;
        volatile DescriptorMode access;
        unsigned char empty;
    } frame;
    int handle;
    unsigned mode;

    while (in_edi((unsigned char)*path) == ' ')
        ++path;
    frame.access.word = flags & (NO_INHERIT | ACCESS_MASK);
    {
        unsigned char access = in_al(frame.access.bytes[0]);
        unsigned char deny = share_in_ah(share);
        const char *name = open_path(path);
        access = in_al(access | deny);
        handle = first_handle(-1);
        frame.result.value = dos_open(access, name, 0x3d);
    }
    if (frame.result.value >= 0)
        handle = frame.result.low;

    /* Device handles bypass the existing-file checks. DOS truncates a
     * regular file at the current position on a zero-length write. */
    if ((in_dl(flags) & ACCESS_MASK) && handle != -1 && !isatty(handle)) {
        if ((flags & EXCLUSIVE) && (in_dl(flags) & CREATE)) {
            dos_close(handle_in_ebx(handle), 0x3e);
            __set_errno(ALREADY_EXISTS);
            return -1;
        }
        if (flags & TRUNCATE) {
            void *empty = prepare_truncate(&frame.empty, handle, 0);
            frame.result.value = dos_truncate(empty, handle, 0, 0x40);
            if (frame.result.value < 0) {
                dos_close(handle_in_ebx(handle), 0x3e);
                return __set_errno_dos(frame.result.low);
            }
        }
    }

    /* Create only on a missing file. DOS cannot apply the sharing bits
     * on creation, so reopen the new file only when sharing was specified. */
    if (handle == -1) {
        RuntimeArguments args;
        int requested;
        unsigned attr;

        if (!(flags & CREATE) || in_eax(frame.result.low) != DOS_MISSING)
            return __set_errno_dos(frame.result.low);
        START_ARGUMENTS(args, share);
        requested = NEXT_INT_ARGUMENT(args);
        if (!requested)
            requested = 0x180; /* read and write */
        requested &= ~__umaskval;
        attr = 0;
        if (!(requested & 0x80))
            attr = attr_in_ecx(1); /* DOS read-only attribute */
        frame.result.value = dos_create(path, attr_in_ecx(attr & 0xff), 0x3c);
        if (frame.result.value < 0)
            return __set_errno_dos(frame.result.low);
        handle = frame.result.low;
        if (share) {
            frame.result.value = dos_close(handle_in_ebx(handle), 0x3e);
            if (frame.result.value < 0)
                return __set_errno_dos(frame.result.low);
            {
                unsigned char access = in_al(frame.access.bytes[0]);
                unsigned char deny = share_in_ch(share);
                frame.result.value = dos_open(in_al(access | deny), path, 0x3d);
            }
            if (frame.result.value < 0)
                return __set_errno_dos(frame.result.low);
            handle = frame.result.low;
        }
    }

    /* Keep the runtime status bits and publish the selected translation. */
    mode = __IOMode(handle) & 0xffffff3cUL;
    if (isatty(handle))
        mode |= 0x2000;
    frame.access.bytes[0] &= 0x7f;
    if (frame.access.word == 2)
        mode |= MODE_READ | MODE_WRITE;
    if (frame.access.word == 0)
        mode |= MODE_READ;
    if (frame.access.word == 1)
        mode |= MODE_WRITE;
    if (flags & APPEND)
        mode |= MODE_APPEND;
    {
        unsigned binmode = in_eax(mode);
        unsigned char translation = translate_in_bl(((unsigned char *)&flags)[1]);
        binmode = in_eax(binmode | MODE_BINARY);
        if (translation & 3) {
            if (translation & 2)
                mode = binmode;
        } else if (_fmode == BINARY) {
            mode = binmode;
        }
    }
    __SetIOMode(handle, mode);
    return handle;
}

int __set_binary(int handle)
{
    DosResult result;
    DescriptorMode mode;

    mode.word = in_ebx(in_eax(__IOMode(handle) | MODE_BINARY));
    __SetIOMode(handle, mode.word);
    /* Enable raw I/O for devices. Files need only the runtime mode bit. */
    if (mode.bytes[1] & DEVICE) {
        unsigned char bits;
        unsigned word;
        int descriptor = handle_in_ebx(handle);
        result.value = get_device_info(descriptor, get_request(), 0x44);
        if (result.value < 0)
            return __set_errno_dos(result.low);
        bits = in_dl(result.bytes[0]);
        descriptor = handle_in_ebx(handle);
        word = device_word(bits | 0x20);
        result.value = set_device_info(descriptor, word, in_al(1), 0x44);
        if (result.value < 0)
            return __set_errno_dos(result.low);
    }
    return 0;
}
