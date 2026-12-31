/* Watcom keeps both characters in the low and high bytes of BX. */
extern void left_in_bl(unsigned char);
#pragma aux left_in_bl = parm [bl] modify exact [];
extern void right_in_bh(unsigned char);
#pragma aux right_in_bh = parm [bh] modify exact [];
extern unsigned char folded_left(void);
#pragma aux folded_left = value [bl] modify exact [];
extern unsigned char folded_right(void);
#pragma aux folded_right = value [bh] modify exact [];

int stricmp(const char *left, const char *right)
{
    for (;;) {
        left_in_bl(*left);
        right_in_bh(*right);
        if (folded_left() >= 'A' && folded_left() <= 'Z')
            left_in_bl(folded_left() + ('a' - 'A'));
        if (folded_right() >= 'A' && folded_right() <= 'Z')
            right_in_bh(folded_right() + ('a' - 'A'));
        if (folded_left() != folded_right() || !folded_right())
            return folded_left() - folded_right();
        ++left;
        ++right;
    }
}

#ifdef FATE_CRT_MEMBER
int _stricmp(const char *left, const char *right)
{
    return stricmp(left, right);
}

int strcmpi(const char *left, const char *right)
{
    return stricmp(left, right);
}
#endif
