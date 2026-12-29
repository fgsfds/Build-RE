typedef unsigned char CharacterClass;

enum {
    CONTROL = 0x01, SPACE = 0x02, PUNCT = 0x04, PRINT = 0x08,
    HEX = 0x10, DIGIT = 0x20, UPPER = 0x40, LOWER = 0x80
};

#define TWO(x)   x, x
#define FOUR(x)  TWO(x), TWO(x)
#define EIGHT(x) FOUR(x), FOUR(x)
#define SIXTEEN(x) EIGHT(x), EIGHT(x)
#define P (PRINT | PUNCT)
#define D (PRINT | DIGIT | HEX)
#define U (PRINT | UPPER)
#define L (PRINT | LOWER)

/* Bytes above DEL have no character flags in this DOS runtime. */
const CharacterClass _IsTable[257] = {
    0,                                  /* EOF */
    EIGHT(CONTROL), CONTROL,            /* NUL through backspace */
    FOUR(CONTROL | SPACE), CONTROL | SPACE,
    TWO(CONTROL), EIGHT(CONTROL), EIGHT(CONTROL),
    PRINT | SPACE, EIGHT(P), FOUR(P), TWO(P), P,
    EIGHT(D), TWO(D), FOUR(P), TWO(P), P,
    FOUR(U | HEX), TWO(U | HEX), EIGHT(U), EIGHT(U), FOUR(U),
    FOUR(P), TWO(P),
    FOUR(L | HEX), TWO(L | HEX), EIGHT(L), EIGHT(L), FOUR(L),
    FOUR(P), CONTROL,
    /* Explicit entries keep the high half in the same LEDATA stream. */
    SIXTEEN(0), SIXTEEN(0), SIXTEEN(0), SIXTEEN(0),
    SIXTEEN(0), SIXTEEN(0), SIXTEEN(0), SIXTEEN(0)
};
