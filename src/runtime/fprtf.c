#include "rtstream.h"

typedef struct {
    RuntimeStream *stream;
    unsigned state[3];
    int count;
} Output;

extern int fputc(int, RuntimeStream *);
extern void __ioalloc(RuntimeStream *);
extern int __flush(RuntimeStream *);
extern int __prtf(RuntimeStream *, const char *, void *, void (*)(Output *, int));

static void file_putc(Output *out, int c)
{
    fputc(c, out->stream);
    ++out->count;
}

extern unsigned char in_ch(unsigned char);
#pragma aux in_ch = parm nomemory [ch] value [ch] modify exact [];

extern unsigned char in_al(unsigned char);
#pragma aux in_al = parm nomemory [al] value [al] modify exact [];

extern unsigned char in_ah(unsigned char);
#pragma aux in_ah = parm nomemory [ah] value [ah] modify exact [];

extern unsigned char in_bl(unsigned char);
#pragma aux in_bl = parm nomemory [bl] value [bl] modify exact [];

int __fprtf(RuntimeStream *stream, const char *format, void *args)
{
    unsigned saved;
    int buffered;
    int result;

    /* Save EOF and error, then test only errors from this write. */
    saved = stream->flags.word & 0x30;
    stream->flags.word &= ~0x30;
    if (!stream->buffer)
        __ioalloc(stream);
    /* Buffer an unbuffered stream for the duration of this format. */
    buffered = 0;
    if (stream->flags.bytes[1] & 4) {
        stream->flags.bytes[1] = in_al(in_ch(stream->flags.bytes[1] & ~5)) | 1;
        buffered = 1;
    }
    result = __prtf(stream, format, args, file_putc);
    if (buffered) {
        stream->flags.bytes[1] = in_bl(in_ah(stream->flags.bytes[1] & ~5) | 4);
        __flush(stream);
    }
    if (stream->flags.word & 0x20)
        result = -1;
    stream->flags.word |= saved;
    return result;
}
