/* Source-tracking adapters used by the user memory hooks. */
#ifndef MC_DEBUG_H
#define MC_DEBUG_H

void *debug_allocate(unsigned long size, const char *file, unsigned line);
#pragma aux debug_allocate modify exact [eax ebx edx]
void debug_free(void *pointer, const char *file, unsigned line);
#pragma aux debug_free modify exact [eax ebx edx]

#endif
