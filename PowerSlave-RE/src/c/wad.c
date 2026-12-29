/*
Copyright (C) 1994-1995 Apogee Software, Ltd.
Copyright (C) 1996, 2003 - 3D Realms Entertainment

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

/* MACT archive reader. The WAD header and directory handling follow
 * Apogee's W_WAD.C. The lookup loop also draws on Duke 3D 1.3D's MACT
 * reconstruction. See docs/C-RESTORATION-PROGRESS.md for sources.
 * Intended for the original DOS data. Input sizes and names are trusted.
 */
#include "wad.h"
#include "crc.h"
#include "file_lib.h"
#include "zone.h"
#include <string.h>
#include <malloc.h>
#pragma intrinsic(strlen, strcpy, strcat)

typedef struct {
    char identification[4];
    int numlumps;
    int infotableofs;
} wadinfo_t;

typedef struct {
    int filepos;
    int size;
    char name[8];
} filelump_t;

typedef struct {
    union { char text[8]; int word[2]; } name;
    int handle;
    int position;
    int size;
} lumpinfo_t;

extern void Error(const char *fmt, ...);
extern long _lseek(int handle, long offset, int origin);
extern long filelength(int handle);
extern int read(int handle, void *dest, unsigned size);
extern int printf(const char *fmt, ...);
extern int IntelLong(int value);
extern void *SafeMalloc(long length);
extern char *ultoa(unsigned long value, char *buf, int radix);

static long numlumps;
static lumpinfo_t *lumpinfo;
static void **lumpcache;
static unsigned char *lumpcheck;

#define CHECK_INTERVAL 20
#define NEVER_READ 255

void WAD_AddFile(const char *filename) {
    wadinfo_t header;
    lumpinfo_t *lump;
    int i;
    int handle, length;
    int startlump;
    filelump_t *fileinfo, singleinfo;

    handle = SafeOpenRead(filename, MACT_BINARY);
    startlump = numlumps;
    if (stricmp(filename + strlen(filename) - 3, "wad")) {
        printf("    Adding single file %s.\n", filename);
        fileinfo = &singleinfo;
        singleinfo.filepos = 0;
        singleinfo.size = filelength(handle);
        ExtractFileBase(filename, singleinfo.name);
        numlumps++;
    } else {
        printf("    Adding %s.\n", filename);
        read(handle, &header, sizeof(header));
        if (strncmp(header.identification, "IWAD", 4))
            Error("Wad file %s doesn't have IWAD id\n", filename);
        header.numlumps = IntelLong(header.numlumps);
        header.infotableofs = IntelLong(header.infotableofs);
        length = header.numlumps * sizeof(filelump_t);
        fileinfo = alloca(length);
        if (!fileinfo)
            Error("Wad file could not allocate header info on stack");
        _lseek(handle, header.infotableofs, 0);
        read(handle, fileinfo, length);
        numlumps += header.numlumps;
    }

    length = numlumps * sizeof(lumpinfo_t);
    lumpinfo = _nrealloc(lumpinfo, length);
    if (!lumpinfo)
        Error("WAD_AddFile: Could not realloc %d bytes.", length);

    lump = lumpinfo + startlump;
    for (i = startlump; i < numlumps; i++, lump++, fileinfo++) {
        lump->handle = handle;
        lump->position = IntelLong(fileinfo->filepos);
        lump->size = IntelLong(fileinfo->size);
        strncpy(lump->name.text, fileinfo->name, 8);
    }
}

unsigned short WAD_GetWADCRC(void) {
    return CalculateCRC((unsigned char *)lumpinfo, numlumps * sizeof(lumpinfo_t));
}

void WAD_InitMultipleFiles(const char **filenames) {
    numlumps = 0;
    /* Historical initial allocation. WAD_AddFile resizes it before use. */
    lumpinfo = SafeMalloc(5);
    while (*filenames)
        WAD_AddFile(*filenames++);
    if (!numlumps)
        Error("WAD_InitFiles: no files found");
    lumpcache = calloc(numlumps, sizeof(void *));
    if (!lumpcache)
        Error("WAD_InitFiles: lumpcache malloc failed size=%ld\n", numlumps * sizeof(void *));
    printf("Wad: Wad Manager Started NUMLUMPS=%ld\n", numlumps);
    lumpcheck = SafeMalloc(numlumps);
    memset(lumpcheck, NEVER_READ, numlumps);
}

void WAD_InitFile(const char *filename) {
    const char *names[2];
    names[0] = filename;
    names[1] = 0;
    WAD_InitMultipleFiles(names);
}

long WAD_NumLumps(void) {
    return numlumps;
}

