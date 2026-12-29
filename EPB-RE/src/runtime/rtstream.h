#ifndef EPB_CRT_STREAM_LIST_H
#define EPB_CRT_STREAM_LIST_H

#include "crtfile.h"

/* The table holds complete records. List entries point at their Stream prefix. */
enum { STREAM_SLOTS = 20, STREAM_OPEN = 3, HEAP_OWNED = 0x4000 };
extern BufferedStream __iob[STREAM_SLOTS];
extern StreamLink *__OpenStreams, *__ClosedStreams;

Stream *__allocfp(int reserved);
void __freefp(Stream *);
void __purgefp(void);
int __doclose(Stream *, int close_descriptor);

#endif
