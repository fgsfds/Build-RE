#ifndef EPB_RTARGS_H
#define EPB_RTARGS_H

/* Watcom 386 passes a one-element array to the format engines. Its
 * pointer starts at the stack word following the last named argument. */
typedef char *RuntimeArguments[1];
#define START_ARGUMENTS(args, last) ((args)[0] = (char *)(&(last) + 1))
/* Advance by one Watcom int slot, then read the consumed argument. */
#define NEXT_INT_ARGUMENT(args) (((int *)((args)[0] += sizeof(int)))[-1])

#endif
