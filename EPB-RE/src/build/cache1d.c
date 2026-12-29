// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* Build CACHE1D, December 1996, and the corresponding PRAGMAS.H
 * primitives. See docs/BUILD-SOURCE-REFERENCES.md for the source pin.
 * Watcom 10.5 uses 32-bit flat DOS offsets and unsigned plain char.
 * The order of the declarations affects private BSS placement. */
#define NULL ((void *)0)
#define O_BINARY 0x200
#define O_RDONLY 0
#define O_RDWR 2
#define S_IREAD 0400
#define SEEK_SET 0
#define SEEK_CUR 1
#define SEEK_END 2
#define FP_OFF(p) ((unsigned long)(p))

typedef unsigned size_t;
typedef struct Stream FILE;
/* The stream bit position is byte-granular. The Watcom packed
 * view keeps the native overlapping WORD and DWORD accesses. */
#pragma pack(1)
typedef union {
    char bytes[4];
    long window;
    short lengths[2];
} packed_word;
#pragma pack()

int printf(const char *, ...);
void exit(int);
int open(const char *, int, ...);
int read(int, void *, unsigned);
int close(int);
long filelength(int);
long lseek(int, long, int);
size_t fread(void *, size_t, size_t, FILE *);
size_t fwrite(const void *, size_t, size_t, FILE *);
void *kmalloc(size_t);
void kfree(void *);
int min(int, int);
void reportandexit(void);
long uncompress(char *, long, char *);
long compress(char *, long, char *);

/* The original PRAGMAS.H reserves both words in this module. */
static long dmval;
static long timeroffs1mhz;

long mulscale32(long, long);
#pragma aux mulscale32 = "imul edx" parm nomemory [eax] [edx] modify exact [eax edx] value [edx];
void clearbuf(unsigned long, long, long);
#pragma aux clearbuf = "rep stosd" parm [edi] [ecx] [eax] modify exact [edi ecx];
void copybuf(const void *, void *, unsigned long);
#pragma aux copybuf = "rep movsd" parm [esi] [edi] [ecx] modify exact [ecx esi edi];
void setvmode(long);
#pragma aux setvmode = "int 0x10" parm [eax];
void copybufbyte(const void *, void *, unsigned long);
#pragma aux copybufbyte = "cmp ecx, 4" "jae longcopy" "test cl, 1" \
    "jz preskip" "movsb" "preskip: shr ecx, 1" \
    "rep movsw" "jmp endit" "longcopy: test edi, 1" \
    "jz skip1" "movsb" "dec ecx" \
    "skip1: test edi, 2" "jz skip2" "movsw" \
    "sub ecx, 2" "skip2: mov ebx, ecx" "shr ecx, 2" \
    "rep movsd" "test bl, 2" "jz skip3" \
    "movsw" "skip3: test bl, 1" "jz endit" \
    "movsb" "endit:" \
    parm [esi] [edi] [ecx] modify [ebx];

/* initcache receives the aligned art arena. Allocation sizes are
 * positive, and splitting an entry requires a spare descriptor.
 * The engine provides a persistent handle and a byte lock per block.
 * Locks 2..199 age down to 1. Values of at least 200 prevent eviction. */
#define MAXCACHEOBJECTS 6144

/* Each handle holds a flat DS offset. The scan reads through
 * empty slots before checking their lock. DOS-specific absolute
 * access is intentional, including the dword at DS:0. */
#define CACHE_READ(i) (*(volatile long __near *)CAC_HAND(i))
#define CAC_HAND(i) cac[i].hand
#define CAC_LENG(i) cac[i].leng
#define CAC_LOCK(i) cac[i].lock
static long cachesize = 0;
long cachecount = 0;
char zerochar = 0;
long cachestart = 0, cacnum = 0, agecount = 0;
typedef struct {
    unsigned long hand;
    long leng;
    char *lock;
} cactype;
cactype cac[MAXCACHEOBJECTS];
static long lockrecip[200];
#define CACHE_ERROR(message) do { printf(message "\n"); reportandexit(); } while (0)

