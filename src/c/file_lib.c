extern int _access(const char *path, int mode);
extern long filelength(int fd);
extern int SafeOpenRead(const char *filename, int mode);
extern int SafeOpenWrite(const char *filename, int mode);
extern void *SafeMalloc(long size);
extern void SafeRead(int handle, void *buffer, long count);
extern void SafeWrite(int handle, void *buffer, long count);
extern void SafeClose(int handle);

int SafeFileExists(const char *filename) {
    return _access(filename, 0) == 0;
}

long SafeFileLength(int handle) {
    return filelength(handle);
}

long LoadFile(const char *filename, void **bufferptr) {
    int handle;
    long length;
    void *buffer;

    handle = SafeOpenRead(filename, 0);
    length = filelength(handle);
    buffer = SafeMalloc(length);
    *bufferptr = buffer;
    SafeRead(handle, buffer, length);
    SafeClose(handle);
    return length;
}

void SaveFile(const char *filename, void *ptr, long count) {
    int handle;
    handle = SafeOpenWrite(filename, 0);
    SafeWrite(handle, ptr, count);
    SafeClose(handle);
}
