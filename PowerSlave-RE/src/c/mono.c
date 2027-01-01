
#include <stdarg.h>
#include <string.h>

extern int vsprintf(char *buf, const char *fmt, va_list args);
extern int fMonoOpen;
extern int colCur;
extern int rowCur;

/* In these DOS builds the forward dword/byte copy is valid for
 * scrolling toward lower addresses, including overlapping rows. */
extern void *monoCopyForward(void *dst, const void *src, unsigned count);
#pragma aux monoCopyForward "memcpy_";

void CACopy(void *dst, const void *src, unsigned short words);
void CAFill(void *dst, unsigned short count, unsigned short fill);

void MonoClear(void) {
    if (fMonoOpen) {
        CAFill((void *)0xb00a0, 0x780, 0x720);
        colCur = 0;
        rowCur = 0;
    }
}

int MonoInUse(void) {
    return 0;
}

int MonoClose(void) {
    if (!fMonoOpen) {
        return 0;
    }
    fMonoOpen = 0;
    return 1;
}

int MonoOut(const char *fmt, ...) {
    char buf[256];
    va_list args;
    unsigned char *screen;
    char ch;
    if (!fMonoOpen) {
        return 0;
    }
    screen = (unsigned char *)(0xb0000 + ((rowCur + 1) * 80 + colCur) * 2);
    va_start(args, fmt);
    vsprintf(buf, fmt, args);
    va_end(args);
    /* As in the DOS formatter, the output including the terminator
     * must fit in buf and escape sequences must be complete. */
    fmt = buf;
    while ((ch = *fmt++) != 0) {
        switch (ch) {
        case 7:
            break;
        case 8:
            if (colCur > 0) {
                colCur--;
                screen -= 2;
                screen[0] = ' ';
                screen[1] = 7;
            }
            break;
        case 9: {
            int step = 8 - (colCur % 8);
            screen += step * 2;
            colCur += step;
            break;
        }
        case 10:
            goto newline;
        case 13:
            colCur = 0;
            screen = (unsigned char *)(0xb0000 + ((rowCur + 1) * 80 + colCur) * 2);
            break;
        default:
            screen[1] = 7;
            screen[0] = (unsigned char)ch;
            screen += 2;
            colCur++;
            if (colCur >= 80) {
            newline:
                colCur = 0;
                rowCur++;
                if (rowCur >= 24) {
                    CACopy((void *)0xb00a0, (const void *)0xb0140, 0x730);
                    CAFill((void *)0xb0f00, 0x50, 0x720);
                    rowCur = 23;
                }
                screen = (unsigned char *)(0xb0000 + ((rowCur + 1) * 80 + colCur) * 2);
            }
            break;
        case 27:
            /* The cursor is already past ESC. The original skips the
             * next byte and tests three bytes starting one farther on. */
            if ((int)(signed char)fmt[1] == '[' &&
                (int)(signed char)fmt[2] == '2' &&
                (int)(signed char)fmt[3] == 'J') {
                CAFill((void *)0xb00a0, 0x780, 0x720);
                colCur = 0;
                rowCur = 0;
                fmt += 3;
            }
            break;
        }
    }
    return 1;
}

void CACopy(void *dst, const void *src, unsigned short words) {
    monoCopyForward(dst, src, words * 2);
}

void CAFill(void *dst, unsigned short count, unsigned short fill) {
    memset(dst, fill, count * 2);
}

int MonoQuery(void) {
    return 1;
}
