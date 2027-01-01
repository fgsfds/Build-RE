/* Reconstructed EPB remote ridicule archive reader. */
struct Header {
    char id[4];
    long count, offset;
};
struct FileEntry {
    long position, size;
    char name[8];
};
struct Lump {
    char name[8];
    long handle, position, size;
};
extern long numlumps;
extern unsigned char lumplockbyte[11];
extern long *lumpcache;
extern void *lump_directory;
#define lumpinfo ((struct Lump *)lump_directory)
extern long rts_started;
extern char adding_rts[], iwad_id[], rts_bad_id[], rts_no_memory[], rts_start[];
extern char rts_bad_length[], rts_bad_name[], rts_overflow[], rts_negative[], rts_bad_sound[];
extern long SafeOpenRead(const char *, long), IntelLong(long);
extern int SafeFileExists(const char *);
extern void SafeRead(long, void *, long);
extern void *SafeMalloc(unsigned long);
extern void SafeRealloc(void **, long);
extern int printf(const char *, ...), strncmp(const char *, const char *, unsigned);
extern char *strncpy(char *, const char *, unsigned);
extern long lseek(long, long, int);
extern void Error(char *, ...);
extern void *memset(void *, int, unsigned);
extern void allocache(long *, long, unsigned char *);
/* Watcom's checked stack allocation. The single explicit instruction
 * returns the new ESP. The frame pointer restores ESP on function exit. */
extern unsigned stackavail(void);
extern void *reserve_directory(unsigned);
#pragma aux reserve_directory = "sub esp,eax" parm nomemory [eax] value [esp] modify exact nomemory [esp];

/* The IWAD directory has 16-byte entries. The resident copy adds the
 * handle that remains open for lazy playback. As in the release, callers
 * supply complete, bounded archives and Error stops on I/O failure. */
void RTS_AddFile(char *filename)
{
    struct Header header;
    long handle;
    unsigned long i, length, space;
    struct FileEntry *file;
    struct Lump *lump;
    handle = SafeOpenRead(filename, 0);
    i = numlumps;
    printf(adding_rts, filename);
    SafeRead(handle, &header, sizeof(header));
    if (strncmp(header.id, iwad_id, 4))
        Error(rts_bad_id, filename);
    header.count = IntelLong(header.count);
    header.offset = IntelLong(header.offset);
    length = header.count * sizeof(struct FileEntry);
    space = (length + 3U) & ~3U;
    file = space < stackavail() ? reserve_directory(space) : 0;
    if (!file)
        Error(rts_no_memory);
    lseek(handle, header.offset, 0);
    SafeRead(handle, file, length);
    numlumps += (unsigned long)header.count;
    SafeRealloc(&lump_directory, numlumps * sizeof(struct Lump));
    lump = lumpinfo + i;
    for (; i < (unsigned long)numlumps; i++, lump++, file++) {
        lump->handle = handle;
        lump->position = IntelLong(file->position);
        lump->size = IntelLong(file->size);
        strncpy(lump->name, file->name, 8);
    }
}

void RTS_Init(char *filename)
{
    unsigned size;
    numlumps = 0;
    /* This five-byte seed is resized before the first directory write. */
    lump_directory = SafeMalloc(5);
    printf(rts_start);
    if (SafeFileExists(filename))
        RTS_AddFile(filename);
    if (numlumps) {
        size = numlumps * sizeof(long);
        lumpcache = SafeMalloc(size);
        memset(lumpcache, 0, size);
        rts_started = 1;
    }
}

/* Public sound numbers are zero-based. Slot zero in the archive is
 * reserved. Callers use at most ten sounds and names occupy eight bytes
 * without a terminator when full. */
int RTS_NumSounds(void)
{
    return numlumps - 1UL;
}

long RTS_SoundLength(long lump)
{
    lump += 1UL;
    if (lump >= numlumps)
        Error(rts_bad_length, (int)lump);
    return lumpinfo[lump].size;
}

char *RTS_GetSoundName(long lump)
{
    lump += 1UL;
    if (lump >= numlumps)
        Error(rts_bad_name, (int)lump);
    return lumpinfo[lump].name;
}

void RTS_ReadLump(long lump, void *dest)
{
    struct Lump *p;
    if (lump >= numlumps)
        Error(rts_overflow, (int)lump);
    if (lump < 0)
        Error(rts_negative, (int)lump);
    p = lumpinfo + lump;
    lseek(p->handle, p->position, 0);
    SafeRead(p->handle, dest, p->size);
}

void *RTS_GetSound(long lump)
{
    lump += 1UL;
    if ((unsigned long)lump >= (unsigned long)numlumps)
        Error(rts_bad_sound, (int)lump, (int)numlumps);
    /* The cache lock is a wrapping byte. A hit restores the floor of
     * 200 or increments a lock which is already at that level. */
    if (lumpcache[lump] == 0) {
        lumplockbyte[lump] = 200;
        allocache(&lumpcache[lump], RTS_SoundLength(lump - 1UL), &lumplockbyte[lump]);
        RTS_ReadLump(lump, (void *)lumpcache[lump]);
    } else if (lumplockbyte[lump] < 200) {
        lumplockbyte[lump] = 200;
    } else
        lumplockbyte[lump]++;
    return (void *)lumpcache[lump];
}
