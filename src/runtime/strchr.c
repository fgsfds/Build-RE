char *strchr(const char *text, int character)
{
    unsigned char wanted = character;
    while (*text != wanted) {
        if (!*text++)
            return 0;
    }
    return (char *)text;
}
