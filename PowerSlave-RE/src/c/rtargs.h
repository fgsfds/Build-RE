/* Watcom DOS runtime adapted from Deer-RE 0562f2d. See docs/C-RESTORATION-PROGRESS.md. */
#ifndef RUNTIME_ARGS_H
#define RUNTIME_ARGS_H

/* The 386 stack cursor is the word following the last named parameter.
 * The non-EU stream and scanner wrappers form that address in EBX. */
typedef char *RuntimeArguments[1];
#define START_ARGUMENTS(args, last) ((args)[0] = (char *)(&(last) + 1))
#ifdef RELEASE_EU
#define START_STREAM_ARGUMENTS(args, last) START_ARGUMENTS(args, last)
#else
extern char *stack_args(char *);
#pragma aux stack_args = "" parm nomemory [ebx] value [ebx] modify exact nomemory [];
#define START_STREAM_ARGUMENTS(args, last) ((args)[0] = stack_args((char *)(&(last) + 1)))
#endif

#endif
