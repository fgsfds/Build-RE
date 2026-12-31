#ifdef FATE_CRT_MEMBER
#pragma aux stdout_stream "___iob";
#endif

typedef char *ArgumentList;
extern int write_stream_format(void *, const char *, ArgumentList *);
#ifdef FATE_CRT_MEMBER
#pragma aux write_stream_format "__fprtf_" modify exact [eax ebx edx];
#else
#pragma aux write_stream_format modify exact [eax ebx edx];
#endif
#ifdef FATE_CRT_MEMBER
#include "rtstream.h"
extern RuntimeStream stdout_stream[20];
#define STANDARD_OUTPUT (&stdout_stream[1])
#else
extern char stdout_stream[];
#define STANDARD_OUTPUT stdout_stream
#endif
int print_runtime_message(const char *format, ...);
#ifdef FATE_CRT_MEMBER
#pragma aux print_runtime_message "printf_" parm caller [] modify exact [eax];
#else
#pragma aux print_runtime_message parm caller [] modify exact [eax];
#endif

/* Keep the Watcom variadic argument pointer in EBX while preparing the stream call. */
extern ArgumentList keep_arglist(ArgumentList);
#pragma aux keep_arglist = "" parm [ebx] value [ebx] modify exact [];
int print_runtime_message(const char *format, ...)
{
    ArgumentList args = keep_arglist((ArgumentList)(&format + 1));
    return write_stream_format(STANDARD_OUTPUT, format, &args);
}
