/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
char *strncpy(char *dst, const char *src, unsigned size)
{
    char *result = dst;
    /* Test the length before reading even the first character. */
    goto check_count;
    do {
        char ch = *src;
        if (!ch)
            break;
        ++src;
        --size;
        *dst++ = ch;
check_count:
        ;
    } while (size);
    while (size) {
        --size;
        *dst++ = 0;
    }
    return result;
}