int WAD_CheckNumForName(const char *name) {
    union { char text[9]; int word[2]; } name8;
    int second, first;
    lumpinfo_t *lump, *end;
    memset(name8.text, 0, sizeof(name8.text));
    strncpy(name8.text, name, 8);
    strupr(name8.text);
    first = name8.word[0];
    second = name8.word[1];
    end = lumpinfo + numlumps;
    for (lump = lumpinfo; lump < end; lump++)
        if (lump->name.word[0] == first && lump->name.word[1] == second)
            return lump - lumpinfo;
    return -1;
}

int WAD_GetNumForName(const char *name) {
    int i = WAD_CheckNumForName(name);
    if (i == -1) {
        Error("WAD_GetNumForName: %s not found!", name);
    }
    return i;
}

int WAD_LumpLength(int lump) {
    if (lump >= numlumps) {
        Error("WAD_LumpLength: %ld >= numlumps", (long)lump);
    }
    return lumpinfo[lump].size;
}

char *WAD_GetNameForNum(int lump) {
    if (lump >= numlumps) {
        Error("WAD_GetNameForNum: %ld >= numlumps", (long)lump);
    }
    return lumpinfo[lump].name.text;
}

void WAD_ReadLump(int lump, void *dest) {
    lumpinfo_t *l;
    if (lump >= numlumps) {
        Error("WAD_ReadLump: %ld >= numlumps", (long)lump);
    }
    l = &lumpinfo[lump];
    _lseek(l->handle, l->position, 0);
    SafeRead(l->handle, dest, l->size);
}

void WAD_WriteLump(int lump, void *src) {
    lumpinfo_t *l;
    if (lump >= numlumps) {
        Error("WAD_WriteLump: %ld >= numlumps", (long)lump);
    }
    l = &lumpinfo[lump];
    _lseek(l->handle, l->position, 0);
    SafeWrite(l->handle, src, l->size);
}

/* The DOS reader stores a CRC word directly past the requested payload.
 * This may overlap the next zone header. Preserve it only for matching. */
void WAD_DataCorruptionTest(int lump, int size) {
    unsigned short original;
    if ((int)lumpcheck[lump] == NEVER_READ)
        Error("Tried using lump %ld before reading it in\n", lump);
    if (--lumpcheck[lump] == 0) {
        lumpcheck[lump] = CHECK_INTERVAL;
        original = *(unsigned short *)((unsigned char *)lumpcache[lump] + size);
        if ((unsigned short)CalculateCRC(lumpcache[lump], size) != original)
            Error("Data corruption lump=%ld\n", lump);
    }
}

void WAD_CalcDataCorruptionInfo(int lump, int size) {
    lumpcheck[lump] = CHECK_INTERVAL;
    *(unsigned short *)((unsigned char *)lumpcache[lump] + size) =
        CalculateCRC(lumpcache[lump], size);
}

void *WAD_CacheLumpNum(int lump, int zone, int tag) {
    int size;
    if (lump >= numlumps)
        Error("WAD_CacheLumpNum: %ld >= numlumps", lump);
    size = WAD_LumpLength(lump);
    if (!lumpcache[lump]) {
        Z_Malloc(size, tag, zone, &lumpcache[lump]);
        WAD_ReadLump(lump, lumpcache[lump]);
        WAD_CalcDataCorruptionInfo(lump, size);
    } else {
        Z_ChangeTag(lumpcache[lump], tag);
        WAD_DataCorruptionTest(lump, size);
    }
    return lumpcache[lump];
}

void *WAD_CacheLumpName(const char *name, int zone, int tag) {
    return WAD_CacheLumpNum(WAD_GetNumForName(name), zone, tag);
}

void *WAD_CacheLumpDec(const char *startname, int num, int zone, int tag) {
    char str[10];
    char name[8];
    strcpy(name, startname);
    ultoa(num, str, 10);
    if (strlen(str) + strlen(name) > 8) {
        Error("WAD_CacheLumpDec : Combined length of '%s' and '%s' > %d.\n", name, str, 8);
    }
    strcat(name, str);
    return WAD_CacheLumpNum(WAD_GetNumForName(name), zone, tag);
}

void *WAD_CacheLumpHex(const char *startname, int num, int zone, int tag) {
    char str[10];
    char name[8];
    strcpy(name, startname);
    ultoa(num, str, 16);
    if (strlen(str) + strlen(name) > 8) {
        Error("WAD_CacheLumpHex : Combined length of '%s' and '%s' > %d.\n", name, str, 8);
    }
    strcat(name, str);
    return WAD_CacheLumpNum(WAD_GetNumForName(name), zone, tag);
}
