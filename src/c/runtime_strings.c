char *lot7p_strupr(char *text)
{
    char *original = text;
    unsigned char ch;
    while ((ch = *text) != 0) {
        ch -= 'a';
        if (ch <= 'z' - 'a')
            *text = ch + 'A';
        ++text;
    }
    return original;
}

int lot7p_strncmp(const char *left, const char *right, unsigned count)
{
    for (;;) {
        if (!count)
            return 0;
        if (*left != *right)
            return *left - *right;
        if (!*left)
            return 0;
        ++left;
        ++right;
        --count;
    }
}