void initcache(long dacachestart, long dacachesize)
{
    long i;

    for (i=1;i<200;i++) lockrecip[i] = (1<<28)/(200-i);

    cachestart = dacachestart;
    cachesize = dacachesize;

    CAC_LENG(0) = cachesize;
    CAC_LOCK(0) = &zerochar;
    cacnum = 1;
}

void allocache(long *newhandle, long newbytes, char *newlockptr)
{
    long i, z, zz, bestz, daval, bestval, besto, o1, o2, sucklen, suckz;

    newbytes = ((newbytes+15UL)&0xfffffff0);

    if ((unsigned)newbytes > (unsigned)cachesize)
    {
        printf("Cachesize: %ld\n",cachesize);
        printf("*Newhandle: 0x%x, Newbytes: %ld, *Newlock: %d\n",(unsigned)newhandle,newbytes,*newlockptr);
        CACHE_ERROR("BUFFER TOO BIG TO FIT IN CACHE!");
    }

    if (*newlockptr == 0)
    {
        CACHE_ERROR("ALLOCACHE CALLED WITH LOCK OF 0!");
    }

    /* Lowest eviction cost wins. Visit later blocks first on ties. */
    bestval = 0x7fffffff; o1 = cachesize;
    for (z=cacnum-1;z>=0;z--)
    {
        o1 -= CAC_LENG(z);
        o2 = (long)((unsigned long)o1 + newbytes);
        if (o2 > cachesize) continue;

        daval = 0;
        for (i=o1,zz=z;i<o2;i+=CAC_LENG(zz++))
        {
            if (*CAC_LOCK(zz) == 0) continue;
            if (*CAC_LOCK(zz) >= 200) { daval = 0x7fffffff; break; }
            daval += (unsigned long)mulscale32(CAC_LENG(zz)+65536UL,lockrecip[*CAC_LOCK(zz)]);
            if (daval >= bestval) break;
        }
        if (daval < bestval)
        {
            bestval = daval; besto = o1; bestz = z;
            if (bestval == 0) break;
        }
    }

    if (bestval == 0x7fffffff)
        CACHE_ERROR("CACHE SPACE ALL LOCKED UP!");

    /* Invalidate all handles covered by the new block. */
    for (sucklen=-newbytes,suckz=bestz;sucklen<0;sucklen+=CAC_LENG(suckz++))
        if (*CAC_LOCK(suckz)) *(long *)CAC_HAND(suckz) = 0;

    /* Keep a single descriptor for the allocation. */
    suckz -= (bestz+1); cacnum -= suckz;
    copybufbyte(&cac[bestz+suckz],&cac[bestz],(cacnum-bestz)*sizeof(cactype));
    CAC_HAND(bestz) = (unsigned long)newhandle;
    *newhandle = (long)((unsigned long)cachestart + besto);
    CAC_LENG(bestz) = newbytes;
    CAC_LOCK(bestz) = newlockptr;
    cachecount += 1UL;

    /* Reuse or insert a free descriptor for the remaining space. */
    if (sucklen <= 0) return;

    bestz++;
    if (bestz == cacnum)
    {
        cacnum++;
        CAC_LENG(bestz) = sucklen;
        CAC_LOCK(bestz) = &zerochar;
        return;
    }

    if (*CAC_LOCK(bestz) == 0) { CAC_LENG(bestz) += sucklen; return; }

    cacnum++;
    for (z=cacnum-1;z>bestz;z--) cac[z] = cac[z-1];
    CAC_LENG(bestz) = sucklen;
    CAC_LOCK(bestz) = &zerochar;
}

