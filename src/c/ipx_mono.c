extern char *_itoa(int value, char *buffer, int radix);

void monoStringOut(int x, int y, char *s)
{
    char *p;
    p = (char *)0xb0000;
    p += y * 160 + x * 2;
    while (*s) {
        *p++ = *s++;
        *p++ = 7;
    }
}

void monoDecimalOut(int x, int y, int val)
{
    char buf[12];
    monoStringOut(x, y, "                ");
    _itoa(val, buf, 10);
    monoStringOut(x, y, buf);
}

void monoClearScreen(void)
{
    unsigned short *p;
    int i;
    p = (unsigned short *)0xb0000;
    for (i = 0; i < 0x800; i++) {
        *p++ = 0x720;
    }
}
