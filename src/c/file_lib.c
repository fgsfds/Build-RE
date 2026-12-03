extern int _access(const char *path, int mode);
extern long filelength(int fd);
extern int SafeOpenRead(const char *filename, int mode);
extern void *SafeMalloc(long size);
extern void SafeRead(int handle, void *buffer, long count);
extern void SafeClose(int handle);

int SafeFileExists(const char *filename) {
    return _access(filename, 0) == 0;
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