void suckcache(long *suckptr)
{
    long i;

    /* A matching unlocked slot does not end the scan. */
    for (i = 0; i < cacnum; i++)
        if (CACHE_READ(i) == (long)suckptr)
        {
            if (*CAC_LOCK(i)) *(long *)CAC_HAND(i) = 0;
            CAC_LOCK(i) = &zerochar;
            CAC_HAND(i) = 0;

            /* Coalesce neighbours. Unlike the byte copy in allocache,
             * both original paths pass a byte size to a DWORD copy.
             * Preserve its full footprint on the flat DOS arena. */
            if ((i > 0) && (*CAC_LOCK(i-1) == 0))
            {
                CAC_LENG(i-1) += CAC_LENG(i);
                cacnum--;
                copybuf(&cac[i+1],&cac[i],(cacnum-i)*sizeof(cactype));
            }
            else if ((i < cacnum-1) && (*CAC_LOCK(i+1) == 0))
            {
                CAC_LENG(i+1) += CAC_LENG(i);
                cacnum--;
                copybuf(&cac[i+1],&cac[i],(cacnum-i)*sizeof(cactype));
            }
        }
}

void agecache(void)
{
    long cnt;
    char ch;

    if (agecount >= cacnum) agecount = cacnum-1;
    for (cnt=(cacnum>>4);cnt>=0;cnt--)
    {
        ch = (*CAC_LOCK(agecount));
        if (((ch-2)&255) < 198)
            (*CAC_LOCK(agecount)) = ch-1;

        agecount--; if (agecount < 0) agecount = cacnum-1;
    }
}

void reportandexit(void)
{
    long i, j;

    setvmode(0x3);
    printf("Cachesize = %ld\n",cachesize);
    printf("Cacnum = %ld\n",cacnum);
    j = 0;
    for (i = 0; i < cacnum; i++)
    {
        printf("%ld- ",i);
        printf("ptr: 0x%x, ",*(unsigned __near *)CAC_HAND(i));
        printf("leng: %ld, ",CAC_LENG(i));
        printf("lock: %ld\n",(long)*CAC_LOCK(i));
        j += (unsigned long)CAC_LENG(i);
    }
    printf("Cache length sum = %ld\n",j);
    exit(0);
}

#define MAXGROUPFILES 4
#define MAXOPENFILES 64

static char toupperlookup[256] =
{
    0x00,0x01,0x02,0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0a,0x0b,0x0c,0x0d,0x0e,0x0f,
    0x10,0x11,0x12,0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x1f,
    0x20,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28,0x29,0x2a,0x2b,0x2c,0x2d,0x2e,0x2f,
    0x30,0x31,0x32,0x33,0x34,0x35,0x36,0x37,0x38,0x39,0x3a,0x3b,0x3c,0x3d,0x3e,0x3f,
    0x40,0x41,0x42,0x43,0x44,0x45,0x46,0x47,0x48,0x49,0x4a,0x4b,0x4c,0x4d,0x4e,0x4f,
    0x50,0x51,0x52,0x53,0x54,0x55,0x56,0x57,0x58,0x59,0x5a,0x5b,0x5c,0x5d,0x5e,0x5f,
    0x60,0x41,0x42,0x43,0x44,0x45,0x46,0x47,0x48,0x49,0x4a,0x4b,0x4c,0x4d,0x4e,0x4f,
    0x50,0x51,0x52,0x53,0x54,0x55,0x56,0x57,0x58,0x59,0x5a,0x7b,0x7c,0x7d,0x7e,0x7f,
    0x80,0x81,0x82,0x83,0x84,0x85,0x86,0x87,0x88,0x89,0x8a,0x8b,0x8c,0x8d,0x8e,0x8f,
    0x90,0x91,0x92,0x93,0x94,0x95,0x96,0x97,0x98,0x99,0x9a,0x9b,0x9c,0x9d,0x9e,0x9f,
    0xa0,0xa1,0xa2,0xa3,0xa4,0xa5,0xa6,0xa7,0xa8,0xa9,0xaa,0xab,0xac,0xad,0xae,0xaf,
    0xb0,0xb1,0xb2,0xb3,0xb4,0xb5,0xb6,0xb7,0xb8,0xb9,0xba,0xbb,0xbc,0xbd,0xbe,0xbf,
    0xc0,0xc1,0xc2,0xc3,0xc4,0xc5,0xc6,0xc7,0xc8,0xc9,0xca,0xcb,0xcc,0xcd,0xce,0xcf,
    0xd0,0xd1,0xd2,0xd3,0xd4,0xd5,0xd6,0xd7,0xd8,0xd9,0xda,0xdb,0xdc,0xdd,0xde,0xdf,
    0xe0,0xe1,0xe2,0xe3,0xe4,0xe5,0xe6,0xe7,0xe8,0xe9,0xea,0xeb,0xec,0xed,0xee,0xef,
    0xf0,0xf1,0xf2,0xf3,0xf4,0xf5,0xf6,0xf7,0xf8,0xf9,0xfa,0xfb,0xfc,0xfd,0xfe,0xff,
};

