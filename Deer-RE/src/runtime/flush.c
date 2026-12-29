/* Adapted from Fate-RE with the DOS short-write retry loop from Deer. */
#include "rtstream.h"

extern void *buffer_in_ebx(void *);
#pragma aux buffer_in_ebx = parm [ebx] value [ebx] modify exact [];

extern int set_errno(int);
#pragma aux set_errno "__set_errno_" modify exact [eax];
extern long write_stream_descriptor(int, const void *, unsigned);
#pragma aux write_stream_descriptor "__qwrite_" modify exact [eax ebx edx];
extern long lseek(int, long, int);
#pragma aux lseek modify exact [eax edx ebx];

/* Keep the original byte registers for each flag update. */
extern unsigned char in_ah(unsigned char);
#pragma aux in_ah = parm [ah] value [ah] modify exact [];
extern unsigned char in_al(unsigned char);
#pragma aux in_al = parm [al] value [al] modify exact [];
extern unsigned char in_bh(unsigned char);
#pragma aux in_bh = parm [bh] value [bh] modify exact [];
extern unsigned char in_bl(unsigned char);
#pragma aux in_bl = parm [bl] value [bl] modify exact [];

int flush_stream(RuntimeStream *);
#pragma aux flush_stream "__flush_" modify exact [eax];

int flush_stream(RuntimeStream *stream)
{
    long result, status;
    unsigned long cursor, remaining;
    unsigned char mode, flags;
    void *buffer;

    mode = in_ah(stream->flags.bytes[1]);
    result = 0;
    if (mode & 0x10) {
        /* Retry short writes until the buffer is empty. A zero write is an error. */
        mode = in_bh(stream->flags.bytes[1]);
        mode = in_bh(mode & ~0x10);
        flags = in_al(stream->flags.bytes[0]);
        stream->flags.bytes[1] = mode;
        if (!(flags & 2))
            goto reset;
        buffer = buffer_in_ebx(stream->buffer);
        if (!buffer)
            goto reset;
        /* The loop also updates the address and count after a failed write.
         * Use unsigned arithmetic for that last step. The error stops the retry. */
        cursor = (unsigned long)buffer_in_ebx(buffer);
        remaining = stream->buffered;
        while (remaining && !result) {
            long written;
            status = write_stream_descriptor(stream->descriptor, (void *)cursor, remaining);
            written = status;
            if (status == -1) {
                flags = in_bl(stream->flags.bytes[0]);
                flags = in_bl(flags | 0x20);
                result = status;
                stream->flags.bytes[0] = flags;
            } else if (!status) {
                set_errno(12);
                flags = in_ah(stream->flags.bytes[0]);
                flags = in_ah(flags | 0x20);
                result = -1;
                stream->flags.bytes[0] = flags;
            }
            cursor += written;
            remaining -= written;
        }
    } else {
        /* Rewind past unread bytes unless the descriptor is a device. */
        if (!stream->buffer)
            goto reset;
        stream->flags.bytes[0] &= ~0x10;
        if (*(volatile unsigned char *)&stream->flags.bytes[1] & 0x20)
            goto reset;
        status = stream->buffered;
        if (status) {
            long offset;
            int origin;
            offset = status;
            origin = 1;
            offset = -offset;
            status = lseek(stream->descriptor, offset, origin);
        }
        if (status != -1)
            goto reset;
        flags = in_bl(stream->flags.bytes[0]);
        flags = in_bl(flags | 0x20);
        result = status;
        stream->flags.bytes[0] = flags;
    }
reset:
    buffer = stream->buffer;
    stream->buffered = 0;
    stream->next = buffer;
    return result;
}
