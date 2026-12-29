/* DOS/386 interfaces used by this Build revision. */
#ifndef BUILD_DOS_H
#define BUILD_DOS_H

#include "dosregs.h"
typedef unsigned size_t;
#define NULL ((void *)0)
#define O_WRONLY 1
#define O_CREAT 32
#define O_TRUNC 64
#define O_BINARY 512
#define S_IWRITE 128
#define SEEK_CUR 1

#define FP_OFF(ptr) ((unsigned)(ptr))
#define MK_FP(sel, pos) (((unsigned short)(sel)) :> ((void __near *)(pos)))
#define min(a,b) ((a) < (b) ? (a) : (b))
#define max(a,b) ((a) > (b) ? (a) : (b))

extern int int386(int, Registers *, Registers *);
extern int int386x(int, Registers *, Registers *, SegmentRegisters *);
extern void segread(SegmentRegisters *);
extern void _enable(void);
extern void _disable(void);
extern unsigned outpw(unsigned, unsigned);
typedef void (__interrupt __far *DosHandler)();
extern DosHandler _dos_getvect(int);
extern void _dos_setvect(int, DosHandler);
extern int open(const char *, int, ...);
extern int write(int, const void *, unsigned);
extern int close(int);
extern int printf(const char *, ...);
extern void *malloc(unsigned);
extern void free(void *);
extern void exit(int);
extern int atexit(void (*)(void));
typedef struct { int quot, rem; } div_t;
extern div_t div(int, int);
extern void *memcpy(void *, const void *, unsigned);
extern void __far *_fmemcpy(void __far *, const void __far *, unsigned);
extern void *memset(void *, int, unsigned);
extern char *strcpy(char *, const char *);
extern char *strncpy(char *, const char *, unsigned);
extern unsigned strlen(const char *);
extern int strncmp(const char *, const char *, unsigned);

/* First declarations also select Watcom's symbol table page.
 * Keep these ABI checks ahead of the Build globals. */
typedef char DosLongWidth[sizeof(long) == 4 && sizeof(int) == 4 && sizeof(div_t) == 8 ? 1 : -1];
typedef char DosPointerWidth[sizeof(void *) == 4 && sizeof(void __far *) == 6 ? 1 : -1];

#endif
