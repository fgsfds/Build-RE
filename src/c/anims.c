#include "build95.h"

typedef struct {
    short nSeq;
    short nFrame;
    short field_04;
    short nSprite;
} Anim;

extern short nMagicSeq;
extern short nPreMagicSeq;
extern short nSavePointSeq;
extern short nAnimsFree;
extern short AnimRunRec[];
extern short AnimsFree[];
extern Anim AnimList[];
extern unsigned char AnimFlags[];
extern void *AnimCallback[];
extern short SeqOffsets[];
extern short SeqSize[];
extern unsigned short StaticSound[];
extern unsigned short SectFlag[];
extern short NewRun;

extern void StopSpriteSound(int nSprite);
extern void SubRunRec(int nRun);
extern void DoSubRunRec(int nRun);
extern void FreeRun(int nRun);
extern int HeadRun(void);
extern int AddRunRec(int a, int b);
extern void MoveSequence(int nSprite, int nSeq, int nFrame);
extern void PlotSequence(int nSprite, int nSeq, int nFrame, int a);
extern void mychangespritesect(int nSprite, int nSector);
extern void DamageEnemy(int a, int b, int c);
extern void mydeletesprite(int nSprite);
extern unsigned short RandomWord(void);
extern void D3PlayFX(int nSound, int nSprite);
extern void __assert(int a, char *expr, char *file, int line);

void InitAnims(void) {
    int i;
    for (i = 0; i < 400; i++) {
        AnimsFree[i] = i;
    }
    nAnimsFree = i;
    nMagicSeq = SeqOffsets[41] + 21;
    nPreMagicSeq = SeqOffsets[64];
    nSavePointSeq = SeqOffsets[41] + 12;
}

void DestroyAnim(short nAnim) {
    short nSprite = AnimList[nAnim].nSprite;

    if (nSprite >= 0) {
        StopSpriteSound(nSprite);
        SubRunRec(AnimRunRec[nAnim]);
        DoSubRunRec(sprite[nSprite].extra);
        FreeRun(sprite[nSprite].lotag - 1);
    }

    AnimsFree[nAnimsFree] = nAnim;
    nAnimsFree++;
}

void SetAnimCallback(short nAnim, void *cb) {
    AnimCallback[nAnim] = cb;
}

int BuildAnim(short nSprite, short val, short val2, int x, int y, int z, short nSector, short nRepeat, short nFlag) {
    short nAnim;

    if (!nAnimsFree) {
        return -1;
    }

    nAnimsFree--;
    nAnim = AnimsFree[nAnimsFree];

    if (nSprite == -1) {
        nSprite = insertsprite(nSector, 500);
    }

    sprite[nSprite].x = x;
    sprite[nSprite].y = y;
    sprite[nSprite].z = z;
    sprite[nSprite].cstat = 0;

    if (nFlag & 4) {
        sprite[nSprite].pal = 4;
        sprite[nSprite].shade = -64;
    } else {
        sprite[nSprite].pal = 0;
        sprite[nSprite].shade = -12;
    }

    sprite[nSprite].clipdist = 10;
    sprite[nSprite].xrepeat = nRepeat;
    sprite[nSprite].yrepeat = nRepeat;
    sprite[nSprite].picnum = 1;
    sprite[nSprite].ang = 0;
    sprite[nSprite].xoffset = 0;
    sprite[nSprite].yoffset = 0;
    sprite[nSprite].xvel = 0;
    sprite[nSprite].zvel = 0;
    sprite[nSprite].yvel = 0;

    if (sprite[nSprite].statnum < 900) {
        sprite[nSprite].hitag = -1;
    }

    sprite[nSprite].lotag = HeadRun() + 1;
    sprite[nSprite].owner = -1;
    sprite[nSprite].extra = AddRunRec(sprite[nSprite].lotag - 1, nAnim | 0x100000);
    AnimRunRec[nAnim] = AddRunRec(NewRun, nAnim | 0x100000);

    AnimList[nAnim].nSeq = SeqOffsets[val] + val2;
    AnimList[nAnim].nFrame = 0;
    AnimList[nAnim].nSprite = nSprite;
    AnimFlags[nAnim] = (unsigned char)nFlag;
    AnimList[nAnim].field_04 = 256;

    if (nFlag & 0x80) {
        sprite[nSprite].cstat |= 2;
    }

    return nAnim;
}

short GetAnimSprite(short nAnim) {
    return AnimList[nAnim].nSprite;
}

