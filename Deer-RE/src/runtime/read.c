/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtmode.h"

enum { DOS_EOF = 0x1a };

/* Stage EBX, EDX and ECX before setting AH to the read service. */
extern void dos_prepare(int, unsigned char *, unsigned);
#pragma aux dos_prepare = parm [ebx] [edx] [ecx] modify exact [];
extern unsigned in_edi(unsigned);
#pragma aux in_edi = parm [edi] value [edi] modify exact [];
extern unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm [ebx] value [ebx] modify exact [];
extern void __set_errno(int);
extern int __set_errno_dos(unsigned);
extern long lseek(int, long, int);

/* DOS returns carry on failure. Preserve the low error word and
 * shift carry into the sign bit for the signed test below. */
extern int dos_read(unsigned char);
#pragma aux dos_read = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] value [eax] modify exact [eax edx];

int read(int fd, unsigned char *buffer, unsigned length)
{
    int result;
    volatile int count; /* DOS byte count survives the in-place conversion. */
    unsigned total;
    DescriptorMode mode;

    mode.word = __IOMode(fd);
    if (!mode.word) {
        __set_errno(4);
        return -1;
    }
    if (!(mode.word & MODE_READ)) {
        __set_errno(6);
        return -1;
    }
    if (mode.word & MODE_BINARY) {
        unsigned status;
        dos_prepare(fd, buffer, length);
        result = dos_read(0x3f);
        status = in_edi(result);
        total = result;
        if (result < 0)
            return __set_errno_dos((unsigned short)status);
    } else {
        unsigned remaining = length;
        total = 0;
        do {
            unsigned index, copied, status;
            unsigned char *cursor, *limit;

            dos_prepare(fd, buffer, remaining);
            result = dos_read(0x3f);
            status = in_ebx(result);
            count = result;
            if (result < 0)
                return __set_errno_dos((unsigned short)status);
            if (result == 0)
                break;

            /* Compact text in place. Each read may discard carriage returns. */
            index = in_edi(0);
            copied = 0;
            cursor = buffer;
            limit = buffer + status;
            goto check_byte;
translate_byte:
            {
                unsigned c = *cursor;
                if (c == DOS_EOF) {
                    /* Undo the read-ahead past the first Ctrl-Z. */
                    lseek(fd, (long)(in_edi(index) - count + 1), 1);
                    return total;
                }
                if (c != '\r') {
                    ++total;
                    buffer[copied++] = *cursor;
                }
                ++cursor;
                ++index;
            }
check_byte:
            if (cursor < limit)
                goto translate_byte;
            remaining -= copied;
            buffer += copied;
            if (mode.bytes[1] & DEVICE)
                break;
        } while (remaining);
    }
    return total;
}
