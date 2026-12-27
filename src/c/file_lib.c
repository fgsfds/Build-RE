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

/* MACT file handling adapted from Deer-RE src/mact/file_lib.c.
 * PowerSlave tracks 20 handles and appends software errors to ERROR.TXT.
 * See docs/C-RESTORATION-PROGRESS.md for provenance and release evidence.
 */
#include <stdarg.h>
#include <string.h>
#include "file_lib.h"

#pragma intrinsic(strlen, strcat, strcpy)
extern int *__get_errno_ptr(void);
#define errno (*__get_errno_ptr())
extern char *strerror(int errnum);

extern int _access(const char *path, int mode);
extern long filelength(int fd);
extern int open(const char *path, int oflag, ...);
extern void SafeFree(void *ptr);
extern int read(int handle, void *buffer, unsigned len);
extern int write(int handle, void *buffer, unsigned len);
extern void *SafeMalloc(long size);
extern int vsprintf(char *buf, const char *fmt, va_list ap);
extern void Error(const char *fmt, ...);
extern int _toupper(int c);
extern int close(int handle);
extern char *getenv(const char *name);

/* Watcom DOS fcntl.h and sys/stat.h flags. */
enum {
    O_RDWR = 0x02, O_APPEND = 0x10, O_CREAT = 0x20, O_TRUNC = 0x40,
    O_TEXT = 0x100, O_BINARY = 0x200, S_IREAD = 0400, S_IWRITE = 0200
};

#define TRACKED_HANDLES 20
static char *FileNames[TRACKED_HANDLES] = { 0 };
static int SoftwareErrorStarted = 0;
static int SoftwareErrorHandle = 0;

int SafeOpen(const char *filename, int mode, int permission) {
    int handle;
    if (mode & O_CREAT) {
        handle = open(filename, mode, permission);
    } else {
        handle = open(filename, mode);
    }
    if (handle == -1) {
        Error("Error opening %s: %s\nflags: %ld", filename, strerror(errno), (long)mode);
    }
    if (handle < TRACKED_HANDLES) {
        if (FileNames[handle]) {
            SafeFree(FileNames[handle]);
        }
        FileNames[handle] = (char *)SafeMalloc(strlen(filename) + 1);
        strcpy(FileNames[handle], filename);
    }
    return handle;
}

int SafeOpenWrite(const char *filename, int filetype) {
    if (filetype == MACT_BINARY) {
        return SafeOpen(filename, O_BINARY | O_CREAT | O_TRUNC | O_RDWR, S_IREAD | S_IWRITE);
    } else if (filetype == MACT_TEXT) {
        return SafeOpen(filename, O_TEXT | O_CREAT | O_TRUNC | O_RDWR, S_IREAD | S_IWRITE);
    } else {
        Error("SafeOpenWrite: Illegal filetype specified");
        return -1;
    }
}

int SafeOpenRead(const char *filename, int filetype) {
    if (filetype == MACT_BINARY) {
        return SafeOpen(filename, O_BINARY, 0);
    } else if (filetype == MACT_TEXT) {
        return SafeOpen(filename, O_TEXT, 0);
    } else {
        Error("SafeOpenRead: Illegal filetype specified");
        return -1;
    }
}

int SafeOpenAppend(const char *filename, int filetype) {
    if (filetype == MACT_BINARY) {
        return SafeOpen(filename, O_BINARY | O_CREAT | O_APPEND | O_RDWR, S_IREAD | S_IWRITE);
    } else if (filetype == MACT_TEXT) {
        return SafeOpen(filename, O_TEXT | O_CREAT | O_APPEND | O_RDWR, S_IREAD | S_IWRITE);
    } else {
        Error("SafeOpenAppend: Illegal filetype specified");
        return -1;
    }
}

/* Watcom places the entry beside CloseSoftwareError and leaves two
 * return paths here, after SafeOpenAppend. Keep the definition in order. */
void SafeClose(int handle) {
    if (close(handle)) {
        if (handle < TRACKED_HANDLES) {
            Error("Unable to close file %s\n", FileNames[handle]);
        } else {
            Error("Unable to close file\n");
        }
    } else if (handle < TRACKED_HANDLES) {
        SafeFree(FileNames[handle]);
        FileNames[handle] = 0;
    }
}

int SafeFileExists(const char *filename) {
    return _access(filename, 0) == 0;
}

long SafeFileLength(int handle) {
    return filelength(handle);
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

long LoadFile(const char *filename, void **bufferptr) {
    int handle;
    long length;
    void *buffer;

    handle = SafeOpenRead(filename, MACT_BINARY);
    length = filelength(handle);
    buffer = SafeMalloc(length);
    *bufferptr = buffer;
    SafeRead(handle, buffer, length);
    SafeClose(handle);
    return length;
}

void SaveFile(const char *filename, void *ptr, long count) {
    int handle;
    handle = SafeOpenWrite(filename, MACT_BINARY);
    SafeWrite(handle, ptr, count);
    SafeClose(handle);
}

void GetPathFromEnvironment(char *fullname, const char *envname, const char *filename) {
    char *path = getenv(envname);
    if (path) {
        strcpy(fullname, path);
        /* The DOS code tests the terminator, even for a trailing slash. */
        if ((int)(signed char)fullname[strlen(fullname)] != '\\') {
            strcat(fullname, "\\");
        }
        strcat(fullname, filename);
    } else {
        strcpy(fullname, filename);
    }
}

void DefaultExtension(char *path, const char *extension) {
    char *src = path + strlen(path) - 1;
    while ((int)(signed char)*src != '\\' && src != path) {
        if ((int)(signed char)*src == '.') {
            return;
        }
        src--;
    }
    strcat(path, extension);
}

void DefaultPath(char *path, const char *basepath) {
    char temp[128];

    if ((int)(signed char)*path == '\\') {
        return;
    }
    strcpy(temp, path);
    strcpy(path, basepath);
    strcat(path, temp);
}

void ExtractFileBase(const char *path, char *dest) {
    const char *src = path + strlen(path) - 1;
    int length;

    while (src != path && (int)(signed char)src[-1] != '\\') {
        src--;
    }
    memset(dest, 0, 8);
    length = 0;
    while (*src && (int)(signed char)*src != '.') {
        if (++length == 9) {
            Error("Filename base of %s > 8 chars", path);
        }
        *dest++ = _toupper((int)(signed char)*src++);
    }
}

char *GetPath(char *path, char *dir) {
    int done = 0;
    int count = 0;

    if ((int)(signed char)*path == '\\') {
        path++;
    }
    while (!done) {
        *dir = *path;
        if (++count > 8) {
            Error("ERROR : Directory name can only be %d characters long.\n", 8);
        }
        path++;
        dir++;
        if ((int)(signed char)*path == '\\' || !*path) {
            done = 1;
        }
    }
    *dir = 0;
    return path;
}

void OpenSoftwareError(void) {
    if (SoftwareErrorStarted == 0) {
        SoftwareErrorHandle = SafeOpenWrite("ERROR.TXT", MACT_TEXT);
        SoftwareErrorStarted = 1;
    } else {
        SoftwareErrorHandle = SafeOpenAppend("ERROR.TXT", MACT_TEXT);
    }
}

void CloseSoftwareError(void) {
    SafeClose(SoftwareErrorHandle);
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