void FuncAnim(int a, int b, short nRun) {
    short nAnim = RunData[nRun].nVal;
    short nSprite;
    short nSeq;
    int nMessage;

    if (!(nAnim >= 0 && nAnim < 400)) {
        __assert(0, "nAnim >= 0 && nAnim < kMaxAnims", "anims.c", 212);
    }

    nSprite = AnimList[nAnim].nSprite;
    nSeq = AnimList[nAnim].nSeq;
    nMessage = a & 0x7f0000;

    switch (nMessage) {
        case 0x20000: {
            short nFrame = AnimList[nAnim].nFrame;

            if (!(sprite[nSprite].cstat & 0x8000)) {
                MoveSequence(nSprite, nSeq, nFrame);
            }

            if (sprite[nSprite].statnum == 404) {
                short nIgnitedSprite = sprite[nSprite].hitag;
                if (nIgnitedSprite > -1) {
                    sprite[nSprite].x = sprite[nIgnitedSprite].x;
                    sprite[nSprite].y = sprite[nIgnitedSprite].y;
                    sprite[nSprite].z = sprite[nIgnitedSprite].z;

                    if (sprite[nIgnitedSprite].sectnum != sprite[nSprite].sectnum) {
                        if (sprite[nIgnitedSprite].sectnum < 0 || sprite[nIgnitedSprite].sectnum >= 1024) {
                            DestroyAnim(nAnim);
                            mydeletesprite(nSprite);
                            return;
                        }
                        mychangespritesect(nSprite, sprite[nIgnitedSprite].sectnum);
                    }

                    if (!nFrame) {
                        if (sprite[nIgnitedSprite].cstat != (short)0x8000) {
                            short hitag2 = sprite[nIgnitedSprite].hitag;
                            sprite[nIgnitedSprite].hitag--;
                            if (hitag2 >= 15) {
                                DamageEnemy(nIgnitedSprite, -1, (sprite[nIgnitedSprite].hitag - 14) * 2);
                                if (sprite[nIgnitedSprite].shade < 100) {
                                    sprite[nIgnitedSprite].pal = 0;
                                    sprite[nIgnitedSprite].shade++;
                                }
                                if (!(sprite[nIgnitedSprite].cstat & 0x101)) {
                                    DestroyAnim(nAnim);
                                    mydeletesprite(nSprite);
                                    return;
                                }
                            } else {
                                sprite[nIgnitedSprite].hitag = 1;
                                DestroyAnim(nAnim);
                                mydeletesprite(nSprite);
                            }
                        } else {
                            sprite[nIgnitedSprite].hitag = 1;
                            DestroyAnim(nAnim);
                            mydeletesprite(nSprite);
                        }
                    }
                }
            }

            AnimList[nAnim].nFrame++;
            if (AnimList[nAnim].nFrame >= SeqSize[nSeq]) {
                if (AnimFlags[nAnim] & 0x10) {
                    AnimList[nAnim].nFrame = 0;
                } else if (nSeq == nPreMagicSeq) {
                    AnimList[nAnim].nFrame = 0;
                    AnimList[nAnim].nSeq = nMagicSeq;
                    AnimFlags[nAnim] |= 0x10;
                    sprite[AnimList[nAnim].nSprite].cstat |= 2;
                } else if (nSeq == nSavePointSeq) {
                    AnimList[nAnim].nFrame = 0;
                    AnimList[nAnim].nSeq++;
                    AnimFlags[nAnim] |= 0x10;
                } else {
                    DestroyAnim(nAnim);
                    mydeletesprite(nSprite);
                }
                return;
            }
            return;
        }
        case 0x90000: {
            PlotSequence(a & 0xFFFF, nSeq, AnimList[nAnim].nFrame, 0x101);
            tsprite[a & 0xFFFF].owner = -1;
            return;
        }
        case 0xA0000:
            return;
        default:
            DebugOut("unknown msg %x for anim\n", nMessage);
            return;
    }
}

void BuildExplosion(short nSprite) {
    short nSector = sprite[nSprite].sectnum;
    int nSeq = 36;

    if (SectFlag[nSector] & 0x2000) {
        nSeq = 75;
    } else if (sprite[nSprite].z == sector[nSector].floorz) {
        nSeq = 34;
    }

    BuildAnim(-1, nSeq, 0, sprite[nSprite].x, sprite[nSprite].y, sprite[nSprite].z, sprite[nSprite].sectnum, sprite[nSprite].xrepeat, 4);
}

int BuildSplash(short nSprite, short nSector) {
    int nRepeat;
    short nSound;
    short bIsLava;
    short nSeq;
    short nFlag;
    short nAnim;

    if (sprite[nSprite].statnum != 200) {
        nRepeat = sprite[nSprite].xrepeat + (RandomWord() % sprite[nSprite].xrepeat);
        nSound = 1;
    } else {
        nRepeat = 20;
        nSound = 0;
    }

    bIsLava = SectFlag[nSector] & 0x4000;
    if (bIsLava) {
        nSeq = 43;
        nFlag = 4;
    } else {
        nSeq = 35;
        nFlag = 0;
    }

    nAnim = BuildAnim(-1, nSeq, 0, sprite[nSprite].x, sprite[nSprite].y, sector[nSector].floorz, nSector, nRepeat, nFlag);
    if (!bIsLava) {
        D3PlayFX(StaticSound[nSound] | 0xa00, AnimList[nAnim].nSprite);
    }

    return AnimList[nAnim].nSprite;
}
