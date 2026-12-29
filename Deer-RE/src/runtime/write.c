/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtmode.h"
#include "rtwrite.h"

extern unsigned length_in_ecx(unsigned);
#pragma aux length_in_ecx = parm [ecx] value [ecx] modify exact [];
extern unsigned in_esi(unsigned);
#pragma aux in_esi = parm [esi] value [esi] modify exact [];
extern unsigned in_edi(unsigned);
#pragma aux in_edi = parm [edi] value [edi] modify exact [];

/* DOS reports failure in carry. Rotate it into the sign bit. */
#pragma aux dos_seek = "int 21h" "rcl dx,1" "ror dx,1" parm [ebx] [edx] [ecx] value [edx] modify exact [eax edx];
#pragma aux dos_write = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [ebx] [edx] [ecx] value [eax] modify [eax];

extern unsigned stackavail(void);
extern void __STKOVERFLOW(void);
extern void *reserve_buffer(unsigned);
#pragma aux reserve_buffer = "sub esp,eax" parm nomemory [eax] value [esp] modify exact nomemory [esp];

/* Flush immediately after either output byte fills the buffer.
 * A failed or short write returns here with the same count as CLIB. */
#define FLUSH_FULL_CHUNK()                                                  \
    do {                                                                    \
        frame.status.result = dos_write(0x40, fd, frame.chunk, capacity);   \
        written = frame.status.result;                                      \
        if (frame.status.result < 0)                                        \
            return __set_errno_dos(frame.status.low);                       \
        if (written != capacity) {                                          \
            __set_errno(12);                                                \
            return frame.done + written;                                    \
        }                                                                   \
        frame.done = frame.i;                                               \
        used = 0;                                                           \
    } while (0)

long write(int fd, const void *buffer, unsigned count)
{
    /* Keep locals in the original EBP frame above the translation buffer. */
    struct {
        unsigned done; /* Source bytes covered by successful flushes. */
        DescriptorMode mode;
        unsigned char *chunk;
        DosStatus status;
        const unsigned char *cursor;
        unsigned i;
    } frame;

    unsigned written;

    frame.mode.word = __IOMode(fd);
    if (!frame.mode.word) {
        __set_errno(4);
        return -1;
    }
    if (!(frame.mode.word & MODE_WRITE)) {
        __set_errno(6);
        return -1;
    }
    if (frame.mode.word & MODE_APPEND) {
        SEEK_TO_END(fd, frame.status);
        if (frame.status.result < 0)
            return __set_errno_dos(frame.status.low);
    }
    if (frame.mode.bytes[0] & MODE_BINARY) {
        frame.status.result = dos_write(0x40, fd, buffer, count);
        written = frame.status.result;
        if (frame.status.result < 0)
            return __set_errno_dos(frame.status.low);
        if (written != count) {
            __set_errno(12);
            count = in_esi(written);
        }
    } else {
        unsigned capacity, available, used;

        /* Reserve 48 bytes of stack beyond the translation buffer. */
        available = stackavail();
        if (available < 176)
            __STKOVERFLOW();
        capacity = 512;
        if (available < 560)
            capacity = 128;
        frame.chunk = reserve_buffer((capacity + 3) & ~3U);
        frame.i = 0;
        used = 0;
        frame.done = 0;
        frame.cursor = buffer;

        /* An inserted CR can fill a chunk before the original LF. */
        while (frame.i < count) {
            if ((int)*frame.cursor == '\n') {
                frame.chunk[used] = '\r';
                ++used;
                if (used == capacity)
                    FLUSH_FULL_CHUNK();
            }
            frame.chunk[used] = *frame.cursor;
            ++frame.cursor;
            ++frame.i;
            ++used;
            if (used == capacity)
                FLUSH_FULL_CHUNK();
        }

        if (used) {
            frame.status.result = dos_write(0x40, fd, frame.chunk, length_in_ecx(used));
            written = frame.status.result;
            if (frame.status.result < 0)
                return __set_errno_dos(frame.status.low);
            if (written != used) {
                __set_errno(12);
                return frame.done + in_edi(written);
            }
        }
    }
    return count;
}
