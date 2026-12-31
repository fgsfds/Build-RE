#include "rtstream.h"

extern int set_errno(int);
#ifdef FATE_CRT_MEMBER
#pragma aux set_errno "__set_errno_" modify exact [eax];
#else
#pragma aux set_errno modify exact [eax];
#endif
extern unsigned char *allocate_stream_buffer(RuntimeStream *);
#ifdef FATE_CRT_MEMBER
#pragma aux allocate_stream_buffer "__ioalloc_" modify exact [eax];
#else
#pragma aux allocate_stream_buffer modify exact [eax];
#endif
extern int flush_stream(RuntimeStream *);
#ifdef FATE_CRT_MEMBER
#pragma aux flush_stream "__flush_" modify exact [eax];
#else
#pragma aux flush_stream modify exact [eax];
#endif

/* These register constraints emit no code. */
extern unsigned char flags_in_al(unsigned char);
#pragma aux flags_in_al = parm [al] value [al] modify exact [];
extern unsigned value_in_edi(unsigned);
#pragma aux value_in_edi = parm [edi] value [edi] modify exact [];
extern int pending_character(void);
#pragma aux pending_character = value [ebx] modify exact [];
extern long count_in_esi(long);
#pragma aux count_in_esi = parm [esi] value [esi] modify exact [];
extern unsigned char *next_in_esi(unsigned char *);
#pragma aux next_in_esi = parm [esi] value [esi] modify exact [];
extern unsigned char *next_in_eax(unsigned char *);
#pragma aux next_in_eax = parm [eax] value [eax] modify exact [];

extern void character_in_ebx(int);
#pragma aux character_in_ebx = "" parm [ebx] modify exact [];

/* Keep the CR slot, pending character and updated pointer live until the
 * count is ready to store. Watcom uses EBP for the capacity comparison. */
extern long cr_count(long, unsigned char *, int, unsigned char *);
#pragma aux cr_count = "" parm [edi] [eax] [ebx] [esi] value [edi] modify exact [];

int fputc(int, RuntimeStream *);
#pragma aux fputc modify exact [eax edx];
int fputc(int character, RuntimeStream *stream)
{
    unsigned flush_mask;
    long count;
    int result;

    character_in_ebx(character);
    if (!(stream->flags.bytes[0] & 2)) {
        set_errno(4);
        stream->flags.bytes[0] |= 0x20;
write_error:
        result = -1;
        goto done;
    }
    if (stream->buffer == 0)
        allocate_stream_buffer(stream);

    flush_mask = 0x400;
    /* Text streams expand LF to CRLF. The inserted CR may fill the buffer. */
    if (pending_character() == 10) {
        unsigned char flags = flags_in_al(stream->flags.bytes[0]);
        flush_mask = 0x600;
        if (!(flags & 0x40)) {
            unsigned char *next;
            unsigned char *slot;
            unsigned capacity;
            *(volatile unsigned char *)&stream->flags.bytes[1] |= 0x10;
            slot = stream->next;
            *slot = 13;
            next = next_in_esi(*(unsigned char *volatile *)&stream->next);
            next = next_in_esi(next + 1);
            count = (long)value_in_edi(stream->buffered);
            *(unsigned char *volatile *)&stream->next = next;
            count = (long)value_in_edi(count + 1);
            capacity = stream->capacity;
            count = cr_count(count, slot, pending_character(), next);
            stream->buffered = count;
            if (count == capacity && flush_stream(stream) != 0)
                goto write_error;
        }
    }

    *(volatile unsigned char *)&stream->flags.bytes[1] |= 0x10;
    *stream->next = (unsigned char)pending_character();
    {
        unsigned char *next = next_in_eax(*(unsigned char *volatile *)&stream->next);
        unsigned flags;
        next = next_in_eax(next + 1);
        count = count_in_esi(stream->buffered);
        *(unsigned char *volatile *)&stream->next = next;
        count = count_in_esi(count + 1);
        flags = value_in_edi(stream->flags.word);
        stream->buffered = count;
        if ((flush_mask & flags) || count == stream->capacity) {
            if (flush_stream(stream) != 0)
                goto write_error;
        }
    }
    result = (unsigned char)pending_character();
done:
    return result;
}
