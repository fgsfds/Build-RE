// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

extern void lot7p_draw_atlas_text(long, long, const unsigned char *, short, unsigned char);
#pragma aux lot7p_draw_atlas_text modify exact [eax edx ebx ecx]

/* Discard the local digits and saved argument. Both text routines
   return through the same register restores and RET 4. */
extern void release_text(void);
#pragma aux release_text = "add esp,16" modify exact []
extern void lot7p_return_text(void);
#pragma aux lot7p_return_text aborts modify exact []

void lot7p_draw_number(long x, long y, long number, short tile, unsigned char background)
{
    unsigned char digits[12];
    short i, j;

    /* The first character survives the leading-zero trim. Keep the
       signed divisions even when negating LONG_MIN wraps back to itself. */
    if (number == 0)
        digits[0] = '0';
    else if (number < 0) {
        digits[0] = '-';
        number = 0UL - number;
    } else
        digits[0] = '+';
    digits[1] = (unsigned char)((number / 1000000000L) % 10) + '0';
    digits[2] = (unsigned char)((number / 100000000L) % 10) + '0';
    digits[3] = (unsigned char)((number / 10000000L) % 10) + '0';
    digits[4] = (unsigned char)((number / 1000000L) % 10) + '0';
    digits[5] = (unsigned char)((number / 100000L) % 10) + '0';
    digits[6] = (unsigned char)((number / 10000L) % 10) + '0';
    digits[7] = (unsigned char)((number / 1000L) % 10) + '0';
    digits[8] = (unsigned char)((number / 100L) % 10) + '0';
    digits[9] = (unsigned char)((number / 10L) % 10) + '0';
    digits[10] = (unsigned char)(number % 10) + '0';
    digits[11] = 0;
    i = 1;
    while (digits[i] == '0')
        ++i;
    for (j = i; j < 12; ++j)
        digits[j - i + 1] = digits[j];
    lot7p_draw_atlas_text(x, y, digits, tile, background);
    release_text();
    lot7p_return_text();
}
