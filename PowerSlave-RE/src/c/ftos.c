/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
#include "rtcvt.h"

extern double fabs(double);
extern double log10(double);
#pragma intrinsic(fabs, log10);
extern double floor(double);
extern void *memset(void *, int, unsigned);

static int MaxPrec = 17;

void _SetMaxPrec(int precision)
{
    MaxPrec = precision;
}

static int DoEFormat(char *p, int exponent, int digits, int width)
{
    char sign;
    int divisor, size, length;

    if (exponent < 0) {
        sign = '-';
        exponent = -exponent;
    } else {
        sign = '+';
    }

    divisor = 100;
    size = 3;
    if (exponent < divisor) {
        divisor = 10;
        size = 2;
        if (exponent < divisor) {
            size = 1;
            divisor = size;
        }
    }
    if (digits == 0) {
        digits = 2;
        if (size == 3)
            digits = size;
    }

    length = digits + 1;
    if (length <= width) {
        if (size <= digits) {
            *p++ = sign;
            while (digits > size) {
                *p++ = '0';
                --digits;
            }
            do {
                *p++ = exponent / divisor + '0';
                exponent %= divisor;
                divisor /= 10;
            } while (divisor);
        } else {
            length = size + 1;
        }
    }
    return length;
}

static char *DoFFormat(char *p, char *s, int dec, int precision)
{
    if (precision == 0 && dec <= 0) {
        *p++ = '0';
        *p++ = '.';
        return p;
    }
    while (dec > 0 && *s) {
        *p++ = *s++;
        --dec;
    }
    if (dec > 0) {
        do {
            *p++ = '0';
            --dec;
        } while (dec > 0);
    }
    *p++ = '.';
    if (precision > 0) {
        do {
            if (dec == 0)
                break;
            *p++ = '0';
            ++dec;
        } while (--precision);
    }
    if (precision > 0) {
        do {
            if (*s == 0)
                break;
            *p++ = *s++;
        } while (--precision);
        while (precision) {
            *p++ = '0';
            --precision;
        }
    }
    return p;
}

#ifdef RELEASE_EU
#define FIELD_BYTE(x) ((int)(x))
#else
#define FIELD_BYTE(x) (x)
#endif

static void AdjField(char *buffer, int length, int width)
{
    char second;

    if (length != width) {
        /* Keep the sign in front of any inserted leading zero. */
        second = buffer[1];
        do {
            --length;
            --width;
            buffer[width] = buffer[length];
        } while (length);
        if (FIELD_BYTE(buffer[0]) == '.') {
            buffer[--width] = '0';
        } else if ((FIELD_BYTE(buffer[0]) == '+' || FIELD_BYTE(buffer[0]) == '-') && FIELD_BYTE(second) == '.') {
            buffer[width] = '0';
            buffer[--width] = buffer[0];
        }
        memset(buffer, ' ', width);
    }
}

void _FtoS(char *buffer, const double *number, int precision, char plus,
           int width, int scale, int exp_width, char letter, char format)
{
    char digits[20];
    double magnitude;
    double value;
    int sign;
    int dec;
    char *p;
    char style;
    int length, n;

    if (__Nan_Inf(*number, digits)) {
        p = buffer;
        for (length = 0; digits[length]; ++length) {
            if (length < width)
                *p = digits[length];
            ++p;
        }
    } else {
        int exponent;
        /* General format chooses a style before rounding the digits. */
        style = format;
        if (FIELD_BYTE(format) == 'G') {
            magnitude = fabs(*number);
            if (magnitude != 0.0) {
                magnitude = log10(magnitude);
                exponent = (int)floor(magnitude);
                if (exponent < -4 || precision <= exponent) {
                    style = 'E';
                } else {
                    if (magnitude >= 0.0)
                        ++exponent;
                    precision -= exponent;
                    scale = 0;
                    style = 'F';
                }
            } else {
                scale = 0;
                style = 'F';
            }
        }
        if (FIELD_BYTE(style) == 'E' && (scale <= -precision || scale >= precision + 2)) {
overflow:
            memset(buffer, '*', width);
            return;
        }

        n = precision;
        if (FIELD_BYTE(format) == 'E') {
            if (scale > 0)
                ++n;
            else if (scale < 0)
                n += scale;
        }

        value = *number;
        if (value != 0.0 && FIELD_BYTE(style) != 'E' && scale)
            value = _Scale10V(value, scale);
        __cvt(value, n, &dec, &sign, style, digits);
        p = buffer;
        if (sign)
            *p++ = '-';
        else if (plus)
            *p++ = '+';

        if (FIELD_BYTE(style) == 'E') {
            p = DoFFormat(p, digits, scale, n - scale);
            length = p - buffer;
            if (letter && length < width) {
                *p++ = letter;
                ++length;
            }
            if (value != 0.0)
                dec -= scale;
            length += DoEFormat(p, dec, exp_width, width - length);
        } else {
            int used = p - buffer;
            if (width < used + (dec + 1 + n)) {
                length = width + 1;
            } else {
                p = DoFFormat(p, digits, dec, n);
                length = p - buffer;
            }
        }
    }
    if (length > width)
        goto overflow;
    AdjField(buffer, length, width);
}
