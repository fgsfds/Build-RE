// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/*
 * Adapted the Build group-file API from Ken Silverman's CACHE1D.C and
 * the reads and name search from Deer-RE (dd0a759, kread.c, kopen4load.c).
 * This earlier engine has one archive and a ring of 4096 cache entries.
 */
#include "cache1d.h"
#include "grpslot.h"

extern void *_nmalloc(unsigned);
extern void _nfree(void *ptr);
extern int close(int fd);
extern long filelength(int fd);
extern long _lseek(int fd, long offset, int origin);

#define CACHE_MASK 4095

long cachestart = 0;
/* This is the cache manager limit. The engine owns another cachesize. */
static long cachesize = 0;
long cacheplc = 0;
long cachelistplc = 0;
long cachelistend = 0;
long groupfil = -1;

unsigned char *cachelock[CACHE_MASK + 1];
long cacheleng[CACHE_MASK + 1];
long *handleptr[CACHE_MASK + 1];
unsigned char *filelist;
long numfiles;
long groupfilpos;
long *fileoffs;

extern int printf(const char *, ...);
extern void exit(int);
extern int open(const char *, int, ...);
extern int read(int, void *, unsigned);
extern long min(long, long);

void initcache(long dacachestart, long dacachesize) {
    uninitcache(1);
    cachesize = dacachesize;
    cachestart = dacachestart;
    cacheplc = 0;
    cachelistplc = 0;
    cachelistend = 0;
}

void uninitcache(char clear) {
    /* Retained entries go to the tail. Stop at the original tail. */
    long end = cachelistend;
    while (cachelistplc != end) {
        if (*cachelock[cachelistplc] == 0 || clear) {
            *handleptr[cachelistplc] = 0;
        } else {
            handleptr[cachelistend] = handleptr[cachelistplc];
            cachelock[cachelistend] = cachelock[cachelistplc];
            cacheleng[cachelistend] = cacheleng[cachelistplc];
            cachelistend = (cachelistend + 1) & CACHE_MASK;
        }
        cachelistplc = (cachelistplc + 1) & CACHE_MASK;
    }
}

void allocache(long *newhandle, long newbytes, unsigned char *newlockptr) {
    long saved, start, end;

    if (newbytes > cachesize) {
        printf("Cachesize: %ld, Newbytes: %ld, *Newhandle: 0x%x, *Newlockptr: 0x%x\n",
               cachesize, newbytes, (unsigned)newhandle, (unsigned)newlockptr);
        printf("BUFFER TOO BIG TO FIT IN CACHE!\n");
        exit(0);
    }

    /* Find space around locked blocks, wrapping at the end of the arena. */
    saved = cachelistplc;
    while (cachelistplc != cachelistend) {
        if (cacheplc + newbytes > cachesize) {
            while (cachelistplc != cachelistend && *handleptr[cachelistplc] - cachestart >= cacheplc)
                cachelistplc = (cachelistplc + 1) & CACHE_MASK;
            cacheplc = 0;
        }
        start = *handleptr[cachelistplc] - cachestart;
        end = start + cacheleng[cachelistplc];
        if (end <= cacheplc || start >= cacheplc + newbytes) break;
        if (*cachelock[cachelistplc] != 0) cacheplc = end;
        cachelistplc = (cachelistplc + 1) & CACHE_MASK;
    }

    /* Evict overlaps and requeue any skipped blocks that still fit. */
    while (saved != cachelistplc) {
        start = *handleptr[saved] - cachestart;
        if (start + cacheleng[saved] > cacheplc && start < cacheplc + newbytes) {
            if (*cachelock[saved] != 0) {
                printf("CACHE SPACE ALL LOCKED UP!\n");
                exit(0);
            }
            *handleptr[saved] = 0;
        } else {
            handleptr[cachelistend] = handleptr[saved];
            cacheleng[cachelistend] = cacheleng[saved];
            cachelock[cachelistend] = cachelock[saved];
            cachelistend = (cachelistend + 1) & CACHE_MASK;
        }
        saved = (saved + 1) & CACHE_MASK;
    }
    handleptr[cachelistend] = newhandle;
    *newhandle = (long)((unsigned long)cachestart + cacheplc);
    cacheleng[cachelistend] = newbytes;
    cachelock[cachelistend] = newlockptr;
    cacheplc += newbytes;
    cachelistend = (cachelistend + 1) & CACHE_MASK;
}

#define ENTRYSIZE(p) ((p)[12] + ((unsigned)(p)[13] << 8) + \
                      ((unsigned)(p)[14] << 16) + ((unsigned)(p)[15] << 24))

