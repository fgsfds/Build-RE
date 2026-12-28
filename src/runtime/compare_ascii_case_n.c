/* The bounded comparison uses CX and one byte of stack scratch space. */
extern void left_in_cl(unsigned char);
#pragma aux left_in_cl = parm [cl] modify exact [];
extern unsigned char folded_left_cl(void);
#pragma aux folded_left_cl = value [cl] modify exact [];
extern unsigned char right_in_ch(unsigned char);
#pragma aux right_in_ch = parm [ch] value [ch] modify exact [];

extern int widen_left(int);
#pragma aux widen_left = parm [edx] value [edx] modify exact [];

int strnicmp(const char *left, const char *right, unsigned length)
{
    volatile unsigned char saved_right;
    unsigned char second;

    for (;;) {
        if (!length)
            return 0;

        second = *right;
        left_in_cl(*left);
        saved_right = second;
        if (folded_left_cl() >= 'A' && folded_left_cl() <= 'Z')
            left_in_cl(folded_left_cl() + ('a' - 'A'));
        second = right_in_ch(saved_right);
        if (second >= 'A' && second <= 'Z')
            saved_right = second + ('a' - 'A');
        second = right_in_ch(saved_right);
        if (folded_left_cl() != second)
            return widen_left(folded_left_cl()) - second;
        if (!second)
            return 0;
        ++left;
        ++right;
        --length;
    }
}
