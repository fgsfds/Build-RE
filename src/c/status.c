#include <stdarg.h>
#include "build95.h"

extern void *memset(void *dst, int c, unsigned int n);

typedef struct {
    short s1;
    short s2;
    short nPage;
    signed char nPrevAnim;
    signed char nNextAnim;
} StatusAnimEntry;

typedef struct {
    short nHealth;
    short field_02[9];
    unsigned short keys;
    short nMagic;
    signed char items[6];
    char pad[34];
} PlayerStatus;

extern short nAnimsFree;
extern short nFirstAnim;
extern short nLastAnim;
extern short numpages;
extern StatusAnimEntry StatusAnim[];
extern unsigned char StatusAnimsFree[];
extern unsigned char StatusAnimFlags[];
extern short nStatusSeqOffset;
extern short nMagicLevel;
extern short nHealthLevel;
extern short nMeterRange;
extern int magicperline;
extern int healthperline;
extern int airperline;
extern int nAirFrames;
extern short airframe;
extern short airpages;
extern int nCounter;
extern int nCounterDest;
extern short nDigit[];
extern short nItemSeq;
extern short nItemAltSeq;
extern short nItemFrame;
extern short nItemFrames;
extern short nItemSeqOffset[];
extern short nScreenHeight;
extern short startdmost[];
extern short statusmask[];
extern short nItemMagic[];
extern short nPlayerItem[];
extern PlayerStatus PlayerList[];
extern int nLocalPlayer;
extern short message_timer;
extern char message_text[];
extern short screensize;
extern short nScreenWidth;
extern short textpages;

extern int vsprintf(char *buf, const char *fmt, va_list ap);
extern void SetItemSeq(void);
extern void SetItemSeq2(int nSeqOffset);
extern short GetSeqPicnum(int nSeq, int nFrame, int nDir);
extern void SetCounter(short nVal);
extern void SetHealthFrame(short nFrame);
extern void SetMagicFrame(void);
extern short nHealthFrames;
extern short nMagicFrames;
extern short nHealthFrame;
extern short nMagicFrame;
extern short tilesizy[];
extern short statusx;
extern short statusy;

void InitStatus(void) {
    int i;
    short pic;

    nStatusSeqOffset = SeqOffsets[26];
    nHealthFrames = SeqSize[nStatusSeqOffset + 1];
    pic = GetSeqPicnum(26, 1, 0);
    nMagicFrames = SeqSize[nStatusSeqOffset + 129];
    nHealthFrame = 0;
    nMagicFrame = 0;
    nHealthLevel = 0;
    nMagicLevel = 0;
    nMeterRange = tilesizy[pic];
    magicperline = 1000 / nMeterRange;
    healthperline = 800 / nMeterRange;
    nAirFrames = SeqSize[nStatusSeqOffset + 133];
    airperline = 100 / nAirFrames;
    nCounter = 0;
    nCounterDest = 0;
    memset(nDigit, 0, 6);
    SetCounter(0);
    SetHealthFrame(0);
    SetMagicFrame();
    for (i = 0; i < 50; i++) {
        StatusAnimsFree[i] = (unsigned char)i;
    }
    nLastAnim = -1;
    nFirstAnim = -1;
    nItemSeq = -1;
    nAnimsFree = (short)i;
    statusx = (short)(nScreenWidth - 320);
    statusy = (short)(nScreenHeight - 200);
    textpages = 0;
    message_timer = 0;
}

int BuildStatusAnim(int val, int nFlags) {
    unsigned char nStatusAnim;

    if (nAnimsFree <= 0) {
        return -1;
    }

    nAnimsFree--;
    nStatusAnim = StatusAnimsFree[nAnimsFree];

    StatusAnim[nStatusAnim].nPrevAnim = -1;
    StatusAnim[nStatusAnim].nNextAnim = (signed char)nLastAnim;

    if (nLastAnim < 0) {
        nFirstAnim = nStatusAnim;
    } else {
        StatusAnim[nLastAnim].nPrevAnim = (signed char)nStatusAnim;
    }

    nLastAnim = nStatusAnim;
    StatusAnim[nStatusAnim].s1 = (short)val;
    StatusAnim[nStatusAnim].s2 = 0;
    StatusAnimFlags[nStatusAnim] = (unsigned char)nFlags;
    StatusAnim[nStatusAnim].nPage = numpages;
    return nStatusAnim;
}

