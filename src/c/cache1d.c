extern void _nfree(void *ptr);
extern int close(int fd);
extern long filelength(int fd);
extern void uninitcache(char dacachewait);
extern long _lseek(int fd, long offset, int origin);

extern long cachestart;
extern long cachesize;
extern long cacheplc;
extern long cachelistplc;
extern long cachelistend;
extern long groupfil;
extern void *filelist;
extern long *fileoffs;
extern long filepos[];
extern long filehandle[];

void initcache(long dacachestart, long dacachesize) {
    uninitcache(1);
    cachesize = dacachesize;
    cachestart = dacachestart;
    cacheplc = 0;
    cachelistplc = 0;
    cachelistend = 0;
}

void uninitgroupfile(void) {
    if (groupfil != -1) {
        _nfree(filelist);
        _nfree(fileoffs);
        close(groupfil);
        groupfil = -1;
    }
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
