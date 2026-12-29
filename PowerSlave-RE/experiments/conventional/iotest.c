/* Exercise the restored runtime in a fresh directory with no game files. */
#include "rtstream.h"

extern int puts(const char *);
extern RuntimeStream *fopen(const char *, const char *);
extern RuntimeStream *freopen(const char *, const char *, RuntimeStream *);
extern unsigned __open_flags(const char *);
extern int fclose(RuntimeStream *);
extern int flushall(void);
extern int fcloseall(void);
extern int fgetc(RuntimeStream *);
extern int fputc(int, RuntimeStream *);

static const char path[] = "STREAM.DAT";

static int check_file(void)
{
    RuntimeStream *file;
    if (__open_flags("x") != 0 || __open_flags("rb+") != 0x43
        || __open_flags("a+b") != 0xc3)
        return 1;
    if (fopen(path, "rb"))
        return 2;
    file = fopen(path, "wb");
    if (!file || fputc(0x1a, file) != 0x1a || fputc(0, file) != 0)
        return 3;
#ifdef RELEASE_EU
    /* The new opening ABI rejects bad modes before closing the stream. */
    if (freopen(path, "x", file))
        return 4;
#endif
    if (flushall() < 1 || fclose(file) != 0 || fclose(file) != -1)
        return 5;
    if (fopen(path, "ab") != file || fputc(0xff, file) != 0xff)
        return 6;
    if (freopen(path, "rb", file) != file)
        return 7;
    if (fgetc(file) != 0x1a || fgetc(file) != 0 || fgetc(file) != 0xff
        || fgetc(file) != -1)
        return 8;
    if (fcloseall() != 1 || fcloseall() != 0)
        return 9;
    return 0;
}

static int check_slots(void)
{
    RuntimeStream *slots[STREAM_SLOTS - STANDARD_STREAMS + 1];
    unsigned i, last = STREAM_SLOTS - STANDARD_STREAMS;
    for (i = 0; i <= last; ++i) {
        slots[i] = __allocfp(0);
        if (!slots[i] || __OpenStreams->stream != slots[i])
            return 10;
        if (!!(slots[i]->flags.word & HEAP_OWNED) != (i == last))
            return 11;
    }
    for (i = 0; i <= last; ++i)
        __freefp(slots[i]);
    if (__allocfp(0) != slots[last] || !(slots[last]->flags.word & HEAP_OWNED))
        return 12;
    __freefp(slots[last]);
    return 0;
}

int main(void)
{
    int status = check_file();
    if (!status)
        status = check_slots();
    if (status)
        return status;
    puts("Stream opening, closing and slot reuse passed");
    return 0;
}
