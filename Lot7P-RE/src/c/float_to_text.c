#include "floatfmt.h"

int lot7p_classify(double, char *);
#pragma aux lot7p_classify parm routine [] value [eax] modify exact [eax]
double lot7p_scale_decimal(double, int);
#pragma aux lot7p_scale_decimal parm routine [] value [8087] modify exact []
char *lot7p_format_decimal(double, int, int *, int *, int, char *);
#pragma aux lot7p_format_decimal parm routine [] value [eax] modify exact [eax]

/* Watcom 9.01 recognizes these intrinsic names. With -om the logarithm
   is evaluated on the x87 stack. The integer cast calls __CHP. */
extern double _inline_fabs(double);
extern double __LOG10(double);

/* The caller supplies a positive length no greater than width. */
void lot7p_adjust_field(char *buffer, int length, int width)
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
        if (buffer[0] == '.') {
            buffer[--width] = '0';
        } else if ((buffer[0] == '+' || buffer[0] == '-') && second == '.') {
            buffer[width] = '0';
            buffer[--width] = buffer[0];
        }
        lot7p_fill_bytes(buffer, ' ', width);
    }
}

void lot7p_float_to_text(char *buffer, const double *number, int precision, char plus,
                         int width, int scale, int exp_width, char letter, char format)
{
    char digits[20];
    double magnitude;
    double value;
    int dec;
    int sign;
    char *p;
    char style;
    int length, n;

    if (lot7p_classify(*number, digits)) {
        p = buffer;
        for (length = 0; digits[length]; ++p) {
            if (length < width)
                *p = digits[length];
            ++length;
        }
    } else {
        int exponent;
        /* General format chooses a style before rounding the digits. */
        style = format;
        if (format == 'G') {
            magnitude = _inline_fabs(*number);
            if (magnitude != 0.0) {
                magnitude = __LOG10(magnitude);
                /* The original conversion truncates toward zero here. */
                exponent = (int)magnitude;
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
        if (style == 'E' && (scale <= -precision || scale >= precision + 2)) {
overflow:
            lot7p_fill_bytes(buffer, '*', width);
            return;
        }

        n = precision;
        if (format == 'E') {
            if (scale > 0)
                ++n;
            else if (scale < 0)
                n += scale;
        }

        value = *number;
        if (value != 0.0 && style != 'E' && scale)
            value = lot7p_scale_decimal(value, scale);
        lot7p_format_decimal(value, n, &dec, &sign, style, digits);
        p = buffer;
        if (sign)
            *p++ = '-';
        else if (plus)
            *p++ = '+';

        if (style == 'E') {
            p = lot7p_format_mantissa(p, digits, scale, n - scale);
            length = p - buffer;
            if (letter && length < width) {
                *p++ = letter;
                ++length;
            }
            if (value != 0.0)
                dec -= scale;
            length += lot7p_format_exponent(p, dec, exp_width, width - length);
        } else {
            int used = p - buffer;
            if (width < (dec + 1 + n) + used) {
                length = width + 1;
            } else {
                p = lot7p_format_mantissa(p, digits, dec, n);
                length = p - buffer;
            }
        }
    }
    if (length > width)
        goto overflow;
    lot7p_adjust_field(buffer, length, width);
}
