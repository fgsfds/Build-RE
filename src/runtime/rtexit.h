#ifndef RDH_RTEXIT_H
#define RDH_RTEXIT_H

typedef void ExitHook(void);
#pragma aux ExitHook modify exact [eax];
extern ExitHook *__atexit;

#endif
