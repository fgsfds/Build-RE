/* Preserve the caller's complete FLAGS across a critical section. */
#ifndef EPB_AL_INTR_H
#define EPB_AL_INTR_H

extern unsigned DisableInterrupts(void);
#pragma aux DisableInterrupts = "pushfd" "pop eax" "cli" value [eax];
extern void RestoreInterrupts(unsigned);
#pragma aux RestoreInterrupts = "push eax" "popfd" parm [eax];

#endif