static long numgroupfiles = 0;
static long gnumfiles[MAXGROUPFILES];
static long groupfil[MAXGROUPFILES] = {-1,-1,-1,-1};
static long groupfilpos[MAXGROUPFILES];
static char *gfilelist[MAXGROUPFILES];
static long *gfileoffs[MAXGROUPFILES];

static char filegrp[MAXOPENFILES];
static long filepos[MAXOPENFILES];
static long filehan[MAXOPENFILES] =
{
    -1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,
    -1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,
    -1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,
    -1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,
};

/* GRP files have a 16-byte header followed by 16-byte records.
 * A complete directory and its file ranges must fit a DOS file.
 * As in the original, each length is read before its first byte
 * becomes a terminator for the 12-byte filename. */
long initgroupfile(char *filename)
{
    union { char text[16]; long words[4]; } header;
    long i, j, k;

    if (numgroupfiles >= MAXGROUPFILES) return(-1);

    groupfil[numgroupfiles] = open(filename,O_BINARY|O_RDWR,S_IREAD);
    if (groupfil[numgroupfiles] != -1)
    {
        groupfilpos[numgroupfiles] = 0;
        read(groupfil[numgroupfiles],header.text,16);
        if ((header.text[0] != 'K') || (header.text[1] != 'e') || (header.text[2] != 'n') ||
             (header.text[3] != 'S') || (header.text[4] != 'i') || (header.text[5] != 'l') ||
             (header.text[6] != 'v') || (header.text[7] != 'e') || (header.text[8] != 'r') ||
             (header.text[9] != 'm') || (header.text[10] != 'a') || (header.text[11] != 'n'))
        {
            close(groupfil[numgroupfiles]);
            groupfil[numgroupfiles] = -1;
            return(-1);
        }
        gnumfiles[numgroupfiles] = header.words[3];

        if ((gfilelist[numgroupfiles] = (char *)kmalloc((unsigned long)gnumfiles[numgroupfiles]<<4)) == 0)
            { printf("Not enough memory for file grouping system\n"); exit(0); }
        if ((gfileoffs[numgroupfiles] = (long *)kmalloc((gnumfiles[numgroupfiles]+1UL)<<2)) == 0)
            { printf("Not enough memory for file grouping system\n"); exit(0); }

        read(groupfil[numgroupfiles],gfilelist[numgroupfiles],(unsigned long)gnumfiles[numgroupfiles]<<4);

        j = 0;
        for (i=0;i<gnumfiles[numgroupfiles];i++)
        {
            k = ((packed_word *)&gfilelist[numgroupfiles][(i<<4)+12])->window;
            gfilelist[numgroupfiles][(i<<4)+12] = 0;
            gfileoffs[numgroupfiles][i] = j;
            j += (unsigned long)k;
        }
        gfileoffs[numgroupfiles][gnumfiles[numgroupfiles]] = j;
    }
    numgroupfiles++;
    return(groupfil[numgroupfiles-1]);
}

void uninitgroupfile(void)
{
    long i;

    for (i=numgroupfiles-1;i>=0;i--)
        if (groupfil[i] != -1)
        {
            kfree(gfilelist[i]);
            kfree(gfileoffs[i]);
            close(groupfil[i]);
            groupfil[i] = -1;
        }
}

