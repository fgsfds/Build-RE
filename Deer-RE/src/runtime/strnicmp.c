extern unsigned char in_al(unsigned char);
#pragma aux in_al = parm nomemory [al] value [al] modify exact [];
extern int in_ebx(int);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact [];

int strnicmp(const char *left, const char *right, unsigned size)
{
    char a, b;
    int c;
    for (;;) {
        if (!size)
            return 0;
        a = *left;
        b = *right;
        c = in_ebx(a);
        if (c >= 'A' && c <= 'Z')
            a += 'a' - 'A';
        c = in_ebx(b);
        if (c >= 'A' && c <= 'Z')
            b += 'a' - 'A';
        if (a != b)
            return in_al(a) - b;
        if (!b)
            return 0;
        ++left;
        ++right;
        --size;
    }
}
