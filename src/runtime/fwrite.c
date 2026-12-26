/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtstream.h"

/* The byte counts, buffer cursor and status word have distinct register
 * lifetimes in the direct and buffered paths. These bindings emit no code. */
extern unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm [ebx] value [ebx] modify exact [];

extern int *__get_errno_ptr(void);
#pragma aux __get_errno_ptr modify exact [eax];
extern unsigned char flags_in_dl(unsigned char);
#pragma aux flags_in_dl = parm [dl] value [dl] modify exact [];
extern unsigned in_esi(unsigned);
#pragma aux in_esi = parm [esi] value [esi] modify exact [];

enum {
    STREAM_WRITE = 0x02,
    STREAM_EOF_OR_ERROR = 0x30,
    STREAM_ERROR = 0x20,
    STREAM_BINARY = 0x40,
    BUFFER_UNBUFFERED = 0x01,
    BUFFER_LINE = 0x04,
    BUFFER_DIRTY = 0x10,
    DIRECT_WRITE_BLOCK = 512
};

extern void set_errno(int);
#pragma aux set_errno "__set_errno_" modify exact [eax];
extern unsigned char *allocate_stream_buffer(RuntimeStream *);
#pragma aux allocate_stream_buffer "__ioalloc_" modify exact [eax];
extern long write_stream_descriptor(int, const void *, unsigned);
#pragma aux write_stream_descriptor "__qwrite_" modify exact [eax ebx edx];
extern int flush_stream(RuntimeStream *);
#pragma aux flush_stream "__flush_" modify exact [eax];
extern int fputc(int, RuntimeStream *);
#pragma aux fputc modify exact [eax edx];
extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy);

extern unsigned char *target_in_esi(unsigned char *value);
#pragma aux target_in_esi = parm [esi] value [esi] modify exact [];
extern unsigned in_edi(unsigned value);
#pragma aux in_edi = parm [edi] value [edi] modify exact [];
extern unsigned char mode_in_bh(unsigned char value);
#pragma aux mode_in_bh = parm [bh] value [bh] modify exact [];
extern const unsigned char *source_in_ecx(const unsigned char *value);
#pragma aux source_in_ecx = parm [ecx] value [ecx] modify exact [];
extern unsigned in_edx(unsigned);
#pragma aux in_edx = parm [edx] value [edx] modify exact [];
extern unsigned in_ecx(unsigned);
#pragma aux in_ecx = parm [ecx] value [ecx] modify exact [];

/* Text mode switches line buffering off for the fputc loop. */
extern unsigned char text_mode_cl(unsigned char);
#pragma aux text_mode_cl = parm [cl] value [cl] modify exact [];
extern unsigned char text_mode_ch(unsigned char);
#pragma aux text_mode_ch = parm [ch] value [ch] modify exact [];
extern unsigned char text_mode_al(unsigned char);
#pragma aux text_mode_al = parm [al] value [al] modify exact [];
extern unsigned char text_restore_dh(unsigned char);
#pragma aux text_restore_dh = parm [dh] value [dh] modify exact [];
extern unsigned char text_restore_bl(unsigned char);
#pragma aux text_restore_bl = parm [bl] value [bl] modify exact [];
extern RuntimeStream *text_stream_eax(RuntimeStream *);
#pragma aux text_stream_eax = parm [eax] value [eax] modify exact [];
extern unsigned in_eax(unsigned);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];

unsigned write_items(const unsigned char *, unsigned, unsigned, RuntimeStream *);
#pragma aux write_items "fwrite_" modify exact [eax ebx ecx edx];

