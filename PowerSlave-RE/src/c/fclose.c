/* Watcom DOS streams adapted from Deer-RE 15ef119 and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md. */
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
#ifndef RELEASE_EU
    RuntimeStream *candidate;
#endif
    for (link = __OpenStreams; ; link = link->next) {
        if (!link)
            return -1;
#ifdef RELEASE_EU
        if (stream == link->stream)
#else
        candidate = link->stream;
        if (stream == candidate)
#endif
            break;
    }
#ifdef RELEASE_EU
    return __shutdown_stream(stream, 1);
#else
    return __shutdown_stream(candidate, 1);
#endif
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

#ifndef RELEASE_EU
/* Both the digit column and the seek offset are carried in EDX. */
extern long file_position(long);
#pragma aux file_position = "" parm nomemory [edx] value [edx] modify exact [];
extern int last_pid_digit(int);
#pragma aux last_pid_digit = "" parm nomemory [edx] value [edx] modify exact [];
#else
#define file_position(n) (n)
#endif

void __MkTmpFile(char *name, int suffix)
{
    unsigned pid = getpid();
    char *cursor, *base;
#ifdef RELEASE_EU
    name[0] = 't';
    cursor = name + 4;
    base = name;
#else
    base = name;
    name[0] = 't';
    cursor = name + last_pid_digit(4);
#endif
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
    position = file_position(ftell(stream));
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
