/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

*/

/* MACT utilities reconstruction, not historical source identity.
 * Numeric/endian/heapsort bodies derive from this preserved ROTT source.
 * Heap callback types and the unsigned address bias follow EPB-RE:
 * https://github.com/fgsfds/EPB-RE/blob/26c9856ef9f39db6f6c912fe7d1d5a92934353ef/src/game/mactutil.c
 * Extra NULs after four messages express eight measured CONST alignment
 * bytes; original source spelling/intent is not established.
 * Other functions reconstructed from original native roles, 2026-11-15.
 * JFMACT creative interpolation is role reference only, not source identity. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <malloc.h>
#include "TYPES.H"
#include "UTIL_LIB.H"
static void (*ShutDown)(void) = NULL;
void RegisterShutdownFunction(void (*sh)(void)) { ShutDown=sh; }
void Error(char *error, ...)
{
    va_list va;
    static int inerror = 0;
    if (inerror) return;
    inerror=1;
    if (ShutDown) ShutDown();
    va_start(va,error);
    vprintf(error,va);
    va_end(va);
    printf("\n\0\0");
    exit(1);
}
char CheckParm(char *check)
{
    char c;
    char buffer[128];
    char delimiters[]="\\-/";
    char *p;
    for(c=1;c<_argc;c++) {
        strcpy(buffer,_argv[c]);
        p=strtok(buffer,delimiters);
        if(p && !stricmp(check,p)) return c;
    }
    return 0;
}
long ParseHex (char *hex)
{
	char	*str;
	unsigned long num;

	num = 0;
	str = hex;

	while (*str)
	{
		num <<= 4;
		if (*str >= '0' && *str <= '9')
			num += *str-'0';
		else if (*str >= 'a' && *str <= 'f')
			num += 10 + *str-'a';
		else if (*str >= 'A' && *str <= 'F')
			num += 10 + *str-'A';
		else
			Error ("Bad hex number: %s\0",hex);
		str++;
	}

	return (long)num;
}


long ParseNum (char *str)
{
	if (str[0] == '$')
		return ParseHex (str+1);
	if (str[0] == '0' && str[1] == 'x')
		return ParseHex (str+2);
	return atol (str);
}




short	MotoShort (short l)
{
	byte	b1,b2;

	b1 = l&255;
	b2 = (l>>8)&255;

	return (b1<<8) + b2;
}

short	IntelShort (short l)
{
	return l;
}


long	MotoLong (long l)
{
	byte	b1,b2,b3,b4;

	b1 = l&255;
	b2 = (l>>8)&255;
	b3 = (l>>16)&255;
	b4 = (l>>24)&255;

	return (long)(((unsigned long)b1<<24) + ((unsigned long)b2<<16) + ((unsigned long)b3<<8) + b4);
}

long	IntelLong (long l)
{
	return l;
}


/* Heap positions are byte offsets starting at Width. Keep the bias as
 * a flat address so the first element is the first pointer we form.
 * Supply both callbacks, a positive width and an array whose size fits
 * a signed 32-bit byte count. The static state makes HeapSort non-reentrant. */
typedef char heap_address_size[sizeof(void *) == sizeof(unsigned) ? 1 : -1];
typedef int32 (*CompareElements)(char *, char *);
typedef void (*SwapElements)(char *, char *);
static CompareElements Comp;
static SwapElements Switch;
static int Width;
static unsigned Base;

#define HEAP_AT(offset) ((char *)(Base + (unsigned)(offset)))

static void newsift_down(int parent, int upper);

void HeapSort(char *base, long nel, long width, CompareElements compare, SwapElements switcher)
{
    static int i, n, stop;

    Width = (int)width;
    Comp = compare;
    Switch = switcher;
    n = (int)nel * Width;
    Base = (unsigned)base - (unsigned)Width;
    for (i = (n / Width / 2) * Width; i >= Width; i -= Width)
        newsift_down(i, n);
    stop = (int)((unsigned)Width * 2);
    for (i = n; i >= stop; ) {
        Switch(base, HEAP_AT(i));
        newsift_down(Width, i -= Width);
    }
}

static void newsift_down(int parent, int upper)
{
    int child;
    unsigned address;

    for (;;) {
        child = (int)((unsigned)parent + (unsigned)parent);
        if (child > upper)
            break;
        if ((int)((unsigned)child + Width) <= upper &&
            Comp((char *)(Base + child + Width), HEAP_AT(child)) > 0)
            child = (int)((unsigned)child + Width);
        /* The callbacks may change Base. Load it once per call. */
        address = Base;
        if (Comp((char *)(address + parent), (char *)(address + child)) >= 0)
            break;
        address = Base;
        Switch((char *)(address + parent), (char *)(address + child));
        parent = child;
    }
}

#undef HEAP_AT

void *SafeMalloc(long size)
{
    void *p;
    p=malloc((unsigned long)size);
    if (!p) Error("SafeMalloc failure for %lu bytes\0\0\0",(unsigned long)size);
    return p;
}
long SafeMallocSize(void *ptr) { return (long)_msize(ptr); }
void SafeRealloc(void **ptr,long size)
{
    *ptr=realloc(*ptr,size);
    if(!*ptr) Error("SafeRealloc failure for %ld bytes\0\0",size);
}
void SafeFree(void *ptr)
{
    if(!ptr) Error("SafeFree : Tried to free a freed pointer\n");
    free(ptr);
}
