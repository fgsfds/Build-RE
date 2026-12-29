/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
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

unsigned __open_flags(const char *mode)
{
    unsigned flags = 0, update, binary;
    unsigned char first = tolower(mode[0]);
    if ((int)first != 'r' && (int)first != 'w' && (int)first != 'a') {
        __set_errno(9);
        return 0;
    }
    update = flags;
    update |= MODE_UPDATE;
    if ((int)mode[1] == '+') {
        flags = update;
        binary = update | MODE_BINARY;
        if ((int)mode[2] == 'b' || ((int)mode[2] != 't' && _fmode == BINARY_FILE))
            flags = binary;
    } else if ((int)mode[1] == 'b') {
        flags |= MODE_BINARY;
        if ((int)mode[2] == '+')
            flags |= MODE_UPDATE;
    } else if ((int)mode[1] == 't') {
        if ((int)mode[2] == '+')
            flags = update;
    } else if (_fmode == BINARY_FILE) {
        flags |= MODE_BINARY;
    }
    if ((int)first == 'w')
        flags |= MODE_WRITE;
    else if ((int)first == 'a')
        flags |= MODE_WRITE | MODE_APPEND;
    else
        flags |= MODE_READ;
    return flags;
}

static RuntimeStream *__doopen(const char *path, char first, unsigned flags,
                               int sharing, RuntimeStream *stream)
{
    int access;
    stream->flags.word &= ~MODE_UPDATE;
    stream->flags.word |= flags;
    if ((unsigned)(unsigned char)tolower(first) == 'r') {
        access = 0;
        if (flags & MODE_WRITE)
            access = DOS_READ_WRITE;
        if (flags & MODE_BINARY)
            access |= BINARY_FILE;
        else
            access |= TEXT_FILE;
        stream->descriptor = sopen(path, access, sharing, 0);
    } else {
        access = (flags & MODE_READ) ? DOS_CREATE | DOS_READ_WRITE : DOS_CREATE | DOS_WRITE;
        if (flags & MODE_APPEND)
            access |= DOS_APPEND;
        else
            access |= DOS_TRUNCATE;
        if (flags & MODE_BINARY)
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
    if (flags & MODE_APPEND)
        fseek(stream, 0, 2);
    __chktty(stream);
    return stream;
}

RuntimeStream *_fsopen(const char *path, const char *mode, int sharing)
{
    RuntimeStream *stream;
    unsigned flags = __open_flags(mode);
    if (!flags)
        return 0;
    stream = __allocfp(0);
    if (stream)
        stream = __doopen(path, mode[0], flags, sharing, stream);
    return stream;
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
                __doclose(stream, 1);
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
    unsigned flags = __open_flags(mode);
    if (!flags)
        return 0;
    stream = close_file(stream);
    if (stream) {
        stream->flags.word &= HEAP_OWNED;
        stream = __doopen(path, mode[0], flags, 0, stream);
    }
    return stream;
}
