
#include "build95.h"

typedef struct {
    short nFrame;
    short nSeq;
    short nSprite;
    short nRunRec;
} Bubble;

typedef struct {
    short nTimer;
    short nSprite;
    short nPeriod;
} MachineRec;

extern void WheresMyMouth(short nSprite, long *x, long *y, long *z, short *sect);
extern short BubbleCount;
extern short nMachineCount;
extern short nFreeCount;
extern unsigned char nBubblesFree[200];
extern Bubble BubbleList[200];
extern MachineRec Machine[125];
extern short SectAbove[];
extern short inita;
extern short levelnew;

void InitBubbles(void) {
    int i;
    BubbleCount = 0;
    nMachineCount = 0;
    for (i = 0; i < 200; i++) {
        nBubblesFree[i] = (unsigned char)i;
    }
    nFreeCount = (short)i;
}

void DestroyBubble(short nBubble) {
    short nSprite = BubbleList[nBubble].nSprite;
    DoSubRunRec(sprite[nSprite].lotag - 1);
    DoSubRunRec(sprite[nSprite].owner);
    SubRunRec(BubbleList[nBubble].nRunRec);
    mydeletesprite(nSprite);
    nBubblesFree[nFreeCount] = (unsigned char)nBubble;
    nFreeCount++;
}

short GetBubbleSprite(short nBubble) {
    return BubbleList[nBubble].nSprite;
}

int BuildBubble(long x, long y, long z, short nSect) {
    short nSize = RandomSize(3);
    int nBubble;
    short nSprite;
    if (nSize > 4) {
        nSize -= 4;
    }
    if (nFreeCount <= 0) {
        return -1;
    }
    nFreeCount--;
    nBubble = nBubblesFree[nFreeCount];
    nSprite = insertsprite(nSect, 402);
#line 118 "bubbles.c"
    assert(nSprite >= 0 && nSprite < 4096);
    sprite[nSprite].x = x;
    sprite[nSprite].y = y;
    sprite[nSprite].z = z;
    sprite[nSprite].cstat = 0;
    sprite[nSprite].shade = -32;
    sprite[nSprite].pal = 0;
    sprite[nSprite].clipdist = 5;
    sprite[nSprite].xrepeat = 40;
    sprite[nSprite].yrepeat = 40;
    sprite[nSprite].xoffset = 0;
    sprite[nSprite].yoffset = 0;
    sprite[nSprite].picnum = 1;
    sprite[nSprite].ang = inita;
    sprite[nSprite].xvel = 0;
    sprite[nSprite].yvel = 0;
    sprite[nSprite].zvel = -1200;
    sprite[nSprite].extra = -1;
    sprite[nSprite].lotag = (unsigned short)(HeadRun() + 1);
    sprite[nSprite].hitag = -1;
    GrabTimeSlot(3);
    BubbleList[nBubble].nSprite = nSprite;
    BubbleList[nBubble].nFrame = 0;
    BubbleList[nBubble].nSeq = (short)(SeqOffsets[15] + nSize);
    nBubble |= 0x140000;
    sprite[nSprite].owner = (short)AddRunRec(sprite[nSprite].lotag - 1, nBubble);
    BubbleList[nBubble & 0xffff].nRunRec = (short)AddRunRec(NewRun, nBubble);
    return nBubble;
}

void FuncBubble(int nMessage, int a, int b, short nRun) {
    short nBubble = RunData[nRun].nVal;
    short nSprite;
    short nSeq;
#line 172 "bubbles.c"
    assert(nBubble >= 0 && nBubble < 200);
    nSprite = BubbleList[nBubble].nSprite;
    nSeq = BubbleList[nBubble].nSeq;
    switch (nMessage & 0x7f0000) {
    case 0x20000:
        MoveSequence(nSprite, nSeq, BubbleList[nBubble].nFrame);
        BubbleList[nBubble].nFrame++;
        if (BubbleList[nBubble].nFrame >= SeqSize[nSeq]) {
            BubbleList[nBubble].nFrame = 0;
        }
        sprite[nSprite].z += sprite[nSprite].zvel;
        {
            short nSect = sprite[nSprite].sectnum;
            if (sprite[nSprite].z > sector[nSect].ceilingz) {
                return;
            }
            {
                short nAbove = SectAbove[nSect];
                if (sprite[nSprite].hitag > -1 && nAbove != -1) {
                    BuildAnim(-1, 70, 0, sprite[nSprite].x, sprite[nSprite].y, sector[nAbove].floorz, nAbove, 64, 0);
                }
                DestroyBubble(nBubble);
            }
        }
        break;
    case 0x90000:
        PlotSequence(nSeq, nSeq, BubbleList[nBubble].nFrame, 1);
        tsprite[(unsigned short)nSeq].owner = -1;
        break;
    case 0x80000:
    case 0xa0000:
        break;
    default:
        DebugOut("Unknown message %x\n", nMessage & 0x7f0000);
        break;
    }
}

void DoBubbleMachines(void) {
    int i;
    MachineRec *m = Machine;
    for (i = 0; i < nMachineCount; i++, m++) {
        short t = m->nTimer - 1;
        m->nTimer = t;
        if (t <= 0) {
            m->nTimer = (short)(RandomWord() % m->nPeriod + 30);
            BuildBubble(sprite[m->nSprite].x, sprite[m->nSprite].y, sprite[m->nSprite].z, sprite[m->nSprite].sectnum);
        }
    }
}

void BuildBubbleMachine(short nSprite) {
    MachineRec *m;
    if ((int)nMachineCount >= 125) {
        bail2dos("Too many bubble machines in level %d", (int)levelnew);
    }
    m = &Machine[nMachineCount];
    m->nPeriod = 75;
    m->nSprite = nSprite;
    m->nTimer = m->nPeriod;
    nMachineCount++;
    sprite[nSprite].cstat = -32768;
}

void DoBubbles(short nSprite) {
    short nSect;
    long x, y, z;
    int nBubble;
    WheresMyMouth(nSprite, &x, &y, &z, &nSect);
    nBubble = BuildBubble(x, y, z, nSect);
    sprite[GetBubbleSprite((short)nBubble)].hitag = nSprite;
}
