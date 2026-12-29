/* Watcom runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md. */
extern unsigned strlen(const char *);
#pragma intrinsic(strlen);
unsigned runtime_strlen(const char *);
#pragma aux runtime_strlen "strlen_" modify exact [eax];
unsigned runtime_strlen(const char *text)
{
    return strlen(text);
}
