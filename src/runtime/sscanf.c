#include "rtargs.h"
#include "rtscan.h"

extern unsigned char in_bl(unsigned char);
#pragma aux in_bl = parm nomemory [bl] value [bl] modify exact [];

static int cget_string(Input *in)
{
    int c = *in->next;
    if (c) {
        ++in->next;
        return c;
    }
    in->flags = in_bl(in->flags | AT_END);
    return -1;
}

static void uncget_string(int ch, Input *in)
{
    --in->next;
}

int vsscanf(const char *text, const char *format, RuntimeArguments args)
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
