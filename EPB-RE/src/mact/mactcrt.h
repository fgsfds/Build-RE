/* Watcom 32-bit interfaces used by the MACT modules. */
#ifndef EPB_MACT_CRT
#define EPB_MACT_CRT

#define NULL ((void *)0)
extern int printf(const char *, ...);
extern void *memset(void *, int, unsigned);
extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy)

#endif
