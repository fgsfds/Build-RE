/* Native Watcom formatter helpers. The input slots use little-endian
   binary64. Each token includes its trailing zero and can start at an
   odd output address. The packed scale records have a two-byte exponent. */
union real64 {
    double number;
    unsigned short word[4];
};
#pragma pack(1)
struct token { char text[4]; };
struct decimal_factor { short exponent; double factor; };
#pragma pack()
typedef char lot7p_decimal_layout[
    sizeof(union real64) == 8 && sizeof(struct token) == 4 &&
    sizeof(struct decimal_factor) == 10 ? 1 : -1];

extern const struct token lot7p_inf, lot7p_nan;
extern const struct decimal_factor lot7p_scale_table[8];
extern const double lot7p_infinity, lot7p_neg_infinity;
extern const double lot7p_largest, lot7p_neg_largest;

int lot7p_classify(double, char *);
#pragma aux lot7p_classify parm routine [] value [eax] modify exact [eax]
int lot7p_classify(double x, char *out)
{
    union real64 r;
    unsigned fraction;
    char *p;

    r.number = x;
    if ((unsigned short)(r.word[3] & 0x7ff0) == 0x7ff0) {
        p = out;
        if (r.word[3] & 0x8000)
            *p++ = '-';
        fraction = (r.word[0] | r.word[1]) | r.word[2];
        if ((fraction | (r.word[3] & 15)) == 0)
            *(struct token *)p = lot7p_inf;
        else
            *(struct token *)p = lot7p_nan;
        return 1;
    }
    return 0;
}

double lot7p_scale_decimal(double, int);
#pragma aux lot7p_scale_decimal parm routine [] value [8087] modify exact []
void lot7p_round_integer(const double *, void *);
#pragma aux lot7p_round_integer parm [eax] [edx] modify exact [eax edx]
int lot7p_digit_count(int, const void *);
#pragma aux lot7p_digit_count parm [eax] [edx] value [eax] modify exact [eax edx]

/* The current position is in EAX. The other arguments occupy four
   stack words. The two integer helpers use the same output buffer. */
int lot7p_decimal_shift(int, double, int, void *);
#pragma aux lot7p_decimal_shift parm routine [eax] value [eax] modify exact [eax]
int lot7p_decimal_shift(int places, double x, int digits, void *out)
{
    if (places != digits)
        x = lot7p_scale_decimal(x, digits - places);
    lot7p_round_integer(&x, out);
    return lot7p_digit_count(digits, out);
}

double lot7p_scale_decimal(double x, int scale)
{
    const struct decimal_factor *p;
    int n;
    double factor;

    /* Formatter precision bounds the signed scale. Peel a 216-place
       step before accumulating a factor larger than 10^308. */
    if (x == lot7p_infinity)
        x = lot7p_largest;
    else if (x == lot7p_neg_infinity)
        x = lot7p_neg_largest;
    p = lot7p_scale_table;
    if (scale < 0) {
        n = -scale;
        if (n > 308) {
            x /= p->factor;
            n -= 216;
        }
    } else {
        n = scale;
        if (n > 308) {
            x *= p->factor;
            n -= 216;
        }
    }
    factor = 1.0;
    do {
        if (n >= p->exponent) {
            factor *= p->factor;
            n -= p->exponent;
        }
        if (!n)
            break;
        if (p->exponent != 1)
            ++p;
    } while (1);
    if (scale < 0)
        x /= factor;
    else
        x *= factor;
    return x;
}
