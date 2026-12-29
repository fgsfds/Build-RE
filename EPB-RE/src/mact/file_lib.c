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

/* MACT file and DOS path routines adapted from Deer-RE and the
 * ROTT RT_UTIL.C environment, default path and filename routines.
 * FileNames tracks the low 20 handles. A read or write error indexes
 * this table directly. SetExtension expects an existing extension. */

#include "mactcrt.h"
extern char *strcpy(char *, const char *);
#pragma intrinsic(strcpy)
extern unsigned strlen(const char *);
extern char *strcat(char *, const char *);
#pragma intrinsic(strlen, strcat)
extern int *__get_errno_ptr(void);
#define errno (*__get_errno_ptr())
#define O_RDONLY 0
#define O_RDWR 2
#define O_APPEND 16
#define O_CREAT 32
#define O_TRUNC 64
#define O_TEXT 256
#define O_BINARY 512
#define S_IREAD 256
#define S_IWRITE 128
extern int open(const char *, int, ...);
extern int close(int);
extern int access(const char *, int);
extern long filelength(int);
extern int read(int, void *, unsigned);
extern int write(int, const void *, unsigned);
extern char *strerror(int);
extern char *getenv(const char *);
extern int chdir(const char *);
extern int toupper(int);
extern int tolower(int);
extern void _dos_setdrive(unsigned, unsigned *);
extern void _dos_getdrive(unsigned *);
#include "types.h"
#include "file_lib.h"
#include "util_lib.h"

#define SLASHES '\\'
#define MAXCHARS 8

boolean ChangeDrive(char *drive);
static char *FileNames[20] = {0};

int32 SafeOpen(const char *filename, int mode, int sharemode)
{
    int32 handle;
    if (mode & O_CREAT)
        handle = open(filename, mode, sharemode);
    else
        handle = open(filename, mode);
    if (handle == -1)
        Error("Error opening %s: %s\n\0\0", filename, strerror(errno));
    if (handle < 20) {
        if (FileNames[handle])
            SafeFree(FileNames[handle]);
        FileNames[handle] = (char *)SafeMalloc(strlen(filename) + 1);
        strcpy(FileNames[handle], filename);
    }
    return handle;
}

int32 SafeOpenWrite(const char *filename, int32 filetype)
{
    if (filetype == 0)
        return SafeOpen(filename, O_RDWR | O_CREAT | O_TRUNC | O_BINARY, S_IREAD | S_IWRITE);
    else if (filetype == 1)
        return SafeOpen(filename, O_RDWR | O_CREAT | O_TRUNC | O_TEXT, S_IREAD | S_IWRITE);
    else {
        Error("SafeOpenWrite: Illegal filetype specified\0\0");
        return -1;
    }
}

int32 SafeOpenRead(const char *filename, int32 filetype)
{
    if (filetype == 0)
        return SafeOpen(filename, O_RDONLY | O_BINARY, 0);
    else if (filetype == 1)
        return SafeOpen(filename, O_RDONLY | O_TEXT, 0);
    else {
        Error("SafeOpenRead: Illegal filetype specified\0\0\0");
        return -1;
    }
}

int32 SafeOpenAppend(const char *filename, int32 filetype)
{
    if (filetype == 0)
        return SafeOpen(filename, O_RDWR | O_CREAT | O_APPEND | O_BINARY, S_IREAD | S_IWRITE);
    else if (filetype == 1)
        return SafeOpen(filename, O_RDWR | O_CREAT | O_APPEND | O_TEXT, S_IREAD | S_IWRITE);
    else {
        Error("SafeOpenAppend: Illegal filetype specified\0");
        return -1;
    }
}

void SafeClose(int32 handle)
{
    if (close(handle)) {
        if (handle < 20)
            Error("Unable to close file %s\n\0\0\0", FileNames[handle]);
        else
            Error("Unable to close file\n\0\0");
    } else if (handle < 20) {
        SafeFree(FileNames[handle]);
        FileNames[handle] = NULL;
    }
}

boolean SafeFileExists(const char *filename)
{
    return !access(filename, 0);
}

long SafeFileLength(int32 handle)
{
    return filelength(handle);
}

void SafeRead(int32 handle, void *buffer, long count)
{
    unsigned iocount;
    while (count) {
        iocount = count > 0x7fff ? 0x7fff : count;
        if (read(handle, buffer, iocount) != iocount)
            Error("File read failure %s reading %ld bytes from file %s", strerror(errno), count,
                  FileNames[handle]);
        buffer = (void *)((byte *)buffer + iocount);
        count -= iocount;
    }
}

