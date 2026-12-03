typedef unsigned long uint32;

static uint32 randseedA;
static uint32 randseedB;
static uint32 randseedC;

void InitRandom(void) {
    randseedA = 0;
    randseedB = 0x11111111UL;
    randseedC = 0x01010101UL;
}

int RandomBit(void) {
    randseedA = ((((randseedA >> 31) ^ (randseedA >> 6) ^ (randseedA >> 4) ^
                   (randseedA >> 2) ^ (randseedA >> 1) ^ randseedA) & 1) << 31) | (randseedA >> 1);
    randseedB = ((((randseedB >> 30) ^ (randseedB >> 2)) & 1) << 30) | (randseedB >> 1);
    randseedC = ((((randseedC >> 28) ^ (randseedC >> 1)) & 1) << 28) | (randseedC >> 1);
    return ((randseedA & randseedB) | (randseedC & (randseedA == 0))) & 1;
}

int RandomByte(void) {
    int r;
    r = RandomBit() << 7;
    r |= RandomBit() << 6;
    r |= RandomBit() << 5;
    r |= RandomBit() << 4;
    r |= RandomBit() << 3;
    r |= RandomBit() << 2;
    r |= RandomBit() << 1;
    r |= RandomBit();
    return r;
}

int RandomWord(void) {
    int r;
    r = RandomByte() << 8;
    r |= RandomByte();
    return r;
}

int RandomLong(void) {
    int r;
    r = RandomWord() << 16;
    r |= RandomWord();
    return r;
}

int RandomSize(short nSize) {
    int r = 0;
    while (nSize-- > 0) {
        r = (r + r) | RandomBit();
    }
    return r;
}
