typedef struct {
    unsigned char raw[16];
} QueenEggRec;

extern short QueenCount;
extern short nEggFree[10];
extern short nEggsFree;
extern QueenEggRec QueenEgg[10];

extern void DestroyEgg(short nEgg);

void InitQueens(void) {
    int i;
    QueenCount = 1;
    for (i = 0; i < 10; i++) {
        nEggFree[i] = (short)i;
        *(short *)&QueenEgg[i].raw[8] = -1;
    }
    nEggsFree = (short)i;
}

int GrabEgg(void) {
    if (nEggsFree == 0) {
        return -1;
    }
    nEggsFree--;
    return nEggFree[nEggsFree];
}

void DestroyAllEggs(void) {
    int i;
    for (i = 0; i < 10; i++) {
        if (*(short *)&QueenEgg[i].raw[8] > -1) {
            DestroyEgg((short)i);
        }
    }
}
