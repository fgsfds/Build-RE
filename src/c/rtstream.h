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

extern RuntimeStream __iob[20];
extern int __fprtf(RuntimeStream *, const char *, char **);

#endif
