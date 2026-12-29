#ifndef MC_FAR_H
#define MC_FAR_H

/* Watcom's far string functions take selector:offset pairs. */
void __far *_fmemset(void __far *, int, unsigned);
#pragma aux _fmemset parm [eax dx] [ebx] [ecx] modify exact [eax ebx ecx edx]
unsigned _fstrlen(const char __far *);
#pragma aux _fstrlen parm [eax dx] modify exact [eax]
void __far *_fmemcpy(void __far *, const void __far *, unsigned);
#pragma aux _fmemcpy parm routine [eax dx] [ebx cx] modify exact [eax ebx ecx edx]

#endif
