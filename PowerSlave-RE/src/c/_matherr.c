/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
#include "rterror.h"
#include "rtstream.h"

extern RuntimeStream *__get_std_stream(int);
extern int fputc(int, RuntimeStream *);
extern int fputs(const char *, RuntimeStream *);
extern void __set_EDOM(void);
extern void __set_ERANGE(void);
extern int __matherr(MathException *);
#pragma aux __matherr "*";

/* A const aggregate places the pointer vector in CONST2. Slot zero is
   unused. The six strings and the infix are stored separately in CONST. */
typedef struct {
    const char *text[7];
} MessageTable;
static const MessageTable Msgs = {{
    0, "Domain error", "Argument singularity", "Overflow range error",
    "Underflow range error", "Total loss of significance", "Partial loss of significance"
}};

MathHandler _RWD_matherr = __matherr;

void _set_matherr(MathHandler handler)
{
    _RWD_matherr = handler;
}

void __rterrmsg(int type, const char *name)
{
    RuntimeStream *err = __get_std_stream(2);

    fputs(Msgs.text[type], err);
    fputs(" in ", err);
    fputs(name, err);
    fputc('\n', err);
}

double _matherr(MathException *e)
{
    if (!_RWD_matherr(e)) {
        __rterrmsg(e->type, e->name);
        if (e->type == MATH_DOMAIN)
            __set_EDOM();
        else
            __set_ERANGE();
    }
    return e->retval;
}
