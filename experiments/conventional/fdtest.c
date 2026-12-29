/* Standalone descriptor and stream tests. Claim both files exclusively. */
#include "rtargs.h"
#include "rtmode.h"
#include "rtstream.h"

extern int open(const char *, int, ...);
extern int close(int);
extern int __close(int);
extern int write(int, const void *, unsigned);
extern int __qread(int, void *, unsigned);
extern long lseek(int, long, int);
extern long _lseek(int, long, int);
extern long tell(int);
extern long filelength(int);
extern int isatty(int);
extern int access(const char *, int);
extern int _access(const char *, int);
extern int remove(const char *);
extern int unlink(const char *);
extern RuntimeStream *fopen(const char *, const char *);
extern int fclose(RuntimeStream *);
extern void __ioalloc(RuntimeStream *);
extern char *fgets(char *, int, RuntimeStream *);
extern long ftell(RuntimeStream *);
extern int vprintf(const char *, char **);

static const char path[] = "FDTEST.DAT";
static const char scratch[] = "FDTEST.TMP";

static int descriptors(void)
{
    static const unsigned char bytes[] = { 'a', 'b', '\n', 'c', 0x1a, 0xff };
    unsigned char data[8];
    int fd;

    if (__IOMode(-1) != 0 || __IOMode(20) != 0 || access(path, 0) != -1)
        return 1;
    fd = open(path, 0x622, 0x180);
    if (fd < 0 || isatty(fd) || (__IOMode(fd) & 3) != 3)
        return 2;
    if (write(fd, bytes, sizeof(bytes)) != sizeof(bytes) ||
        lseek(fd, -4, 1) != 2 || filelength(fd) != 6 || tell(fd) != 2)
        return 3;
    if (__qread(fd, data, sizeof(data)) != 4 || data[0] != '\n' ||
        data[1] != 'c' || data[2] != 0x1a || data[3] != 0xff)
        return 4;
    /* Exercise both words of the offset and position without extending the file. */
    if (_lseek(fd, 65539, 0) != 65539 || tell(fd) != 65539 ||
        lseek(fd, -1, 2) != 5 || __qread(fd, data, 1) != 1 || data[0] != 0xff ||
        __qread(fd, data, 1) || close(fd) || (__IOMode(fd) & 3))
        return 5;
    if (_access(path, 0) || __qread(fd, data, 1) != -1 ||
        filelength(fd) != -1 || __close(fd) != -1)
        return 6;
    fd = open(scratch, 0x621, 0x180);
    if (fd < 0 || __close(fd) || remove(scratch) || unlink(scratch) != -1)
        return 7;
    return 0;
}

static int lines(void)
{
    char line[10];
    RuntimeStream *file = fopen(path, "rb");
    if (!file)
        return 8;
    if (!file->buffer)
        __ioalloc(file);
    if (!file->buffer || ftell(file) != 0 || fgets(line, sizeof(line), file) != line ||
        line[0] != 'a' || line[1] != 'b' || line[2] != '\n' || line[3] || ftell(file) != 3)
        return 9;
    if (fgets(line, 2, file) != line || line[0] != 'c' || line[1] || ftell(file) != 4)
        return 10;
    if (fgets(line, sizeof(line), file) != line || line[0] != 0x1a ||
        (unsigned char)line[1] != 0xff || line[2] || ftell(file) != 6 ||
        fgets(line, sizeof(line), file) != 0 || fclose(file))
        return 11;
    return 0;
}

static int report(const char *format, ...)
{
    RuntimeArguments args;
    START_ARGUMENTS(args, format);
    return vprintf(format, args);
}

int main(void)
{
    int result = descriptors();
    if (!result)
        result = lines();
    if (result)
        return result;
    return report("DOS descriptors and %d stream reads passed\n", 3) < 0 ? 12 : 0;
}
