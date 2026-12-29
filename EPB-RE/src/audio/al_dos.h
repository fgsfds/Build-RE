/* DOS entry points shared by the DSP drivers. */
#ifndef EPB_AL_DOS_H
#define EPB_AL_DOS_H

#include "dosregs.h"
#define NULL 0
extern unsigned inp(unsigned), outp(unsigned, unsigned);
#pragma intrinsic(inp,outp)

typedef void (__interrupt __far *AudioVector)(void);
extern void _chain_intr(AudioVector);
extern AudioVector _dos_getvect(int);
extern void _dos_setvect(int, AudioVector);
extern int int386(int, Registers *, Registers *);
#pragma aux int386 modify exact [eax ebx edx];

extern void *memset(void *, int, unsigned);
extern char *getenv(const char *);
#include "crtstrm.h"
typedef Stream FILE;
#define feof(fp) ((fp)->flags.bytes[0] & 0x10)
extern FILE *fopen(const char *,const char *);
extern int fclose(FILE *);
extern void rewind(FILE *);
extern char *fgets(char *,int,FILE *);
extern int strcmp(const char *,const char *);
extern char *strcpy(char *,const char *);
extern char *strcat(char *,const char *);
extern char *strstr(const char *, const char *);
#pragma intrinsic(strcpy,strcat)
extern long strtol(const char *,char **,int);
extern unsigned long clock(void);
#define CLOCKS_PER_SEC 100
extern void _enable(void);
#pragma intrinsic(_enable)

#endif
