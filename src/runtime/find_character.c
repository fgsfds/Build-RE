/* Adapted from Deer-RE 5a121a0. This CRT compares the whole int
 * against each unsigned byte, including the terminating zero. */
char *strchr(const char *text, int character)
{
    while ((unsigned char)*text != character) {
        if (!*text++)
            return 0;
    }
    return (char *)text;
}
