/* Register constraints on the Watcom strcpy operands. Neither binding
   supplies instructions. The compiler emits the entire string copy. */
char *digit_source(char *);
#pragma aux digit_source = parm [esi] value [esi] modify exact []
char *copy_destination(char *);
#pragma aux copy_destination = parm [ebx] value [ebx] modify exact []

/* Produce up to eighteen decimal digits, or return a special token.
   The x87 helpers use callee-cleaned stack arguments. The four signed
   words hold a rounded nonnegative integer in little-endian order. */
struct digits { short word[4]; };
int lot7p_classify(double, char *);
#pragma aux lot7p_classify parm routine [] value [eax] modify exact [eax]
double lot7p_split_binary64_exponent(double, int *);
#pragma aux lot7p_split_binary64_exponent parm routine [] value [8087] modify exact []
int lot7p_decimal_shift(int, double, int, void *);
#pragma aux lot7p_decimal_shift parm routine [eax] value [eax] modify exact [eax]
void lot7p_digits_string(const void *, char *, int);
#pragma aux lot7p_digits_string parm [eax] [edx] [ebx] modify exact [eax edx]
char *_inline_strcpy(char *, const char *);

char *lot7p_format_decimal(double, int, int *, int *, int, char *);
#pragma aux lot7p_format_decimal parm routine [] value [eax] modify exact [eax]
char *lot7p_format_decimal(double value, int digits, int *point, int *sign, int mode, char *out)
{
    struct digits integer;
    char text[20];
    int estimate, delta;

    *point = *sign = 0;
    if (lot7p_classify(value, out))
        return out;
    integer.word[3] = integer.word[2] = integer.word[1] = integer.word[0] = 0;
    if (value != 0.0) {
        if (value < 0.0) {
            value = -value;
            *sign = -1;
        }
        lot7p_split_binary64_exponent(value, point);
        /* Approximate log10(2) as 3/10, then correct the estimate
           using the rounded integer and the table of decimal powers. */
        estimate = *point;
        if (estimate < 0)
            estimate = -estimate;
        estimate = (estimate * 3 + 5) / 10;
        if (*point < 0)
            estimate = -estimate;
        *point = estimate;
        if (mode == 'F')
            digits += estimate;
        if (digits >= 0) {
            if (digits > 18)
                digits = 18;
            delta = lot7p_decimal_shift(*point, value, digits, &integer);
            if (delta) {
                *point += delta;
                if (mode == 'F') {
                    digits += delta;
                    if (digits < 1)
                        digits = 1;
                    else if (digits > 18)
                        digits = 18;
                }
                if (lot7p_decimal_shift(*point, value, digits, &integer) > 0) {
                    ++digits;
                    ++*point;
                }
            }
        }
        if (!(integer.word[0] | integer.word[1] | integer.word[2] | integer.word[3])) {
            *point = *sign = 0;
            if (mode == 'F')
                digits -= estimate;
        }
    }
    if (digits < 1)
        digits = 1;
    else if (digits > 18)
        digits = 18;
    lot7p_digits_string(&integer, text, digits);
    return _inline_strcpy(copy_destination(out), digit_source(text));
}
