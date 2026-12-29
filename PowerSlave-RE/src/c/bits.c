/* Watcom runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md. */
const unsigned char _Bits[] = { 1, 2, 4, 8, 16, 32, 64, 128 };
extern void *memset(void *, int, unsigned);
#pragma aux memset modify exact [eax edx ebx];

void __setbits(unsigned char *map, const unsigned char *chars)
{
    unsigned char ch;
    memset(map, 0, 32);
    goto check_char;
    do {
        map[ch >> 3] |= _Bits[ch & 7];
        ++chars;
check_char:
        ch = *chars;
    } while (ch);
}
