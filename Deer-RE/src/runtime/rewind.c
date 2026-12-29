#include "rtstream.h"

extern int fseek(RuntimeStream *, long, int);
#pragma aux fseek modify exact [eax edx ebx];

void rewind(RuntimeStream *stream)
{
    stream->flags.bytes[0] &= ~0x30;
    fseek(stream, 0, 0);
}
