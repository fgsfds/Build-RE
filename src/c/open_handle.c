extern unsigned request_mode(unsigned);
#pragma aux request_mode = parm [eax] value [eax] modify exact []

/* Watcom's open consumes one stack word after the flags. Give that
   slot a name, as in artio.h, and advance the argument cursor once.
   The shared routine tests the creation flags before using the mode. */
extern int lot7p_open_shared_handle(const char *, unsigned, unsigned, unsigned);
#pragma aux lot7p_open_shared_handle parm caller [] value [eax] modify exact [eax]

int lot7p_open_handle(const char *, unsigned, unsigned);
#pragma aux lot7p_open_handle parm caller [] value [eax] modify exact [eax]
int lot7p_open_handle(const char *path, unsigned flags, unsigned mode)
{
    const unsigned *args = &mode;
    ++args;
    return lot7p_open_shared_handle(path, flags, 0, request_mode(args[-1]));
}
