#include "rtstream.h"

extern unsigned char in_ah(unsigned char);
#pragma aux in_ah = parm nomemory [ah] value [ah] modify exact [];
extern unsigned char in_dh(unsigned char);
#pragma aux in_dh = parm nomemory [dh] value [dh] modify exact [];
extern unsigned char in_al(unsigned char);
#pragma aux in_al = parm nomemory [al] value [al] modify exact [];
extern unsigned char in_dl(unsigned char);
#pragma aux in_dl = parm nomemory [dl] value [dl] modify exact [];
extern const char * in_ecx(const char *);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact [];

extern int fputc(int, RuntimeStream *);
extern void __ioalloc(RuntimeStream *);
extern int __flush(RuntimeStream *);

int fputs(const char *text, RuntimeStream *stream)
{
    const char *start;
    int saved, result;
    text = in_ecx(text);
    if (!stream->buffer)
        __ioalloc(stream);
    /* Use line buffering for this write to an unbuffered stream.
     * Restore the mode even if the character write failed. */
    saved = 0;
    if (stream->flags.bytes[1] & 4) {
        stream->flags.bytes[1] = in_dh(in_dl(stream->flags.bytes[1] & ~6) | 2);
        saved = 1;
    }
    start = text;
    result = 0;
    for (;;) {
        int c = *text;
        if (!c)
            break;
        ++text;
        if (fputc(c, stream) == -1) {
            result = -1;
            break;
        }
    }
    if (saved) {
        stream->flags.bytes[1] = in_ah(in_al(stream->flags.bytes[1] & ~6) | 4);
        if (!result)
            result = __flush(stream);
    }
    if (!result)
        result = text - start;
    return result;
}
