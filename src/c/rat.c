#include "build95.h"

extern short GetSeqPicnum(short nSeq, short nFrame, short nType);

extern short nRatCount;
extern short nMinChunk;
extern short nMaxChunk;
extern short nPlayerPic;
extern short sintable[];

void InitRats(void) {
    int i;
    nRatCount = 0;
    nMinChunk = 9999;
    nMaxChunk = -1;
    for (i = 0x7a; i <= 0x83; i++) {
        short pic = GetSeqPicnum(0x19, (short)i, 0);
        if (pic < nMinChunk) {
            nMinChunk = pic;
        }
        if (pic > nMaxChunk) {
            nMaxChunk = pic;
        }
    }
    nPlayerPic = GetSeqPicnum(0x19, 0x78, 0);
}

void SetRatVel(short nSprite) {
    short ang = sprite[nSprite].ang;
    sprite[nSprite].xvel = (short)(sintable[(ang + 512) & 0x7ff] >> 2);
    sprite[nSprite].yvel = (short)(sintable[ang & 0x7ff] >> 2);
}
