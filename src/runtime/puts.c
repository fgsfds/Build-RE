#include "rtstream.h"

extern RuntimeStream __iob[];
extern int fputs(const char *, RuntimeStream *);
extern int fputc(int, RuntimeStream *);

int puts(const char *text)
{
    int count = fputs(text, &__iob[1]);
    if (count != -1) {
        int c = fputc('\n', &__iob[1]);
        if (c != '\n')
            return c;
        return count + 1;
    }
    return count;
}