long kopen4load(char *filename, char searchfirst)
{
    long i, j, k, fil, newhandle;
    char bad, *gfileptr;

    newhandle = MAXOPENFILES-1;
    while (filehan[newhandle] != -1)
    {
        newhandle--;
        if (newhandle < 0)
        {
            printf("TOO MANY FILES OPEN IN FILE GROUPING SYSTEM!");
            exit(0);
        }
    }

    if (searchfirst == 0)
        if ((fil = open(filename,O_BINARY|O_RDONLY)) != -1)
        {
            filegrp[newhandle] = 255;
            filehan[newhandle] = fil;
            filepos[newhandle] = 0;
            return(newhandle);
        }
    for (k=numgroupfiles-1;k>=0;k--)
    {
        if (searchfirst != 0) k = 0;
        if (groupfil[k] != -1)
        {
            for (i=gnumfiles[k]-1;i>=0;i--)
            {
                gfileptr = (char *)&gfilelist[k][i<<4];

                bad = 0;
                for (j=0;j<13;j++)
                {
                    if (!filename[j]) break;
                    if (toupperlookup[filename[j]] != toupperlookup[gfileptr[j]])
                        { bad = 1; break; }
                }
                if (bad) continue;

                filegrp[newhandle] = k;
                filehan[newhandle] = i;
                filepos[newhandle] = 0;
                return(newhandle);
            }
        }
    }
    return(-1);
}

long kread(long handle, void *buffer, long leng)
{
    long i, filenum, groupnum;

    filenum = filehan[handle];
    groupnum = filegrp[handle];
    if (groupnum == 255) return(read(filenum,buffer,leng));

    if (groupfil[groupnum] != -1)
    {
        i = (unsigned long)gfileoffs[groupnum][filenum]+filepos[handle];
        if (i != groupfilpos[groupnum])
        {
            lseek(groupfil[groupnum],i+((gnumfiles[groupnum]+1UL)<<4),SEEK_SET);
            groupfilpos[groupnum] = i;
        }
        leng = min(leng, ((unsigned long)gfileoffs[groupnum][filenum+1] -
                          gfileoffs[groupnum][filenum]) - filepos[handle]);
        leng = read(groupfil[groupnum],buffer,leng);
        filepos[handle] += (unsigned long)leng;
        groupfilpos[groupnum] += (unsigned long)leng;
        return(leng);
    }

    return(0);
}

long klseek(long handle, long offset, long whence)
{
    long i, groupnum;

    groupnum = filegrp[handle];

    if (groupnum == 255) return(lseek(filehan[handle],offset,whence));
    if (groupfil[groupnum] != -1)
    {
        switch(whence)
        {
            case SEEK_SET: filepos[handle] = offset; break;
            case SEEK_END:
                i = filehan[handle];
                filepos[handle] = ((unsigned long)gfileoffs[groupnum][i+1]-gfileoffs[groupnum][i])+offset;
                break;
            case SEEK_CUR: filepos[handle] += (unsigned long)offset; break;
        }
        return(filepos[handle]);
    }
    return(-1);
}

long kfilelength(long handle)
{
    long i, groupnum;

    groupnum = filegrp[handle];
    if (groupnum == 255) return(filelength(filehan[handle]));
    i = filehan[handle];
    return((unsigned long)gfileoffs[groupnum][i+1]-gfileoffs[groupnum][i]);
}

void kclose(long handle)
{
    if (handle < 0) return;
    if (filegrp[handle] == 255) close(filehan[handle]);
    filehan[handle] = -1;
}

/* The delta codec operates on complete records. The caller supplies
 * positive sizes, a representable total length and complete LZW blocks.
 * The dictionary has room for the 256 literals plus a full block.
 * The packed stream has tail space for unaligned 32-bit windows. */
#define LZWSIZE 16384
/* The cache writes an integer offset; these typed views use the
 * same 32-bit representation on the target. */
typedef union {
    long address;
    char *bytes;
    short *words;
} cacheptr;
static cacheptr lzwbuf1, lzwbuf4, lzwbuf5;
static char lzwbuflock[5];
static cacheptr lzwbuf2, lzwbuf3;