long initgroupfile(const char *name) {
    unsigned char header[16], *entry;
    long i;
    unsigned long offset, size;

    /* GRP uses a 16-byte header and 12-byte names followed by LE32 sizes. */
    uninitgroupfile();
    for (i = 0; i < CACHE_FILES; ++i) filehandle[i] = -1;
    groupfil = open(name, 0x202, 0x100);
    if (groupfil != -1) {
        groupfilpos = 0;
        read(groupfil, header, 16);
        if ((int)header[0] != 'K' || (int)header[1] != 'e' ||
            (int)header[2] != 'n' || (int)header[3] != 'S' ||
            (int)header[4] != 'i' || (int)header[5] != 'l' ||
            (int)header[6] != 'v' || (int)header[7] != 'e' ||
            (int)header[8] != 'r' || (int)header[9] != 'm' ||
            (int)header[10] != 'a' || (int)header[11] != 'n') {
            close(groupfil);
            groupfil = -1;
            return -1;
        }
        numfiles = ENTRYSIZE(header);
        filelist = _nmalloc((unsigned)numfiles << 4);
        if (!filelist) {
            printf("Not enough memory for file grouping system\n");
            exit(0);
        }
        fileoffs = _nmalloc(((unsigned)numfiles + 1) << 2);
        if (!fileoffs) {
            printf("Not enough memory for file grouping system\n");
            exit(0);
        }
        read(groupfil, filelist, (unsigned)numfiles << 4);
        offset = 0;
        for (i = 0; i < numfiles; ++i) {
            entry = &filelist[(unsigned)i << 4];
            size = ENTRYSIZE(entry);
            entry[12] = 0;
            fileoffs[i] = offset;
            offset += size;
        }
        fileoffs[numfiles] = offset;
    }
    return groupfil;
}

void uninitgroupfile(void) {
    if (groupfil != -1) {
        _nfree(filelist);
        _nfree(fileoffs);
        close(groupfil);
        groupfil = -1;
    }
}

long kopen4load(const char *filename, char searchfirst) {
    long i, j, native, handle;
    unsigned char a, b, bad;

    handle = CACHE_FILES - 1;
    while (filehandle[handle] != -1) {
        if (--handle < 0) {
            printf("TOO MANY FILES OPEN IN FILE GROUPING SYSTEM!");
            exit(0);
        }
    }
    if (!searchfirst) {
        native = open(filename, 0x200);
        if (native != -1) {
            filehandle[handle] = native;
            filepos[handle] = -1;
            return handle;
        }
    }
    if (groupfil != -1) {
        /* The DOS comparison accepts prefixes and folds '{' as well as a-z. */
        for (i = numfiles - 1; i >= 0; --i) {
            j = 0;
            bad = 0;
            while (filename[j] && j < 13) {
                a = filename[j];
                if ((int)a >= 'a' && (int)a <= '{') a -= 32;
                b = filelist[(i << 4) + j];
                if ((int)b >= 'a' && (int)b <= '{') b -= 32;
                if (a != b) {
                    bad = 1;
                    break;
                }
                j++;
            }
            if (!bad) {
                filehandle[handle] = i;
                filepos[handle] = 0;
                return handle;
            }
        }
    }
    return -1;
}

long kread(long handle, void *buffer, long length) {
    long i, filenum = filehandle[handle];

    if (filepos[handle] < 0)
        return read(filenum, buffer, length);
    if (groupfil != -1) {
        /* Both positions exclude the archive header and directory. */
        i = fileoffs[filenum] + filepos[handle];
        if (i != groupfilpos) {
            _lseek(groupfil, i + ((numfiles + 1) << 4), 0);
            groupfilpos = i;
        }
        length = min(length, fileoffs[filenum + 1] - fileoffs[filenum] - filepos[handle]);
        length = read(groupfil, buffer, length);
        filepos[handle] += length;
        groupfilpos += length;
        return length;
    }
    return 0;
}

long klseek(long handle, long offset, long whence) {
    if (filepos[handle] < 0) {
        return _lseek(filehandle[handle], offset, whence);
    }
    if (groupfil != -1) {
        switch (whence) {
            case 0:
                filepos[handle] = offset;
                break;
            case 2:
                filepos[handle] = fileoffs[filehandle[handle] + 1] - fileoffs[filehandle[handle]] + offset;
                break;
            case 1:
                filepos[handle] += offset;
                break;
        }
        return filepos[handle];
    }
    return -1;
}

long kfilelength(long handle) {
    if (filepos[handle] < 0) {
        return filelength(filehandle[handle]);
    }
    return fileoffs[filehandle[handle] + 1] - fileoffs[filehandle[handle]];
}

void kclose(long handle) {
    if (filepos[handle] < 0) {
        close(filehandle[handle]);
    }
    filehandle[handle] = -1;
}
