#ifndef DEER_DEBUG_TEXT_H
#define DEER_DEBUG_TEXT_H

void __pascal debug_location(unsigned, unsigned);
#pragma aux (__pascal) debug_location modify exact [eax ebx ecx edx]
int __cdecl sprintf(char *, const char *, ...);
#pragma aux (__cdecl) sprintf modify exact [eax ebx ecx edx]

/* These callers pass full register values in EBX and ECX. Build's
 * printext256 uses the low words as foreground and background colors. */
void print_text(long, long, int, int, char *, char);
#pragma aux print_text "printext256_" parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]

#endif
