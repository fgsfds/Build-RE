/* Register conventions shared by the 386 audio drivers. */
#ifndef EPB_AL_I386_H
#define EPB_AL_I386_H

/* Materialize the original signed int comparison. No instruction is
 * inserted. Watcom 10.5 otherwise narrows some tests to a byte or word. */
extern int promoted_int(int);
#pragma aux promoted_int = parm [eax] value [eax] modify exact [];

#endif
