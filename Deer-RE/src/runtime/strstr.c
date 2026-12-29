extern char *strchr(const char *, int);
extern void *memchr(const void *, int, unsigned);
extern int memcmp(const void *, const void *, unsigned);
extern unsigned strlen(const char *);
#pragma intrinsic(strchr, memchr, memcmp, strlen);

char *strstr(const char *text, const char *pattern)
{
    const char *end, *match;
    unsigned length;

    if (!pattern[0])
        return (char *)text;
    if (!pattern[1])
        return strchr(text, *pattern);

    end = memchr(text, 0, ~0U);
    length = strlen(pattern);
    while (end - text >= length) {
        match = memchr(text, *pattern, end - text);
        if (!match)
            break;
        if (!memcmp(match, pattern, length))
            return (char *)match;
        text = match + 1;
    }
    return 0;
}
