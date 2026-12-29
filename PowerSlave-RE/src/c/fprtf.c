/* Watcom DOS runtime adapted from Deer-RE 0562f2d. See docs/C-RESTORATION-PROGRESS.md. */
#include "rtstream.h"
#include "rtput.h"

extern int fputc(int, RuntimeStream *);
extern void __ioalloc(RuntimeStream *);
extern int __flush(RuntimeStream *);

static void file_putc(FormatState *out, int c)
{
    fputc(c, (RuntimeStream *)out->destination);
    ++out->count;
}

extern unsigned char in_ch(unsigned char);
#pragma aux in_ch = "" parm nomemory [ch] value [ch] modify exact [];

extern unsigned char in_al(unsigned char);
#pragma aux in_al = "" parm nomemory [al] value [al] modify exact [];

extern unsigned char in_ah(unsigned char);
#pragma aux in_ah = "" parm nomemory [ah] value [ah] modify exact [];

extern unsigned char in_bl(unsigned char);
#pragma aux in_bl = "" parm nomemory [bl] value [bl] modify exact [];

int __fprtf(RuntimeStream *stream, const char *format, char **args)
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
#ifdef RELEASE_EU
        stream->flags.bytes[1] = in_al(in_ch(stream->flags.bytes[1] & ~5)) | 1;
#else
        stream->flags.bytes[1] = in_ch(stream->flags.bytes[1] & ~5);
        stream->flags.bytes[1] = in_al(stream->flags.bytes[1]) | 1;
#endif
        buffered = 1;
    }
    result = __prtf(stream, format, args, file_putc);
    if (buffered) {
#ifdef RELEASE_EU
        stream->flags.bytes[1] = in_bl(in_ah(stream->flags.bytes[1] & ~5) | 4);
#else
        stream->flags.bytes[1] = in_ah(stream->flags.bytes[1] & ~5);
        stream->flags.bytes[1] = in_bl(stream->flags.bytes[1]) | 4;
#endif
        __flush(stream);
    }
    if (stream->flags.word & 0x20)
        result = -1;
    stream->flags.word |= saved;
    return result;
}