void SafeWrite(int32 handle, void *buffer, long count)
{
    unsigned iocount;
    while (count) {
        iocount = count > 0x7fff ? 0x7fff : count;
        if (write(handle, buffer, iocount) != iocount)
            Error("File write failure %s writing %ld bytes to file %s\0", strerror(errno),
                  count, FileNames[handle]);
        buffer = (void *)((byte *)buffer + iocount);
        count -= iocount;
    }
}

int32 LoadFile(const char *filename, void **bufferptr)
{
    int handle;
    long length;

    handle = SafeOpenRead(filename, 0);
    length = filelength(handle);
    *bufferptr = SafeMalloc(length);
    SafeRead(handle, *bufferptr, length);
    SafeClose(handle);
    return length;
}

void SaveFile(const char *filename, void *buffer, long count)
{
    int handle;

    handle = SafeOpenWrite(filename, 0);
    SafeWrite(handle, buffer, count);
    SafeClose(handle);
}

void GetPathFromEnvironment(char *fullname, const char *envname, const char *filename)
{
    char *path;

    path = getenv(envname);

    if (path != NULL) {
        strcpy(fullname, path);
        if (fullname[strlen(fullname)] != '\\') {
            strcat(fullname, "\\\0\0");
        }
        strcat(fullname, filename);
    } else {
        strcpy(fullname, filename);
    }
}

void DefaultExtension(char *path, const char *extension)
{
    char *src;
    //
    // if path doesn't have a .EXT, append extension
    // (extension should include the .)
    //
    src = path + strlen(path) - 1;

    while (*src != '\\' && src != path) {
        if (*src == '.')
            return; // it has an extension
        src--;
    }

    strcat(path, extension);
}

void DefaultPath(char *path, const char *basepath)
{
    char temp[128];

    if (path[0] == '\\')
        return; // absolute path location
    strcpy(temp, path);
    strcpy(path, basepath);
    strcat(path, temp);
}

void ExtractFileBase(char *path, char *dest)
{
    char *src;
    int length;

    src = path + strlen(path) - 1;

    //
    // back up until a \ or the start
    //
    while (src != path && *(src - 1) != '\\')
        src--;

    //
    // copy up to eight characters
    //
    memset(dest, 0, 8);
    length = 0;
    while (*src && *src != '.') {
        if (++length == 9)
            Error("Filename base of %s > 8 chars\0\0", path);
        *dest++ = tolower(*src++);
    }
}

boolean GetExtension(char *filename, char *extension)
{
    char *src;
    src = filename + strlen(filename) - 1;
    while (src != filename && *(src - 1) != '.')
        src--;
    if (src == filename)
        return false;
    strcpy(extension, src);
    return true;
}

void SetExtension(char *filename, const char *extension)
{
    char *src;
    src = filename + strlen(filename) - 1;
    while (src != filename && *(src - 1) != '.')
        src--;
    src--;
    *src = 0;
    strcat(src, extension);
}

char *GetPath(char *path, char *dir)
{
    boolean done = 0;
    char *dr = dir;
    int cnt = 0;

    if (*path == SLASHES)
        path++;

    while (!done) {
        *dr = *path;

        cnt++;              // make sure the number of characters in the dir
        if (cnt > MAXCHARS) // name doesn't exceed acceptable limits.
            Error("ERROR : Directory name can only be %d characters long.\n", MAXCHARS);

        path++;
        dr++;

        if ((*path == SLASHES) || (*path == '\0'))
            done = true;
    }

    *dr = 0;
    return (path);
}

boolean ChangeDirectory(char *path)
{
    char *p;
    char dir[9];
    char *d;

    d = &dir[0];
    p = path;
    memset(dir, 0, 9);

    // Check for a drive at the beginning of the path
    if (*(p + 1) == ':') {
        *d++ = *p++; // drive letter
        *d++ = *p++; // colon

        if (ChangeDrive(dir) == false)
            return (false);
    }

    if (*p == SLASHES) {
        chdir("\\");
        p++;
    }

    d = &dir[0];
    while (*p) {
        p = GetPath(p, d);

        if (chdir(d) == -1)
            return (false);
    }

    return (true);
}

boolean ChangeDrive(char *drive)
{
    unsigned d, total, tempd;

    d = toupper(*drive);

    d = d - 'A' + 1;

    _dos_setdrive(d, &total);
    _dos_getdrive(&tempd);

    if (d != tempd)
        return (false);

    return (true);
}
