/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtstream.h"

extern unsigned char *buffer_in_edx(unsigned char *);
#pragma aux buffer_in_edx = parm [edx] value [edx] modify exact [];
extern unsigned long flag_word_in_eax(unsigned long);
#pragma aux flag_word_in_eax = parm [eax] value [eax] modify exact [];
extern unsigned char flag_in_dh(unsigned char);
#pragma aux flag_in_dh = parm [dh] value [dh] modify exact [];
extern unsigned char flag_in_bh(unsigned char);
#pragma aux flag_in_bh = parm [bh] value [bh] modify exact [];

extern int set_errno(int);
#pragma aux set_errno "__set_errno_" modify exact [eax];
extern int refill_and_get_character(RuntimeStream *);
#pragma aux refill_and_get_character "__filbuf_" modify exact [eax];

/* Register constraints for the two inlined buffer reads and the flag updates. */
extern long count_in_ebx(long);
#pragma aux count_in_ebx = parm [ebx] value [ebx] modify exact [];
extern long count_in_esi(long);
#pragma aux count_in_esi = parm [esi] value [esi] modify exact [];
extern unsigned char *next_in_ebx(unsigned char *);
#pragma aux next_in_ebx = parm [ebx] value [ebx] modify exact [];
extern unsigned byte_in_eax(unsigned char);
#pragma aux byte_in_eax = parm [al] value [eax] modify exact [];
extern unsigned char low_flag_in_bl(unsigned char);
#pragma aux low_flag_in_bl = parm [bl] value [bl] modify exact [];
extern unsigned char low_flag_in_cl(unsigned char);
#pragma aux low_flag_in_cl = parm [cl] value [cl] modify exact [];

#define READ_CHARACTER(keep_count)                                                             \
    do {                                                                                       \
        long count = keep_count(stream->buffered);                                             \
        count = keep_count(count - 1);                                                         \
        stream->buffered = count;                                                              \
        if (count < 0) {                                                                       \
            character = refill_and_get_character(stream);                                      \
        } else {                                                                               \
            unsigned char *next = next_in_ebx(stream->next);                                   \
            unsigned byte = byte_in_eax(*next);                                                \
            next = next_in_ebx(next + 1);                                                      \
            character = byte & 0xff;                                                           \
            stream->next = next;                                                               \
        }                                                                                      \
    } while (0)

/* Let Watcom reuse the argument register once the access check is done. */
extern void release_incoming_register(void);
#pragma aux release_incoming_register = modify exact [eax];

int fgetc(RuntimeStream *);
#pragma aux fgetc modify exact [eax];

int fgetc(RuntimeStream *stream)
{
    int character;

    if (!(stream->flags.bytes[0] & 1)) {
        unsigned char flags;
        set_errno(4);
        release_incoming_register();
        flags = low_flag_in_bl(stream->flags.bytes[0]);
        flags = low_flag_in_bl(flags | 0x20);
        character = -1;
        stream->flags.bytes[0] = flags;
    } else {
        release_incoming_register();
        READ_CHARACTER(count_in_ebx);
    }
    /* Text streams consume a following byte after CR and treat Ctrl-Z as EOF. */
    if (!(stream->flags.bytes[0] & 0x40)) {
        if (character == 13)
            READ_CHARACTER(count_in_esi);
        if (character == 26) {
            unsigned char flags = low_flag_in_cl(stream->flags.bytes[0]);
            flags = low_flag_in_cl(flags | 0x10);
            character = -1;
            stream->flags.bytes[0] = flags;
        }
    }
    return character;
}

extern long fill_buffer(RuntimeStream *);
#pragma aux fill_buffer "__fill_buffer_" modify exact [eax];
extern unsigned char *cursor_in_ecx(unsigned char *);
#pragma aux cursor_in_ecx = parm [ecx] value [ecx] modify exact [];

int refill_and_get_character(RuntimeStream *stream)
{
    long count;
    unsigned char *next;
    if (!fill_buffer(stream))
        return -1;
    count = count_in_ebx(stream->buffered);
    next = cursor_in_ecx(stream->next);
    count = count_in_ebx(count - 1);
    next = cursor_in_ecx(next + 1);
    stream->buffered = count;
    stream->next = next;
    return next[-1] & 0xff;
}

extern unsigned char *allocate_stream_buffer(RuntimeStream *);
#pragma aux allocate_stream_buffer "__ioalloc_" modify exact [eax];
extern int flush_matching_streams(unsigned long);
#pragma aux flush_matching_streams "__flushall_" modify exact [eax];
extern int read_console_character(void);
#pragma aux read_console_character "getche_" modify exact [eax];
extern long read_descriptor_raw(int, void *, unsigned);
#pragma aux read_descriptor_raw "__qread_" modify exact [eax ebx edx];

extern unsigned char flag_in_ah(unsigned char);
#pragma aux flag_in_ah = parm [ah] value [ah] modify exact [];

long fill_buffer(RuntimeStream *stream)
{
    unsigned char mode, flags;
    unsigned long word;
    unsigned char *buffer;
    long count, descriptor;
    int ch;

    if (!stream->buffer)
        allocate_stream_buffer(stream);

    mode = flag_in_ah(stream->flags.bytes[1]);
    if ((mode & 0x20) && (mode & 6))
        flush_matching_streams(0x2000UL);

    /* Reset the input cursor and clear the stream pushback flag. */
    buffer = buffer_in_edx(stream->buffer);
    stream->next = buffer;
    flags = flag_in_dh(stream->flags.bytes[0]);
    word = flag_word_in_eax(stream->flags.word);
    flags = flag_in_dh(flags & ~4);
    word = flag_word_in_eax(word & 0x2400);
    stream->flags.bytes[0] = flags;
    if (word == 0x2400) {
        descriptor = count_in_ebx(stream->descriptor);
        if (!descriptor) {
            stream->buffered = descriptor;
            if ((ch = read_console_character()) != -1) {
                buffer = stream->next;
                *buffer = (unsigned char)ch;
                stream->buffered = 1;
            }
            goto check_count;
        }
    }

    if (stream->flags.bytes[1] & 4)
        count = count_in_ebx(1);
    else
        count = count_in_ebx(stream->capacity);
    stream->buffered = read_descriptor_raw(stream->descriptor, stream->next, count);

check_count:
    count = count_in_esi(stream->buffered);
    if (count > 0)
        goto done;
    if (!count) {
        stream->flags.bytes[0] |= 0x10;
        goto done;
    }
    flags = flag_in_bh(stream->flags.bytes[0]);
    *(volatile long *)&stream->buffered = 0;
    flags = flag_in_bh(flags | 0x20);
    stream->flags.bytes[0] = flags;
done:
    return stream->buffered;
}
