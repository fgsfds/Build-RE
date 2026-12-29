/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
#include "rtstream.h"

#pragma aux __fprtf modify exact [eax edx ebx];

#ifndef RELEASE_EU
extern char **kept_args(char **);
#pragma aux kept_args = parm [ecx] value [ecx] modify exact [];
extern const char *kept_format(const char *);
#pragma aux kept_format = parm [ebx] value [ebx] modify exact [];
extern RuntimeStream *standard_output(RuntimeStream *);
#pragma aux standard_output = parm [eax] value [eax] modify exact [];
#endif

int vprintf(const char *format, char **args)
{
#ifdef RELEASE_EU
    return __fprtf(&__iob[1], format, args);
#else
    RuntimeStream *dest;
    format = kept_format(format);
    args = kept_args(args);
    dest = standard_output(&__iob[1]);
    return __fprtf(dest, kept_format(format), args);
#endif
}
