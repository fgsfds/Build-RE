extern char *_itoa(int value, char *buffer, int radix);

void monoStringOut(int x, int y, char *pString)
{
    char *lpPtr;
    lpPtr = (char *)0xb0000;
    lpPtr += y * 160 + x * 2;
    while (*pString) {
        *lpPtr++ = *pString++;
        *lpPtr++ = 7;
    }
}

void monoDecimalOut(int x, int y, int dwNumber)
{
    char bBuffer[12];
    monoStringOut(x, y, "                ");
    _itoa(dwNumber, bBuffer, 10);
    monoStringOut(x, y, bBuffer);
}

void monoClearScreen(void)
{
    unsigned short *lpPtr;
    int wIndex;
    lpPtr = (unsigned short *)0xb0000;
    for (wIndex = 0; wIndex < 0x800; wIndex++) {
        *lpPtr++ = 0x720;
    }
}
