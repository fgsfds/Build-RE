/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtstream.h"

extern unsigned getpid(void);
extern int __flush(RuntimeStream *);
extern long ftell(RuntimeStream *);
extern long lseek(int, long, int);
extern int __close(int);
extern void free(void *);
extern int remove(const char *);

int fclose(RuntimeStream *stream)
{
    StreamLink *link;
    for (link = __OpenStreams; ; link = link->next) {
        if (!link)
            return -1;
        if (stream == link->stream)
            break;
    }
    return __shutdown_stream(stream, 1);
}

int __shutdown_stream(RuntimeStream *stream, int close_descriptor)
{
    int status = __doclose(stream, close_descriptor);
    __freefp(stream);
    return status;
}

static int __hex(int digit)
{
    digit += '0';
    if (digit > '9')
        digit += 'a' - '9' - 1;
    return digit;
}

void __MkTmpFile(char *name, int suffix)
{
    unsigned pid = getpid();
    char *cursor, *base;
    name[0] = 't';
    cursor = name + 4;
    base = name;
    do {
        *cursor-- = __hex(pid & 15);
        pid >>= 4;
    } while (cursor != base);
    name[5] = '_';
    name[6] = __hex((suffix >> 4) & 15);
    name[7] = __hex(suffix & 15);
    name[8] = '.';
    name[9] = 't';
    name[10] = 'm';
    name[11] = 'p';
    name[12] = 0;
}

int __doclose(RuntimeStream *stream, int close_descriptor)
{
    char temporary_name[16];
    long position;
    int status;
    if (!stream->flags.word)
        return -1;
    status = 0;
    if (stream->flags.bytes[1] & 0x10)
        status = __flush(stream);
    /* Undo read-ahead even when the descriptor will stay open. */
    position = ftell(stream);
    if (position != -1)
        lseek(stream->descriptor, position, 0);
    if (close_descriptor)
        status |= __close(stream->descriptor);
    if (stream->flags.bytes[0] & 8) {
        free(stream->buffer);
        stream->buffer = 0;
    }
    if (stream->flags.bytes[1] & 8) {
        __MkTmpFile(temporary_name, stream->inline_buffer[1]);
        remove(temporary_name);
    }
    return status;
}
