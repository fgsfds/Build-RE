/* WCC386 9.5b emits the entire segmented copy, including both near
 * branches. Give the intrinsic wrapper the public name of the library entry. */
extern char *strcat(char *, const char *);
#pragma intrinsic(strcat)
#pragma aux append_string "strcat_";

char *append_string(char *destination, const char *source)
{
    return strcat(destination, source);
}