void kdfread(void *buffer, size_t dasizeof, size_t count, long fil)
{
    long i, j, k, kgoal;
    short leng;
    char *ptr;

    lzwbuflock[0] = lzwbuflock[1] = lzwbuflock[2] = lzwbuflock[3] = lzwbuflock[4] = 200;
    if (lzwbuf1.bytes == NULL)
        allocache(&lzwbuf1.address,LZWSIZE+(LZWSIZE>>4),&lzwbuflock[0]);
    if (lzwbuf2.words == NULL)
        allocache(&lzwbuf2.address,(LZWSIZE+(LZWSIZE>>4))*2,&lzwbuflock[1]);
    if (lzwbuf3.words == NULL)
        allocache(&lzwbuf3.address,(LZWSIZE+(LZWSIZE>>4))*2,&lzwbuflock[2]);
    if (lzwbuf4.bytes == NULL)
        allocache(&lzwbuf4.address,LZWSIZE,&lzwbuflock[3]);
    if (lzwbuf5.bytes == NULL)
        allocache(&lzwbuf5.address,LZWSIZE+(LZWSIZE>>4),&lzwbuflock[4]);

    if (dasizeof > LZWSIZE) { count *= dasizeof; dasizeof = 1; }
    ptr = (char *)buffer;

    kread(fil,&leng,2); kread(fil,lzwbuf5.bytes,(long)leng);
    k = 0; kgoal = uncompress(lzwbuf5.bytes,(long)leng,lzwbuf4.bytes);

    copybufbyte(lzwbuf4.bytes,ptr,(long)dasizeof);
    k += (long)dasizeof;

    for (i = 1; i < count; i++)
    {
        if (k >= kgoal)
        {
            kread(fil,&leng,2); kread(fil,lzwbuf5.bytes,(long)leng);
            k = 0; kgoal = uncompress(lzwbuf5.bytes,(long)leng,lzwbuf4.bytes);
        }
        for (j = 0; j < dasizeof; j++)
            ptr[j+dasizeof] = ((ptr[j]+lzwbuf4.bytes[j+k])&255);
        k += dasizeof;
        ptr += dasizeof;
    }
    lzwbuflock[0] = lzwbuflock[1] = lzwbuflock[2] = lzwbuflock[3] = lzwbuflock[4] = 1;
}

void dfread(void *buffer, size_t dasizeof, size_t count, FILE *fil)
{
    long i, j, k, kgoal;
    short leng;
    char *ptr;

    lzwbuflock[0] = lzwbuflock[1] = lzwbuflock[2] = lzwbuflock[3] = lzwbuflock[4] = 200;
    if (lzwbuf1.bytes == NULL)
        allocache(&lzwbuf1.address,LZWSIZE+(LZWSIZE>>4),&lzwbuflock[0]);
    if (lzwbuf2.words == NULL)
        allocache(&lzwbuf2.address,(LZWSIZE+(LZWSIZE>>4))*2,&lzwbuflock[1]);
    if (lzwbuf3.words == NULL)
        allocache(&lzwbuf3.address,(LZWSIZE+(LZWSIZE>>4))*2,&lzwbuflock[2]);
    if (lzwbuf4.bytes == NULL)
        allocache(&lzwbuf4.address,LZWSIZE,&lzwbuflock[3]);
    if (lzwbuf5.bytes == NULL)
        allocache(&lzwbuf5.address,LZWSIZE+(LZWSIZE>>4),&lzwbuflock[4]);

    if (dasizeof > LZWSIZE) { count *= dasizeof; dasizeof = 1; }
    ptr = (char *)buffer;

    fread(&leng,2,1,fil); fread(lzwbuf5.bytes,(long)leng,1,fil);
    k = 0; kgoal = uncompress(lzwbuf5.bytes,(long)leng,lzwbuf4.bytes);

    copybufbyte(lzwbuf4.bytes,ptr,(long)dasizeof);
    k += (long)dasizeof;

    for (i = 1; i < count; i++)
    {
        if (k >= kgoal)
        {
            fread(&leng,2,1,fil); fread(lzwbuf5.bytes,(long)leng,1,fil);
            k = 0; kgoal = uncompress(lzwbuf5.bytes,(long)leng,lzwbuf4.bytes);
        }
        for (j = 0; j < dasizeof; j++)
            ptr[j+dasizeof] = ((ptr[j]+lzwbuf4.bytes[j+k])&255);
        k += dasizeof;
        ptr += dasizeof;
    }
    lzwbuflock[0] = lzwbuflock[1] = lzwbuflock[2] = lzwbuflock[3] = lzwbuflock[4] = 1;
}

