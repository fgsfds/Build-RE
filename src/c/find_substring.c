/* Adapted from Deer-RE's strstr. Watcom 9.01 emits the overlapping TEST
   paths for strchr and memchr. The original length comparison is signed.
   REPE CMPSB stops on a mismatch, including the haystack terminator. */
char *_inline_strchr(const char *, int);
void *_inline_memchr(const void *, int, unsigned);
int _inline_memcmp(const void *, const void *, unsigned);
unsigned _inline_strlen(const char *);

char *lot7p_find_substring(const char *text, const char *pattern)
{
    const char *end, *match;
    int length;

    if (!pattern[0])
        return (char *)text;
    if (!pattern[1])
        return _inline_strchr(text, *pattern);

    end = _inline_memchr(text, 0, ~0U);
    length = _inline_strlen(pattern);
    while (end - text >= length) {
        match = _inline_memchr(text, *pattern, end - text);
        if (!match)
            break;
        if (!_inline_memcmp(match, pattern, length))
            return (char *)match;
        text = match + 1;
    }
    return 0;
}
