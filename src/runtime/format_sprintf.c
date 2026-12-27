#include "rtput.h"

/* Set up the original stack argument cursor and register-call adapter. */
extern char *keep_arguments(char *);
#pragma aux keep_arguments = parm [eax] value [eax] modify exact [];
extern const char *keep_format(const char *);
#pragma aux keep_format = parm [edx] value [edx] modify exact [];
extern char **keep_argument_slot(char **);
#pragma aux keep_argument_slot = parm [ebx] value [ebx] modify exact [];
extern void select_writer(PutCharacter);
#pragma aux select_writer = parm [ecx] modify exact [];
extern PutCharacter current_writer(void);
#pragma aux current_writer = value [ecx] modify exact [];

int sprintf(char *, const char *, ...);
#pragma aux sprintf parm caller [] modify exact [eax];
int sprintf(char *volatile destination, const char *format, ...)
{
    char *first = keep_arguments((char *)(&format + 1));
    const char *pattern = keep_format(format);
    char *arguments;
    char **slot = keep_argument_slot(&arguments);
    int count;

    select_writer(mem_putc);
    arguments = first;
    count = __prtf(destination, pattern, slot, current_writer());
    destination[count] = '\0';
    return count;
}
