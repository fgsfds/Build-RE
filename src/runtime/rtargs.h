#ifndef RDH_RTARGS_H
#define RDH_RTARGS_H

/* Watcom 386 passes a one-element array to the format engines. Its
 * pointer starts at the stack word following the last named argument. */
typedef char *RuntimeArguments[1];
#define START_ARGUMENTS(args, last) ((args)[0] = (char *)(&(last) + 1))

#endif
