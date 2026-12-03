
#include <stdarg.h>
#include <string.h>

extern int vsprintf(char *buf, const char *fmt, va_list args);
extern int fMonoOpen;
extern int colCur;
extern int rowCur;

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
    char *p;
    if (!fMonoOpen) {
        return 0;
    }
    screen = (unsigned char *)(0xb0000 + ((rowCur + 1) * 80 + colCur) * 2);
    va_start(args, fmt);
    vsprintf(buf, fmt, args);
    va_end(args);
    p = buf;
    while (*p) {
        char ch = *p++;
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
            colCur += step;
            screen += step * 2;
            break;
        }
        case 10:
            goto newline;
        case 13:
            colCur = 0;
            screen = (unsigned char *)(0xb0000 + (rowCur + 1) * 80 * 2);
            break;
        case 27:
            if (p[0] == '[' && p[1] == '2' && p[2] == 'J') {
                CAFill((void *)0xb00a0, 0x780, 0x720);
                colCur = 0;
                rowCur = 0;
                p += 3;
            }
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
        }
    }
    return 1;
}

void CACopy(void *dst, const void *src, unsigned short words) {
    memcpy(dst, src, words * 2);
}

void CAFill(void *dst, unsigned short count, unsigned short fill) {
    memset(dst, fill, count * 2);
}

int MonoQuery(void) {
    return 1;
}
