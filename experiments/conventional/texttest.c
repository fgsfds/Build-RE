/* Exercise the restored services through their exported Watcom names. */
extern int puts(const char *);
extern int atoi(const char *);
extern long atol(const char *);
extern char *itoa(int, char *, int);
extern char *_itoa(int, char *, int);
extern char *utoa(unsigned, char *, int);
extern char *ltoa(long, char *, int);
extern char *_ltoa(long, char *, int);
extern char *ultoa(unsigned long, char *, int);
extern int stricmp(const char *, const char *);
extern int _stricmp(const char *, const char *);
extern int strcmpi(const char *, const char *);
extern unsigned strlen(const char *);
extern int strncmp(const char *, const char *, unsigned);
extern char *strncpy(char *, const char *, unsigned);
extern char *strtok(char *, const char *);
extern void __setbits(unsigned char *, const unsigned char *);

static int differs(const char *a, const char *b)
{
    while (*a && *a == *b) {
        ++a;
        ++b;
    }
    return *a != *b;
}

static int integers(void)
{
    char out[35];

    if (atoi(" \t\n-427!") != -427 || atoi("+8.75") != 8 ||
        atoi("+-3") != 0 || atoi("0x10") != 0 ||
        atol("\r\v\f+1234567890xyz") != 1234567890L ||
        atol("-2147483648") != -2147483647L - 1)
        return 1;
    if (itoa(-17, out, 10) != out || differs(out, "-17") ||
        _itoa(0, out, 2) != out || differs(out, "0"))
        return 2;
    if (utoa(0xffffffffu, out, 16) != out || differs(out, "ffffffff") ||
        itoa(-1, out, 8) != out || differs(out, "37777777777"))
        return 3;
    if (ltoa(-2147483647L - 1, out, 10) != out || differs(out, "-2147483648") ||
        _ltoa(2147483647L, out, 10) != out || differs(out, "2147483647"))
        return 4;
    out[33] = '!';
    if (ultoa(0x80000001UL, out, 2) != out ||
        differs(out, "10000000000000000000000000000001") || out[33] != '!' ||
        ultoa(1295, out, 36) != out || differs(out, "zz"))
        return 5;
    return 0;
}

static int strings(void)
{
    char out[6] = "-----";

    if (stricmp("POWer", "power") || _stricmp("Z", "a") != 25 ||
        strcmpi("[", "{") != -32 || stricmp("x", "xy") != -'y' ||
        stricmp("\xff", "\x81") != 126)
        return 6;
    if (strlen("") || strlen("short\0rest") != 5 || strncmp("abc", "abd", 2) ||
        strncmp("abc", "abd", 3) != -1 || strncmp("x", "", 0) ||
        strncmp("\xff", "\x02", 1) != 253)
        return 7;
    if (strncpy(out, "abc", 2) != out || differs(out, "ab---") ||
        strncpy(out, "x", 4) != out || out[0] != 'x' || out[1] || out[2] ||
        out[3] || out[4] != '-')
        return 8;
    return 0;
}

static int tokens(void)
{
    unsigned char bits[32];
    unsigned i;
    char text[] = ":::red,,green;blue";
    char high[] = "\xff" "a" "\x80" "b";
    char only[] = ";,";
    char *p;

    __setbits(bits, (const unsigned char *)"\x01\x1f\x80\xff\x80");
    for (i = 0; i < 32; i++) {
        if (bits[i] != (i == 0 ? 2 : i == 3 || i == 31 ? 128 : i == 16 ? 1 : 0))
            return 9;
    }
    if (strtok(0, ","))
        return 10;
    p = strtok(text, ":,");
    if (p != text + 3 || differs(p, "red"))
        return 11;
    p = strtok(0, ",;");
    if (p != text + 8 || differs(p, "green"))
        return 12;
    p = strtok(0, "");
    if (p != text + 14 || differs(p, "blue") || strtok(0, ","))
        return 13;
    if (strtok(only, ";,") || strtok(high, "\x80\xff") != high + 1 ||
        high[2] || strtok(0, "\x80\xff") != high + 3 || strtok(0, ""))
        return 14;
    return 0;
}

int main(void)
{
    int result = integers();

    if (!result)
        result = strings();
    if (!result)
        result = tokens();
    if (result)
        return result;
    puts("Integer conversion, string comparison and tokenization passed");
    return 0;
}
