typedef unsigned long uint32;

#define SEED_A 0UL
#define SEED_B 0x11111111UL
#define SEED_C 0x01010101UL

uint32 randA = SEED_A;
uint32 randB = SEED_B;
uint32 randC = SEED_C;

void InitRandom(void) {
    randA = SEED_A;
    randB = SEED_B;
    randC = SEED_C;
}

int RandomBit(void) {
    randA = ((((randA >> 31) ^ (randA >> 6) ^ (randA >> 4) ^
               (randA >> 2) ^ (randA >> 1) ^ randA) & 1) << 31) | (randA >> 1);
    randB = ((((randB >> 30) ^ (randB >> 2)) & 1) << 30) | (randB >> 1);
    randC = ((((randC >> 28) ^ (randC >> 1)) & 1) << 28) | (randC >> 1);
    return ((randA & randB) | (randC & (randA == 0))) & 1;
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

unsigned RandomWord(void) {
    int r;
    r = RandomByte() << 8;
    r |= RandomByte();
    return r;
}

int RandomLong(void) {
    uint32 r;
    r = (uint32)RandomWord() << 16;
    r |= RandomWord();
    return r;
}

int RandomSize(short nSize) {
    uint32 r = 0;
    while (nSize-- > 0) {
        r = (r + r) | RandomBit();
    }
    return r;
}
