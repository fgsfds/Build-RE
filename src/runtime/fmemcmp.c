extern int _fmemcmp(const void __far *, const void __far *, unsigned);
#pragma intrinsic(_fmemcmp);

int runtime_fmemcmp(const void __far *, const void __far *, unsigned);
#pragma aux runtime_fmemcmp "_fmemcmp_" modify exact [eax edx ebx ecx];
int runtime_fmemcmp(const void __far *left, const void __far *right, unsigned size)
{
    return _fmemcmp(left, right, size);
}
