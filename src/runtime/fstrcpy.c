extern char __far *_fstrcpy(char __far *, const char __far *);
#pragma intrinsic(_fstrcpy);

char __far *runtime_fstrcpy(char __far *, const char __far *);
#pragma aux runtime_fstrcpy "_fstrcpy_" modify exact [eax];
char __far *runtime_fstrcpy(char __far *dst, const char __far *src)
{
    return _fstrcpy(dst, src);
}
