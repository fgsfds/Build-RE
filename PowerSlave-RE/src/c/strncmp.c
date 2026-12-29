/* Watcom runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md. */
/* Widen the unsigned left byte before subtraction. */
extern int widen_left_byte(int);
#pragma aux widen_left_byte = parm [ebx] value [ebx] modify exact [];

int strncmp(const char *left, const char *right, unsigned count)
{
    for (;;) {
        unsigned char a, b;
        if (!count)
            return 0;
        a = *left;
        b = *right;
        if (a != b)
            return widen_left_byte(a) - b;
        /* The original reloads the terminator from the left string. */
        if (!*(const volatile char *)left)
            return 0;
        ++left;
        ++right;
        --count;
    }
}
