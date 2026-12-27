/* MACT file services. See file_lib.c for source attribution. */
#ifndef MACT_FILE_LIB_H
#define MACT_FILE_LIB_H

enum { MACT_BINARY, MACT_TEXT };

int SafeOpen(const char *filename, int mode, int permission);
int SafeOpenWrite(const char *filename, int filetype);
int SafeOpenRead(const char *filename, int filetype);
int SafeOpenAppend(const char *filename, int filetype);
void SafeClose(int handle);
int SafeFileExists(const char *filename);
long SafeFileLength(int handle);
void SafeRead(int handle, void *buffer, long count);
void SafeWrite(int handle, void *buffer, long count);
long LoadFile(const char *filename, void **bufferptr);
void SaveFile(const char *filename, void *ptr, long count);

void GetPathFromEnvironment(char *fullname, const char *envname, const char *filename);
void DefaultExtension(char *path, const char *extension);
void DefaultPath(char *path, const char *basepath);
void ExtractFileBase(const char *path, char *dest);
char *GetPath(char *path, char *dir);

void OpenSoftwareError(void);
void CloseSoftwareError(void);
void SoftwareError(const char *fmt, ...);

#endif
