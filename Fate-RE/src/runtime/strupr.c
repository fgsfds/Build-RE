char *strupr(char *text)
{
    char *p = text;
    for (;; ++p) {
        unsigned char ch = *p;
        if (ch == '\0')
            break;
        ch -= 'a';
        if (ch <= 'z' - 'a')
            *p = ch + 'A';
    }
    return text;
}

#ifdef FATE_CRT_MEMBER
char *_strupr(char *text)
{
    return strupr(text);
}
#endif
