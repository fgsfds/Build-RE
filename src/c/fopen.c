/* Watcom DOS streams adapted from Deer-RE 15ef119 and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md. */
#include "rtstream.h"

enum {
    MODE_READ = 1, MODE_WRITE = 2,
    MODE_UPDATE = MODE_READ | MODE_WRITE,
    MODE_BINARY = 0x40, MODE_APPEND = 0x80,
    DOS_WRITE = 1, DOS_READ_WRITE = 2,
    DOS_APPEND = 0x10, DOS_CREATE = 0x20, DOS_TRUNCATE = 0x40,
    READ_WRITE_PERMISSIONS = 0x180,
    BINARY_FILE = 0x200, TEXT_FILE = 0x100
};
extern unsigned _fmode;
extern int tolower(int);
extern void __set_errno(int);
extern int sopen(const char *, int, int, ...);
extern void __chktty(RuntimeStream *);
extern int fseek(RuntimeStream *, long, int);

/* Exhumed compares promoted bytes. The earlier library compares AL,
 * CL and the mode bytes directly. */
#ifdef RELEASE_EU
#define MODE_CHAR(c) ((int)(c))
#else
#define MODE_CHAR(c) (c)
#endif

unsigned __open_flags(const char *mode)
{
#ifdef RELEASE_EU
    unsigned flags = 0, update, binary;
#else
    unsigned update, flags = 0, binary;
#endif
    unsigned char first = tolower(mode[0]);
    if (MODE_CHAR(first) != 'r' && MODE_CHAR(first) != 'w' && MODE_CHAR(first) != 'a') {
        __set_errno(9);
        return 0;
    }
    update = flags;
    update |= MODE_UPDATE;
    if (MODE_CHAR(mode[1]) == '+') {
        flags = update;
        binary = update | MODE_BINARY;
        if (MODE_CHAR(mode[2]) == 'b' || (MODE_CHAR(mode[2]) != 't' && _fmode == BINARY_FILE))
            flags = binary;
    } else if (MODE_CHAR(mode[1]) == 'b') {
        flags |= MODE_BINARY;
        if (MODE_CHAR(mode[2]) == '+')
            flags |= MODE_UPDATE;
    } else if (MODE_CHAR(mode[1]) == 't') {
        if (MODE_CHAR(mode[2]) == '+')
            flags = update;
    } else if (_fmode == BINARY_FILE) {
        flags |= MODE_BINARY;
    }
    if (MODE_CHAR(first) == 'w')
        flags |= MODE_WRITE;
    else if (MODE_CHAR(first) == 'a')
        flags |= MODE_WRITE | MODE_APPEND;
    else
        flags |= MODE_READ;
    return flags;
}

/* Exhumed validates the mode before allocating or closing the stream.
 * The other releases parse the mode here and pass four arguments. */
#ifdef RELEASE_EU
#define OPEN_BITS flags
#define APPENDING (flags & MODE_APPEND)
static RuntimeStream *__doopen(const char *path, char first, unsigned flags,
#else
#define OPEN_BITS stream->flags.word
#define APPENDING (first == 'a')
static RuntimeStream *__doopen(const char *path, const char *mode,
#endif
                               int sharing, RuntimeStream *stream)
{
#ifndef RELEASE_EU
    unsigned char first;
#endif
    int access;
    stream->flags.word &= ~MODE_UPDATE;
#ifdef RELEASE_EU
    stream->flags.word |= flags;
    if ((unsigned)(unsigned char)tolower(first) == 'r') {
#else
    stream->flags.word |= __open_flags(mode);
    first = tolower(mode[0]);
    if (first == 'r') {
#endif
        access = 0;
        if (OPEN_BITS & MODE_WRITE)
            access = DOS_READ_WRITE;
        if (OPEN_BITS & MODE_BINARY)
            access |= BINARY_FILE;
        else
            access |= TEXT_FILE;
        stream->descriptor = sopen(path, access, sharing, 0);
    } else {
        access = (OPEN_BITS & MODE_READ) ? DOS_CREATE | DOS_READ_WRITE : DOS_CREATE | DOS_WRITE;
        if (APPENDING)
            access |= DOS_APPEND;
        else
            access |= DOS_TRUNCATE;
        if (OPEN_BITS & MODE_BINARY)
            access |= BINARY_FILE;
        else
            access |= TEXT_FILE;
        stream->descriptor = sopen(path, access, sharing, READ_WRITE_PERMISSIONS);
    }
    if (stream->descriptor == -1) {
        __freefp(stream);
        return 0;
    }
    stream->buffered = 0;
    stream->buffer = 0;
    stream->capacity = 0;
    if (APPENDING)
        fseek(stream, 0, 2);
    __chktty(stream);
    return stream;
}

#undef OPEN_BITS
#undef APPENDING

#ifndef RELEASE_EU
/* Keep the slot and list candidate in their original argument registers. */
extern RuntimeStream *open_slot(RuntimeStream *);
#pragma aux open_slot = "" parm nomemory [ecx] value [ecx] modify exact [];
extern RuntimeStream *open_candidate(RuntimeStream *);
#pragma aux open_candidate = "" parm nomemory [edx] value [edx] modify exact [];
#endif

RuntimeStream *_fsopen(const char *path, const char *mode, int sharing)
{
    RuntimeStream *stream;
#ifdef RELEASE_EU
    unsigned flags = __open_flags(mode);
    if (!flags)
        return 0;
    stream = __allocfp(0);
    if (stream)
        stream = __doopen(path, mode[0], flags, sharing, stream);
    return stream;
#else
    stream = open_slot(__allocfp(0));
    if (stream)
        return __doopen(path, mode, sharing, stream);
    return 0;
#endif
}

RuntimeStream *fopen(const char *path, const char *mode)
{
    return _fsopen(path, mode, 0);
}

static RuntimeStream *close_file(RuntimeStream *stream)
{
    StreamLink *link, **slot, *next;
    for (link = __OpenStreams; ; link = link->next) {
        RuntimeStream *candidate;
        if (!link)
            break;
        candidate = link->stream;
        if (stream == candidate) {
            if (candidate->flags.word & MODE_UPDATE)
#ifdef RELEASE_EU
                __doclose(stream, 1);
#else
                __doclose(open_candidate(candidate), 1);
#endif
            return stream;
        }
    }
    /* freopen can reactivate an entry that has already been closed. */
    for (slot = &__ClosedStreams; ; slot = &link->next) {
        link = *slot;
        if (!link)
            break;
        if (stream == link->stream) {
            *slot = link->next;
            next = __OpenStreams;
            __OpenStreams = link;
            link->next = next;
            return stream;
        }
    }
    __set_errno(4);
    return 0;
}

RuntimeStream *freopen(const char *path, const char *mode, RuntimeStream *stream)
{
#ifdef RELEASE_EU
    unsigned flags = __open_flags(mode);
    if (!flags)
        return 0;
    stream = close_file(stream);
    if (stream) {
        stream->flags.word &= HEAP_OWNED;
        stream = __doopen(path, mode[0], flags, 0, stream);
    }
    return stream;
#else
    stream = open_slot(close_file(stream));
    if (stream) {
        stream->flags.word &= HEAP_OWNED;
        return __doopen(path, mode, 0, stream);
    }
    return 0;
#endif
}
