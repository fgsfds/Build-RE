#include <dos.h>

extern unsigned long rndindex;
extern unsigned long sndindex;
extern unsigned char RandomTable[2048];

int GetRandomNumberSeed(void) {
    struct dostime_t t;
    _dos_gettime(&t);
    return (t.minute * t.second * t.hsecond) % 0x800;
}

void InitializeRandomNumberGenerator(void) {
    struct dostime_t t2;
    struct dostime_t t1;
    _dos_gettime(&t1);
    rndindex = (t1.second * t1.minute * t1.hsecond) % 0x800;
    _dos_gettime(&t2);
    sndindex = (t2.minute * t2.second * t2.hsecond) % 0x800;
}

void SetRandomNumberIndex(unsigned long idx) {
    rndindex = idx;
}

unsigned long GetRandomNumberIndex(void) {
    return rndindex;
}

unsigned char GameRandom(void) {
    rndindex = (rndindex + 1) & 0x7ff;
    return RandomTable[rndindex];
}

unsigned char Random(void) {
    sndindex = (sndindex + 1) & 0x7ff;
    return RandomTable[sndindex];
}
