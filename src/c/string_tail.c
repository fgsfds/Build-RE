char *lot7p_strchr(const char *text, int character)
{
    while (*text != character) {
        if (!*text++)
            return 0;
    }
    return (char *)text;
}

unsigned _inline_strlen(const char *text);
unsigned lot7p_strlen(const char *text)
{
    return _inline_strlen(text);
}

char *_inline_strcat(char *output, const char *source);
char *lot7p_strcat(char *output, const char *source)
{
    return _inline_strcat(output, source);
}
