/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtstream.h"

extern unsigned char *cursor_in_ecx(unsigned char *);
#pragma aux cursor_in_ecx = parm [ecx] value [ecx] modify exact [];
extern long difference_in_ebx(long);
#pragma aux difference_in_ebx = parm [ebx] value [ebx] modify exact [];
extern long count_in_edi(long);
#pragma aux count_in_edi = parm [edi] value [edi] modify exact [];
extern unsigned char *cursor_in_esi(unsigned char *);
#pragma aux cursor_in_esi = parm [esi] value [esi] modify exact [];
static int seek_within_buffer(long, RuntimeStream *);
#pragma aux seek_within_buffer "__update_buffer_" modify exact [eax edx];

static int seek_within_buffer(long offset, RuntimeStream *stream)
{
    unsigned char *cursor;
    long difference;
    unsigned char *base;
    long count;
    int result;
    stream->flags.bytes[0] &= ~0x10;
    if (offset > stream->buffered)
        goto clear_buffer;
    base = stream->buffer;
    cursor = cursor_in_ecx(stream->next);
    difference = difference_in_ebx(base - cursor);
    if (offset < difference)
        goto clear_buffer;
    count = count_in_edi(stream->buffered);
    cursor = cursor_in_esi(cursor + offset);
    count -= offset;
    *(unsigned char *volatile *)&stream->next = cursor;
    result = 0;
    stream->buffered = count;
    return result;

clear_buffer:
    cursor = stream->buffer;
    stream->buffered = 0;
    stream->next = cursor;
    return 1;
}

extern int set_errno(int);
#pragma aux set_errno "__set_errno_" modify exact [eax];
extern int flush_stream(RuntimeStream *);
#pragma aux flush_stream "__flush_" modify exact [eax];
extern long lseek(int, long, int);
#pragma aux lseek modify exact [eax edx ebx];
extern long tell(int);
#pragma aux tell modify exact [eax];

/* Keep the original calling convention and register allocation. */
extern long offset_in_esi(long);
#pragma aux offset_in_esi = parm [esi] value [esi] modify exact [];
extern long current_offset(void);
#pragma aux current_offset = value [esi] modify exact [];
extern RuntimeStream *stream_in_edx(RuntimeStream *);
#pragma aux stream_in_edx = parm [edx] value [edx] modify exact [];
extern long offset_in_edi(long);
#pragma aux offset_in_edi = parm [edi] value [edi] modify exact [];
extern long position_in_eax(long);
#pragma aux position_in_eax = parm [eax] value [eax] modify exact [];
extern void *buffer_in_eax(void *);
#pragma aux buffer_in_eax = parm [eax] value [eax] modify exact [];
extern unsigned char flag_in_dl(unsigned char);
#pragma aux flag_in_dl = parm [dl] value [dl] modify exact [];
extern int descriptor_in_eax(int);
#pragma aux descriptor_in_eax = parm [eax] value [eax] modify exact [];
int fseek(RuntimeStream *, long, int);
#pragma aux fseek modify exact [eax ebx edx];

int fseek(RuntimeStream *stream, long offset, int origin)
{
    long wanted, status;
    int descriptor;
    unsigned char *buffer;
    unsigned char flags;
    RuntimeStream *seek_buffer;

    /* ESI retains the adjusted offset across the flush and seek paths. */
    offset = offset_in_esi(offset);
    if (!(stream->flags.bytes[0] & 6))
        goto read_stream;
    /* Flush pending output before moving the underlying descriptor. */
    if (stream->flags.bytes[1] & 0x10) {
        if (!flush_stream(stream))
            goto seek_descriptor;
        if (origin || current_offset() >= 0)
            goto return_error;
invalid_seek:
        set_errno(9);
return_error:
        return -1;
    }

    if (origin == 1)
        offset = offset_in_esi(offset - stream->buffered);
    buffer = buffer_in_eax(stream->buffer);
    stream->buffered = 0;
    *(unsigned char *volatile *)&stream->next = buffer;
seek_descriptor:
    stream->flags.bytes[0] &= 0xeb;
    status = lseek(stream->descriptor, current_offset(), origin);
    if (status != -1)
        goto success;
    return status;

read_stream:
    switch (origin) {
        case 0:
            goto seek_set;
        case 1:
            goto seek_cur;
        case 2:
            goto seek_end;
        default:
            goto invalid_seek;
    }

seek_cur:
    /* A read-only stream can move within its existing buffer. */
    seek_buffer = stream_in_edx(stream);
    wanted = position_in_eax(offset);
    status = offset_in_edi(stream->buffered);
    if (!seek_within_buffer(wanted, seek_buffer))
        goto success;
    wanted = offset;
    descriptor = descriptor_in_eax(stream->descriptor);
    wanted = wanted - status;
    status = lseek(descriptor, wanted, origin);
    if (status != -1)
        goto success;
    return status;

seek_set:
    status = position_in_eax(tell(stream->descriptor));
    wanted = stream->buffered;
    offset_in_edi(offset);
    status = position_in_eax(status - wanted);
    wanted = offset_in_edi(offset - status);
    if (!seek_within_buffer(wanted, stream))
        goto success;
    status = lseek(stream->descriptor, offset, origin);
    if (status != -1)
        goto success;
    return status;

seek_end:
    buffer = buffer_in_eax(stream->buffer);
    flags = flag_in_dl(stream->flags.bytes[0]);
    *(unsigned char *volatile *)&stream->next = buffer;
    flags = flag_in_dl(flags & 0xef);
    descriptor = descriptor_in_eax(stream->descriptor);
    stream->flags.bytes[0] = flags;
    wanted = offset;
    stream->buffered = 0;
    status = lseek(descriptor, wanted, origin);
    if (status == -1)
        return status;
success:
    return 0;
}