void dfwrite(void *buffer, size_t dasizeof, size_t count, FILE *fil)
{
    long i, j, k;
    short leng;
    char *ptr;

    lzwbuflock[0] = lzwbuflock[1] = lzwbuflock[2] = lzwbuflock[3] = lzwbuflock[4] = 200;
    /* All five allocations share the first lock byte in the writer. */
    if (lzwbuf1.bytes == NULL)
        allocache(&lzwbuf1.address,LZWSIZE+(LZWSIZE>>4),lzwbuflock);
    if (lzwbuf2.words == NULL)
        allocache(&lzwbuf2.address,(LZWSIZE+(LZWSIZE>>4))*2,lzwbuflock);
    if (lzwbuf3.words == NULL)
        allocache(&lzwbuf3.address,(LZWSIZE+(LZWSIZE>>4))*2,lzwbuflock);
    if (lzwbuf4.bytes == NULL)
        allocache(&lzwbuf4.address,LZWSIZE,lzwbuflock);
    if (lzwbuf5.bytes == NULL)
        allocache(&lzwbuf5.address,LZWSIZE+(LZWSIZE>>4),lzwbuflock);

    if (dasizeof > LZWSIZE) { count *= dasizeof; dasizeof = 1; }
    ptr = (char *)buffer;

    copybufbyte(ptr,lzwbuf4.bytes,(long)dasizeof);
    k = dasizeof;

    if (k > LZWSIZE-dasizeof)
    {
        leng = (short)compress(lzwbuf4.bytes,k,lzwbuf5.bytes); k = 0;
        fwrite(&leng,2,1,fil); fwrite(lzwbuf5.bytes,(long)leng,1,fil);
    }

    for (i = 1; i < count; i++)
    {
        for (j = 0; j < dasizeof; j++)
            lzwbuf4.bytes[j+k] = ((ptr[j+dasizeof]-ptr[j])&255);
        k += dasizeof;
        if (k > LZWSIZE-dasizeof)
        {
            leng = (short)compress(lzwbuf4.bytes,k,lzwbuf5.bytes); k = 0;
            fwrite(&leng,2,1,fil); fwrite(lzwbuf5.bytes,(long)leng,1,fil);
        }
        ptr += dasizeof;
    }
    if (k > 0)
    {
        leng = (short)compress(lzwbuf4.bytes,k,lzwbuf5.bytes);
        fwrite(&leng,2,1,fil); fwrite(lzwbuf5.bytes,(long)leng,1,fil);
    }
    lzwbuflock[0] = lzwbuflock[1] = lzwbuflock[2] = lzwbuflock[3] = lzwbuflock[4] = 1;
}

