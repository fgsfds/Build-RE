extern unsigned char _FillMask[8], _DefMask[8];
extern unsigned char _HaveMask;
extern void *memcpy(void *destination, const void *source, unsigned count);
#pragma intrinsic(memcpy);
extern int memcmp(const void *first, const void *second, unsigned count);
#pragma intrinsic(memcmp);

/* Retain the original Watcom memcpy argument setup order. */
extern unsigned char *pattern_in_edi(unsigned char *pattern);
#pragma aux pattern_in_edi = parm [edi] value [edi] modify exact [];
extern const unsigned char *pattern_in_esi(const unsigned char *pattern);
#pragma aux pattern_in_esi = parm [esi] value [esi] modify exact [];

unsigned char *_getfillmask(unsigned char *pattern)
{
    if (pattern)
        memcpy(pattern, pattern_in_esi(_FillMask), 8);
    if (!_HaveMask)
        return 0;
    return pattern;
}

void _setfillmask(const unsigned char *pattern)
{
    if (!pattern) {
        unsigned char *destination = pattern_in_edi(_FillMask);
        const unsigned char *source = pattern_in_esi(_DefMask);
        _HaveMask = 0;
        memcpy(destination, source, 8);
    } else {
        void *copy = memcpy(pattern_in_edi(_FillMask), pattern, 8);
        if (memcmp(copy, _DefMask, 8) == 0)
            _HaveMask = 0;
        else
            _HaveMask = 1;
    }
}
