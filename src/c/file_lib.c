#include <stdarg.h>
#include <string.h>
#pragma intrinsic(strlen, strcat, strcpy)
extern int *__get_errno_ptr(void);
#define errno (*__get_errno_ptr())
extern char *strerror(int errnum);

extern int _access(const char *path, int mode);
extern long filelength(int fd);
int SafeOpen(const char *filename, int mode, int permission);
extern int open(const char *path, int oflag, ...);
extern void SafeFree(void *ptr);
extern int SafeOpenAppend(const char *filename, int filetype);
extern int read(int handle, void *buffer, unsigned len);
extern int write(int handle, void *buffer, unsigned len);
extern void *SafeMalloc(long size);
extern void SafeRead(int handle, void *buffer, long count);
extern void SafeWrite(int handle, void *buffer, long count);
extern void SafeClose(int handle);
extern int vsprintf(char *buf, const char *fmt, va_list ap);
extern void Error(const char *fmt, ...);
extern int _toupper(int c);

extern int SoftwareErrorHandle;
extern int SoftwareErrorStarted;
extern char *FileNames[];

int SafeFileExists(const char *filename) {
    return _access(filename, 0) == 0;
}

long SafeFileLength(int handle) {
    return filelength(handle);
}

int SafeOpenWrite(const char *filename, int filetype) {
    if (filetype == 0) {
        return SafeOpen(filename, 0x262, 0x180);
    } else if (filetype == 1) {
        return SafeOpen(filename, 0x162, 0x180);
    } else {
        Error("SafeOpenWrite: Illegal filetype specified");
        return -1;
    }
}

int SafeOpenRead(const char *filename, int filetype) {
    if (filetype == 0) {
        return SafeOpen(filename, 0x200, 0);
    } else if (filetype == 1) {
        return SafeOpen(filename, 0x100, 0);
    } else {
        Error("SafeOpenRead: Illegal filetype specified");
        return -1;
    }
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

void SafeRead(int handle, void *buffer, long count) {
    unsigned iocount;
    int r;
    while (count) {
        iocount = count > 0x7fff ? 0x7fff : count;
        r = read(handle, buffer, iocount);
        if (r != iocount) {
            Error("File read failure read only %ld bytes out of %ld from file %s",
                  (long)r, (long)iocount, FileNames[handle]);
        }
        buffer = (void *)((unsigned char *)buffer + iocount);
        count -= iocount;
    }
}

void SafeWrite(int handle, void *buffer, long count) {
    unsigned iocount;
    while (count) {
        iocount = count > 0x7fff ? 0x7fff : count;
        if (write(handle, buffer, iocount) != iocount) {
            Error("File write failure writing %ld bytes to file %s", count, FileNames[handle]);
        }
        buffer = (void *)((unsigned char *)buffer + iocount);
        count -= iocount;
    }
}

void DefaultExtension(char *path, const char *extension) {
    char *src = path + strlen(path) - 1;
    while (*src != '\\' && src != path) {
        if (*src == '.') {
            return;
        }
        src--;
    }
    strcat(path, extension);
}

void OpenSoftwareError(void) {
    if (SoftwareErrorStarted == 0) {
        SoftwareErrorHandle = SafeOpenWrite("ERROR.TXT", 1);
        SoftwareErrorStarted = 1;
    } else {
        SoftwareErrorHandle = SafeOpenAppend("ERROR.TXT", 1);
    }
}

void SoftwareError(const char *fmt, ...) {
    char msg[400];
    va_list ap;
    va_start(ap, fmt);
    vsprintf(msg, fmt, ap);
    va_end(ap);
    OpenSoftwareError();
    SafeWrite(SoftwareErrorHandle, msg, strlen(msg));
    SafeClose(SoftwareErrorHandle);
}

int SafeOpen(const char *filename, int mode, int permission) {
    int handle;
    if (mode & 0x20) {
        handle = open(filename, mode, permission);
    } else {
        handle = open(filename, mode);
    }
    if (handle == -1) {
        Error("Error opening %s: %s\nflags: %ld", filename, strerror(errno), (long)mode);
    }
    if (handle < 20) {
        if (FileNames[handle]) {
            SafeFree(FileNames[handle]);
        }
        FileNames[handle] = (char *)SafeMalloc(strlen(filename) + 1);
        strcpy(FileNames[handle], filename);
    }
    return handle;
}
