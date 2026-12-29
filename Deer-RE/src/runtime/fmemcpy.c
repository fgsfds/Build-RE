extern void __far *_fmemcpy(void __far *, const void __far *, unsigned);
#pragma intrinsic(_fmemcpy);
void __far *runtime_fmemcpy(void __far *, const void __far *, unsigned);
#pragma aux runtime_fmemcpy "_fmemcpy_" modify exact [eax edx ebx ecx];
void __far *runtime_fmemcpy(void __far *destination, const void __far *source, unsigned size)
{
    return _fmemcpy(destination, source, size);
}
