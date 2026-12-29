// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef CACHE1D_H
#define CACHE1D_H

void initcache(long address, long size);
void uninitcache(char clear);
void allocache(long *newhandle, long newbytes, unsigned char *newlockptr);

long initgroupfile(const char *name);
void uninitgroupfile(void);
long kopen4load(const char *filename, char searchfirst);
long kread(long handle, void *buffer, long length);
long klseek(long handle, long offset, long whence);
long kfilelength(long handle);
void kclose(long handle);

#endif
