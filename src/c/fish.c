extern short FishCount;
extern short FishSprite;
extern short nChunksFree;
extern int nFreeChunk[];

void InitFishes(void) {
    int i;
    FishCount = 0;
    FishSprite = 1;
    nChunksFree = 128;
    for (i = 0; i < 128; i++) {
        nFreeChunk[i] = i;
    }
}