unsigned write_items(const unsigned char *next, unsigned size, unsigned count,
                     RuntimeStream *stream)
{
    unsigned requested;

    struct {
        unsigned long saved_status;
        unsigned written;
        unsigned remaining;
    } frame;

    unsigned chunk;

    if (!(stream->flags.bytes[0] & STREAM_WRITE)) {
        set_errno(4);
        *(volatile unsigned char *)&stream->flags.bytes[0] |= STREAM_ERROR;
        return 0;
    }

    requested = count * size;
    if (requested == 0)
        return requested;
    if (!stream->buffer)
        allocate_stream_buffer(stream);
    {
        unsigned saved = in_eax(stream->flags.word);
        unsigned char mode = flags_in_dl(stream->flags.bytes[0]);

        saved &= STREAM_EOF_OR_ERROR;
        mode = flags_in_dl(mode & (unsigned char)~STREAM_EOF_OR_ERROR);
        frame.written = 0;
        frame.saved_status = saved;
        stream->flags.bytes[0] = mode;
    }

    if (stream->flags.bytes[0] & STREAM_BINARY) {
        frame.remaining = requested;
        do {
            if (stream->buffered == 0 && frame.remaining >= stream->capacity) {
                /* A positive short write advances by the actual byte count. */
                unsigned block = frame.remaining & ~(DIRECT_WRITE_BLOCK - 1U);
                if (!block)
                    block = frame.remaining;
                chunk = write_stream_descriptor(stream->descriptor, next, block);
                if (chunk == (unsigned)-1)
                    goto write_error;
                if (chunk == 0) {
                    *__get_errno_ptr() = 12;
write_error:
                    stream->flags.bytes[0] |= STREAM_ERROR;
                }
            } else {
                unsigned remaining;
                chunk = in_edx(stream->capacity) -
                        in_ebx((unsigned)stream->buffered);
                remaining = in_ecx(frame.remaining);
                if (chunk > remaining)
                    chunk = remaining;
                memcpy(stream->next, next, chunk);
                {
                    unsigned buffered = in_edi((unsigned)stream->buffered);
                    unsigned char mode;
                    unsigned char *target;
                    buffered = in_edi(buffered + chunk);
                    mode = mode_in_bh(stream->flags.bytes[1]);
                    *(volatile long *)&stream->buffered = buffered;
                    mode = mode_in_bh(mode | BUFFER_DIRTY);
                    target = stream->next;
                    *(volatile unsigned char *)&stream->flags.bytes[1] = mode;
                    stream->next = target_in_esi(target + chunk);
                }
                if ((unsigned)stream->buffered == stream->capacity ||
                    (stream->flags.bytes[1] & BUFFER_LINE))
                    flush_stream(stream);
            }
            {
                const unsigned char *source = source_in_ecx(next);
                unsigned written = in_esi(frame.written);
                unsigned left = in_edi(frame.remaining);
                /* The -1 error path also reaches the common advance. Use
                 * 32-bit address arithmetic before the error flag ends the loop. */
                source = (const unsigned char *)((unsigned)source + chunk);
                written += chunk;
                next = source;
                frame.written = written;
                frame.remaining = left - chunk;
                if (!frame.remaining)
                    break;
            }
        } while (!(stream->flags.bytes[0] & STREAM_ERROR));
    } else {
        unsigned char mode, unbuffered;
        unsigned line_buffered;
        unsigned written;
        mode = text_mode_cl(*(volatile unsigned char *)&stream->flags.bytes[1]);
        line_buffered = in_edi(0);
        if (mode & BUFFER_LINE) {
            mode = text_mode_ch(mode);
            mode = text_mode_ch(mode & (unsigned char)~(BUFFER_LINE | BUFFER_UNBUFFERED));
            unbuffered = text_mode_al(mode);
            unbuffered = text_mode_al(unbuffered | BUFFER_UNBUFFERED);
            line_buffered = in_edi(1);
            *(volatile unsigned char *)&stream->flags.bytes[1] = unbuffered;
        }
        do {
            const unsigned char *source = next;
            unsigned character = (unsigned)*source;
            ++source;
            next = source;
            fputc((int)character, stream);
            if (*(const volatile unsigned char *)&stream->flags.bytes[0] & STREAM_EOF_OR_ERROR)
                break;
            written = in_ecx(frame.written);
            written = in_ecx(written + 1);
            frame.written = written;
        } while (requested != written);
        if (line_buffered) {
            RuntimeStream *flush_target;
            unsigned char restored;
            mode = text_restore_dh(*(volatile unsigned char *)&stream->flags.bytes[1]);
            mode = text_restore_dh(mode & (unsigned char)~(BUFFER_LINE | BUFFER_UNBUFFERED));
            restored = text_restore_bl(mode);
            restored = text_restore_bl(restored | BUFFER_LINE);
            flush_target = text_stream_eax(stream);
            *(volatile unsigned char *)&stream->flags.bytes[1] = restored;
            flush_stream(flush_target);
        }
    }

    /* An error in this call discards the byte count. Restore prior flags. */
    if (stream->flags.bytes[0] & STREAM_ERROR)
        frame.written = in_edx(0);
    {
        unsigned saved = in_eax(frame.saved_status);
        unsigned divisor = in_ecx(size);
        unsigned status = stream->flags.word;
        status = in_ebx(status | saved);
        saved = in_eax(frame.written);
        stream->flags.word = status;
        return saved / divisor;
    }
}
