#ifndef EPB_SCAN_CONTEXT_H
#define EPB_SCAN_CONTEXT_H
#include "crtstrm.h"
typedef struct ScanContext ScanContext;
/* The native scan engine writes flags[0] before callback dispatch.
 * Width is a signed countdown. The remaining flag bytes are padding. */
struct ScanContext {
    int (*read)(ScanContext *);
    void (*unread)(int, ScanContext *);
    union { const unsigned char *text; Stream *stream; } input;
    int width;
    unsigned char flags[4];
};
typedef char ScanContextSizeCheck[sizeof(ScanContext)==20?1:-1];
#endif