long compress(char *lzwinbuf, long uncompleng, char *lzwoutbuf)
{
    long i, addr, newaddr, addrcnt, zx;
    packed_word *bits;
    long bytecnt1, bitcnt, numbits, oneupnumbits;
    packed_word *header;

    for (i=255;i>=0;i--) { lzwbuf1.bytes[i] = i; lzwbuf3.words[i] = (i+1)&255; }
    clearbuf(FP_OFF(lzwbuf2.words),256>>1,0xffffffff);
    clearbuf(FP_OFF(lzwoutbuf),((uncompleng+15)+3)>>2,0L);

    addrcnt = 256; bytecnt1 = 0; bitcnt = (4<<3);
    numbits = 8; oneupnumbits = (1<<8);
    do
    {
        addr = lzwinbuf[bytecnt1];
        do
        {
            bytecnt1++;
            if (bytecnt1 == uncompleng) break;
            if (lzwbuf2.words[addr] < 0) {lzwbuf2.words[addr] = addrcnt; break;}
            newaddr = lzwbuf2.words[addr];
            while (lzwbuf1.bytes[newaddr] != lzwinbuf[bytecnt1])
            {
                zx = lzwbuf3.words[newaddr];
                if (zx < 0) {lzwbuf3.words[newaddr] = addrcnt; break;}
                newaddr = zx;
            }
            if (lzwbuf3.words[newaddr] == addrcnt) break;
            addr = newaddr;
        } while (addr >= 0);
        /* Even the final, unused dictionary entry takes the next
         * byte from the flat cache arena. Keep that read at block end. */
        lzwbuf1.bytes[addrcnt] = *(char __near *)((unsigned long)lzwinbuf + bytecnt1);
        lzwbuf2.words[addrcnt] = -1;
        lzwbuf3.words[addrcnt] = -1;

        bits = (packed_word *)&lzwoutbuf[bitcnt>>3];
        bits->window |= (addr<<(bitcnt&7));
        bitcnt += numbits;
        if ((addr&((oneupnumbits>>1)-1)) > ((addrcnt-1)&((oneupnumbits>>1)-1)))
            bitcnt--;

        addrcnt++;
        if (addrcnt > oneupnumbits) { numbits++; oneupnumbits <<= 1; }
    } while ((bytecnt1 < uncompleng) && (bitcnt < (uncompleng<<3)));

    bits = (packed_word *)&lzwoutbuf[bitcnt>>3];
    bits->window |= (addr<<(bitcnt&7));
    bitcnt += numbits;
    if ((addr&((oneupnumbits>>1)-1)) > ((addrcnt-1)&((oneupnumbits>>1)-1)))
        bitcnt--;

    header = (packed_word *)lzwoutbuf;
    header->lengths[0] = (short)uncompleng;
    if (((bitcnt+7)>>3) < uncompleng)
    {
        header->lengths[1] = (short)addrcnt;
        return((bitcnt+7)>>3);
    }
    header->lengths[1] = (short)0;
    for (i=0;i<uncompleng;i++) lzwoutbuf[i+4] = lzwinbuf[i];
    return(uncompleng+4);
}

long uncompress(char *lzwinbuf, long compleng, char *lzwoutbuf)
{
    long strtot, currstr, numbits, oneupnumbits;
    long i, dat, leng, bitcnt, outbytecnt;
    packed_word *bits;
    packed_word *header;

    header = (packed_word *)lzwinbuf;
    strtot = (long)header->lengths[1];
    if (strtot == 0)
    {
        copybuf(lzwinbuf+4,lzwoutbuf,((compleng-4)+3)>>2);
        return((long)header->lengths[0]);
    }
    for (i=255;i>=0;i--) { lzwbuf2.words[i] = i; lzwbuf3.words[i] = i; }
    currstr = 256; bitcnt = (4<<3); outbytecnt = 0;
    numbits = 8; oneupnumbits = (1<<8);
    do
    {
        bits = (packed_word *)&lzwinbuf[bitcnt>>3];
        dat = ((bits->window>>(bitcnt&7)) & (oneupnumbits-1));
        bitcnt += numbits;
        if ((dat&((oneupnumbits>>1)-1)) > ((currstr-1)&((oneupnumbits>>1)-1)))
            { dat &= ((oneupnumbits>>1)-1); bitcnt--; }

        lzwbuf3.words[currstr] = dat;

        for(leng=0;dat>=256;leng++,dat=lzwbuf3.words[dat])
            lzwbuf1.bytes[leng] = lzwbuf2.words[dat];

        lzwoutbuf[outbytecnt++] = dat;
        for (i=leng-1;i>=0;i--) lzwoutbuf[outbytecnt++] = lzwbuf1.bytes[i];

        lzwbuf2.words[currstr-1] = dat; lzwbuf2.words[currstr] = dat;
        currstr++;
        if (currstr > oneupnumbits) { numbits++; oneupnumbits <<= 1; }
    } while (currstr < strtot);
    return((long)header->lengths[0]);
}

typedef char cache_dimensions[
    sizeof(long) == 4 && sizeof(void *) == 4 && sizeof(cactype) == 12 &&
    sizeof(packed_word) == 4 && sizeof(cacheptr) == 4 && (char)255 == 255 ? 1 : -1];
