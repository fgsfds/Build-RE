#include "rtargs.h"

/* __scnf owns the scan state at offsets 12 and 16. The input callbacks
 * advance the string cursor at offset 8 and record end of input in bit 1. */
extern unsigned char in_bl(unsigned char);
#pragma aux in_bl = parm nomemory [bl] value [bl] modify exact [];

typedef struct Input Input;
struct Input {
    int (*get)(Input *);
    void (*unget)(int, Input *);
    const char *next;
    unsigned reserved;
    unsigned char flags, padding[3];
};

static int cget_string(Input *in)
{
    int c = *in->next;
    if (c) {
        ++in->next;
        return c;
    }
    in->flags = in_bl(in->flags | 2);
    return -1;
}

static void uncget_string(int ch, Input *in)
{
    --in->next;
}

extern int __scnf(Input *, const char *, void *);

int vsscanf(const char *text, const char *format, void *args)
{
    Input input;
    input.next = text;
    input.get = cget_string;
    input.unget = uncget_string;
    return __scnf(&input, format, args);
}

int sscanf(const char *text, const char *format, ...)
{
    RuntimeArguments args;
    START_ARGUMENTS(args, format);
    return vsscanf(text, format, args);
}
