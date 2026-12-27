#include "build95.h"
#include "sequence.h"

extern short chunks;
extern short ChunkPict[];
extern short ChunkXpos[];
extern short ChunkYpos[];
extern short ChunkFlag[];
extern short SeqBase[];
extern short FrameBase[];
extern short FrameSize[];
extern short FrameFlag[];
extern short FrameSound[];
extern short nPilotLightBase;
extern short nPilotLightFrame;
extern short laststatusx;
extern short laststatusy;
extern short laststatustile;
extern short bHiRes;
extern int nLocalPlayer;
extern short nPlayerViewSect[];
extern short SectFlag[];
extern short nPlayerDAng;
extern int windowx1, windowy1, windowx2, windowy2;

extern void loadtile(int tilenum);
extern void overwritesprite(int x, int y, int tilenum, int shade, int stat, int dapalnum);
extern void rotatesprite(int sx, int sy, int z, short a, short picnum, signed char dashade, char dapalnum, int dastat, int cx1, int cy1, int cx2, int cy2);
extern void D3PlayFX(int nSound, int nSprite);
extern void PlayLocalSound(int nSound, int b);

void precacheanims(void) {
    int i;
    for (i = 0; i < chunks; i++) {
        loadtile(ChunkPict[i]);
    }
}

short GetFirstSeqPicnum(short nSeq) {
    short chunk = FrameBase[SeqBase[SeqOffsets[nSeq]]];
    return ChunkPict[chunk];
}

void DrawStatusSequence(short nSequence, short edx, short ebx) {
    short nFrameBase;
    short nFrameSize;

    edx += SeqBase[nSequence];
    nFrameBase = FrameBase[edx];
    nFrameSize = FrameSize[edx];

    while (1) {
        unsigned char nStat = 1;
        short chunkFlag;

        nFrameSize--;
        if (nFrameSize < 0) {
            break;
        }

        laststatusx = ChunkXpos[nFrameBase] + 160;
        laststatusy = ChunkYpos[nFrameBase] + 100 + ebx;
        chunkFlag = ChunkFlag[nFrameBase];

        if (chunkFlag & 1) {
            nStat = 9;
        }
        if (chunkFlag & 2) {
            nStat |= 0x10;
        }

        laststatustile = ChunkPict[nFrameBase];
        if (bHiRes) {
            nStat |= 2;
        }

        overwritesprite(laststatusx, laststatusy, laststatustile, 0, nStat, 0);
        nFrameBase++;
    }
}

short GetFrameFlag(short nSeq, short nFrame) {
    return FrameFlag[nFrame + SeqBase[nSeq]];
}

void DrawPilotLightSeq(int xOffset, int yOffset) {
    short nSect = nPlayerViewSect[nLocalPlayer];

    if (!(SectFlag[nSect] & 0x2000)) {
        short nFrame = nPilotLightBase + nPilotLightFrame;
        short nFrameBase = FrameBase[nFrame];
        short nFrameSize = FrameSize[nFrame];

        while (1) {
            short nTile;
            int x;
            int y;

            nFrameSize--;
            if (nFrameSize < 0) {
                return;
            }

            nTile = ChunkPict[nFrameBase];
            x = ChunkXpos[nFrameBase] + (160 + xOffset);
            y = ChunkYpos[nFrameBase] + (100 + yOffset);

            rotatesprite(x << 16, y << 16, 0x10000, (-2 * nPlayerDAng) & 2047, nTile, -127, 1, 2, windowx1, windowy1, windowx2, windowy2);
            nFrameBase++;
        }
    }
}

short GetFrameSound(short nSeq, short nFrame) {
    return FrameSound[nFrame + SeqBase[nSeq]];
}

void MoveSequence(short nSprite, short nSeq, short nFrame) {
    short nSound = FrameSound[nFrame + SeqBase[nSeq]];
    if ((int)nSound == -1) {
        return;
    }
    if ((int)nSprite > -1) {
        D3PlayFX((unsigned short)nSound, nSprite);
    } else {
        PlayLocalSound((unsigned short)nSound, 0);
    }
}

short GetSeqPicnum2(short nSeq, short nFrame) {
    short nBase;
    nFrame += SeqBase[nSeq];
    nBase = FrameBase[nFrame];
    return ChunkPict[nBase];
}

short GetSeqPicnum(short nSeq, short nOffset, short nFrame) {
    nOffset += SeqOffsets[nSeq];
    nFrame += SeqBase[nOffset];
    return ChunkPict[FrameBase[nFrame]];
}
