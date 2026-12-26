#define NEGATIVE 1
#define EXP_NEGATIVE 2
#define DIGIT 4
#define POINT 8
#define MAX_DIGITS 17

void lot7p_digits_to_double(char *, double *);
#pragma aux lot7p_digits_to_double parm [eax] [edx] modify exact [eax]
void lot7p_range_errno(void);
#pragma aux lot7p_range_errno modify exact [eax]
double lot7p_scale_decimal(double, int);
#pragma aux lot7p_scale_decimal parm routine [] value [8087] modify exact []
extern const double lot7p_huge;
double lot7p_parse_floating_text(const char *, char **);
#pragma aux lot7p_parse_floating_text parm [eax] [edx] value [8087] modify exact [eax edx]

double lot7p_parse_floating_text(const char *text, char **endptr)
{
    int places;
    const char *mark;
    const char *end;
    double value;
    char digits[MAX_DIGITS + 1];
    int n, exponent;
    unsigned char flags, nonzero, ch;

    end = text;
    while ((ch = *text) == ' ' || (ch >= '\t' && ch <= '\r'))
        ++text;
    flags = 0;
    if (ch == '+')
        ++text;
    else if (ch == '-') {
        flags = NEGATIVE;
        ++text;
    }

    /* Count every significant digit and retain only the first 17. */
    n = 0;
    places = 0;
    nonzero = '0';
    for (;;) {
        ch = *text++;
        if (ch == '.') {
            if (flags & POINT)
                break;
            flags |= POINT;
        } else {
            if (ch < '0' || ch > '9')
                break;
            if (flags & POINT)
                ++places;
            nonzero |= ch;
            if (nonzero != '0') {
                if (n < MAX_DIGITS)
                    digits[n] = ch;
                ++n;
            }
            flags |= DIGIT;
        }
    }

    exponent = 0;
    if (flags & DIGIT) {
        if (ch == 'e' || ch == 'E' || ch == 'd' || ch == 'D') {
            /* An incomplete exponent leaves its marker unconsumed. */
            mark = text - 1;
            if ((ch = *text) == '+')
                ++text;
            else if (ch == '-') {
                flags |= EXP_NEGATIVE;
                ++text;
            }
            flags &= ~DIGIT;
            while ((ch = *text) >= '0' && ch <= '9') {
                if (exponent < 1000) {
                    exponent *= 10;
                    exponent += ch;
                    exponent -= '0';
                }
                flags |= DIGIT;
                ++text;
            }
            if (flags & EXP_NEGATIVE)
                exponent = -exponent;
            if (!(flags & DIGIT))
                text = mark;
        } else {
            --text;
        }
        end = text;
    }

    exponent -= places;
    if (n > MAX_DIGITS) {
        n -= MAX_DIGITS;
        exponent += n;
        n = MAX_DIGITS;
    }
    while (n > 0 && digits[n - 1] == '0') {
        ++exponent;
        --n;
    }

    if (n == 0) {
        value = 0.0;
    } else {
        digits[n] = 0;
        lot7p_digits_to_double(digits, &value);
        /* This runtime bounds the adjusted exponent itself. */
        if (exponent > 308) {
            lot7p_range_errno();
            if (flags & NEGATIVE)
                value = -lot7p_huge;
            else
                value = lot7p_huge;
        } else if (exponent < -325) {
            lot7p_range_errno();
            value = 0.0;
        } else {
            if (exponent)
                value = lot7p_scale_decimal(value, exponent);
            if (flags & NEGATIVE)
                value = -value;
        }
    }
    if (endptr)
        *endptr = (char *)end;
    return value;
}