void DestroyStatusAnim(short nAnim) {
    signed char nPrev = StatusAnim[nAnim].nPrevAnim;
    signed char nNext = StatusAnim[nAnim].nNextAnim;

    if (nNext >= 0) {
        StatusAnim[nNext].nPrevAnim = nPrev;
    }
    if (nPrev >= 0) {
        StatusAnim[nPrev].nNextAnim = nNext;
    }
    if (nAnim == nFirstAnim) {
        nFirstAnim = nPrev;
    }
    if (nAnim == nLastAnim) {
        nLastAnim = nNext;
    }

    StatusAnimsFree[nAnimsFree] = (unsigned char)nAnim;
    nAnimsFree++;
}

void SetMagicFrame(void) {
    nMagicLevel = (short)((1000 - PlayerList[nLocalPlayer].nMagic) / magicperline);

    if (nMagicLevel >= nMeterRange) {
        nMagicLevel = nMeterRange - 1;
    }
    if (nMagicLevel < 0) {
        nMagicLevel = 0;
    }

    SetItemSeq();
}

void SetHealthFrame(short nVal) {
    nHealthLevel = (short)((800 - PlayerList[nLocalPlayer].nHealth) / healthperline);

    if (nHealthLevel >= nMeterRange) {
        nHealthLevel = nMeterRange - 1;
    }
    if (nHealthLevel < 0) {
        nHealthLevel = 0;
    }

    if (nVal < 0) {
        BuildStatusAnim(4, 0);
    }
}

void SetAirFrame(void) {
    airframe = (short)(PlayerList[nLocalPlayer].field_02[6] / airperline);

    if (airframe >= nAirFrames) {
        airframe = (short)(nAirFrames - 1);
    } else if (airframe < 0) {
        airframe = 0;
    }

    airpages = numpages;
}

void SetCounter(short nVal) {
    if ((int)nVal > 999) {
        nVal = 999;
    } else if (nVal < 0) {
        nVal = 0;
    }
    nCounterDest = nVal;
}

void SetCounterDigits(void) {
    nDigit[2] = (short)(3 * (nCounter / 100 % 10));
    nDigit[1] = (short)(3 * (nCounter / 10 % 10));
    nDigit[0] = (short)(3 * (nCounter % 10));
}

void SetCounterImmediate(short nVal) {
    SetCounter(nVal);
    nCounter = nCounterDest;
    SetCounterDigits();
}

void SetItemSeq2(int nSeqOffset) {
    short nItem = nPlayerItem[nLocalPlayer];

    if (nItemMagic[nItem] <= PlayerList[nLocalPlayer].nMagic) {
        nItemAltSeq = 0;
    } else {
        nItemAltSeq = 2;
    }

    nItemFrame = 0;
    nItemSeq = (short)(nSeqOffset + nItemAltSeq);
    nItemFrames = SeqSize[nItemSeq + nStatusSeqOffset];
}

void SetItemSeq(void) {
    short nItem = nPlayerItem[nLocalPlayer];
    if (nItem < 0) {
        nItemSeq = -1;
        return;
    }
    SetItemSeq2(nItemSeqOffset[nItem]);
}

void SetPlayerItem(short nPlayer, short nItem) {
    nPlayerItem[nPlayer] = nItem;
    if (nPlayer == nLocalPlayer) {
        SetItemSeq();
        if (nItem >= 0) {
            BuildStatusAnim(156 + 2 * PlayerList[nLocalPlayer].items[nItem], 0);
        }
    }
}

void SetNextItem(short nPlayer) {
    short nItem = nPlayerItem[nPlayer];
    short i;

    for (i = 6; i > 0; i--) {
        nItem++;
        if (nItem == 6) {
            nItem = 0;
        }
        if (PlayerList[nPlayer].items[nItem] != 0) {
            break;
        }
    }

    if (i > 0) {
        SetPlayerItem(nPlayer, nItem);
    }
}

void SetPrevItem(short nPlayer) {
    short nItem;
    short i;

    if (nPlayerItem[nPlayer] == -1) {
        return;
    }

    nItem = nPlayerItem[nPlayer];
    for (i = 6; i > 0; i--) {
        nItem--;
        if (nItem < 0) {
            nItem = 5;
        }
        if (PlayerList[nPlayer].items[nItem] != 0) {
            break;
        }
    }

    if (i > 0) {
        SetPlayerItem(nPlayer, nItem);
    }
}

void StatusMessage(short timer, const char *fmt, ...) {
    va_list ap;
    message_timer = timer;
    va_start(ap, fmt);
    vsprintf(message_text, fmt, ap);
    va_end(ap);
    if (screensize < nScreenWidth) {
        textpages = numpages;
    }
}

void UnMaskStatus(void) {
    short i;
    for (i = 0; i < nScreenWidth; i++) {
        startdmost[i] = nScreenHeight;
    }
}

void MaskStatus(void) {
    short i;
    for (i = 0; i < nScreenWidth; i++) {
        if (startdmost[i] > statusmask[i]) {
            startdmost[i] = statusmask[i];
        }
    }
}
