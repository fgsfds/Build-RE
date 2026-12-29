extern char *strcat(char *, const char *);
#pragma intrinsic(strcat);

char *runtime_strcat(char *, const char *);
#pragma aux runtime_strcat "strcat_" modify exact [eax];
char *runtime_strcat(char *dst, const char *src)
{
    return strcat(dst, src);
}
