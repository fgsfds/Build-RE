/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
#ifndef RUNTIME_STREAM_H
#define RUNTIME_STREAM_H

typedef struct RuntimeStream RuntimeStream;

struct RuntimeStream {
    unsigned char *next;
    long buffered;
    void *buffer;
    union {
        unsigned long word;
        unsigned char bytes[4];
    } flags;
    int descriptor;
    unsigned capacity;
    unsigned char inline_buffer[2];
};

/* The DOS __iob table uses one-byte packing. */
typedef char stream_size_must_be_26[sizeof(RuntimeStream) == 26 ? 1 : -1];

typedef struct StreamLink {
    struct StreamLink *next;
    RuntimeStream *stream;
} StreamLink;
typedef char stream_link_size_must_be_8[sizeof(StreamLink) == 8 ? 1 : -1];

enum { STANDARD_STREAMS = 5, STREAM_SLOTS = 20, STREAM_OPEN = 3, HEAP_OWNED = 0x4000 };
extern RuntimeStream __iob[STREAM_SLOTS];
extern StreamLink *__OpenStreams, *__ClosedStreams;

RuntimeStream *__allocfp(int reserved);
void __freefp(RuntimeStream *);
void __purgefp(void);
int __doclose(RuntimeStream *, int close_descriptor);
int __shutdown_stream(RuntimeStream *, int close_descriptor);
extern int __fprtf(RuntimeStream *, const char *, char **);

#endif
