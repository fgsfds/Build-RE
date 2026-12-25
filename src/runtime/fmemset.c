extern void __far *_fmemset(void __far *, int, unsigned);
#pragma intrinsic(_fmemset);

void __far *runtime_fmemset(void __far *, int, unsigned);
#pragma aux runtime_fmemset "_fmemset_" modify exact [eax edx ebx ecx];
void __far *runtime_fmemset(void __far *dst, int val, unsigned size)
{
    return _fmemset(dst, val, size);
}
