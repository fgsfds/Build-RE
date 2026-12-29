/* Flat-model AudioLib lock interface. A region ends at the address
 * of the first function outside it. Object locks include all elements. */
#ifndef AL_LOCK_H
#define AL_LOCK_H

extern int DPMI_LockMemory(void *, unsigned);
extern int DPMI_UnlockMemory(void *, unsigned);
extern int DPMI_LockMemoryRegion(void *, void *);
extern int DPMI_UnlockMemoryRegion(void *, void *);
#define DPMI_Lock(object) DPMI_LockMemory((void *)&(object), sizeof(object))
#define DPMI_Unlock(object) DPMI_UnlockMemory((void *)&(object), sizeof(object))
#define DPMI_Ok 0

#endif
