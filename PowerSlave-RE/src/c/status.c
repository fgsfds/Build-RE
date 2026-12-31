#include <stdarg.h>
#include "build95.h"
#include "sequence.h"
#include "player.h"
#include "status.h"

typedef struct {
    short nSeq;
    short nFrame;
    short nPage;
    signed char nPrevAnim;
    signed char nNextAnim;
} StatusAnimEntry;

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
extern short ammopages;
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
extern int nLocalPlayer;
extern short message_timer;
extern char message_text[];
extern short screensize;
extern short nScreenWidth;
extern short textpages;
extern short nPlayerLives[], barpages;

extern int vsprintf(char *buf, const char *fmt, va_list ap);
extern void SetItemSeq(void);
extern short nHealthFrames;
extern short nMagicFrames;
extern short nHealthFrame;
extern short nMagicFrame;
extern short tilesizy[];
extern short statusx;
extern short statusy;

void RefreshStatus(void) {
    int keys;
    short lives = nPlayerLives[nLocalPlayer];
    int i;

    if (lives < 0 || (int)lives > 5) {
        bail2dos("illegal value for nPlayerLives #%d\n", nLocalPlayer);
    }
    BuildStatusAnim(145 + lives * 2, 0);

    /* Keys occupy the high nibble, with two status sequences per key. */
    keys = PlayerList[nLocalPlayer].keys;
    for (i = 0; i < 4; i++) {
        if (keys & 0x1000) {
            BuildStatusAnim(37 + i * 2, 0);
        }
        keys >>= 1;
    }
    barpages = numpages;
    SetPlayerItem(nLocalPlayer, nPlayerItem[nLocalPlayer]);
    SetHealthFrame(0);
    SetMagicFrame();
    SetAirFrame();
}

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
    for (i = 0; i < 3; i++) {
        nDigit[i] = 0;
    }
    SetCounter(0);
    SetHealthFrame(0);
    SetMagicFrame();
    for (i = 0; i < 50; i++) {
        StatusAnimsFree[i] = (unsigned char)i;
    }
    nAnimsFree = (short)i;
    nLastAnim = -1;
    nFirstAnim = -1;
    nItemSeq = -1;
    statusx = (short)(nScreenWidth - 320);
    statusy = (short)(nScreenHeight - 200);
    textpages = 0;
    message_timer = 0;
}

int BuildStatusAnim(short val, short nFlags) {
    int nStatusAnim;

    if (nAnimsFree <= 0) {
        return -1;
    }

    nAnimsFree--;
    nStatusAnim = StatusAnimsFree[nAnimsFree];

    StatusAnim[nStatusAnim].nPrevAnim = -1;
    StatusAnim[nStatusAnim].nNextAnim = (signed char)nLastAnim;

    if (nLastAnim >= 0) {
        StatusAnim[nLastAnim].nPrevAnim = (signed char)nStatusAnim;
    } else {
        nFirstAnim = nStatusAnim;
    }

    nLastAnim = nStatusAnim;
    StatusAnim[nStatusAnim].nSeq = val;
    StatusAnim[nStatusAnim].nFrame = 0;
    StatusAnim[nStatusAnim].nPage = numpages;
    StatusAnimFlags[nStatusAnim] = (unsigned char)nFlags;
    return nStatusAnim;
}

void DestroyStatusAnim(short nAnim) {
    short nPrev = StatusAnim[nAnim].nPrevAnim;
    short nNext = StatusAnim[nAnim].nNextAnim;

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

    StatusAnimsFree[nAnimsFree++] = (unsigned char)nAnim;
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
    airframe = (short)(PlayerList[nLocalPlayer].nAir / airperline);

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

/* Watcom lays out these helpers after their tail callers. The inventory
 * selector also shares its out-of-line branch with the preceding span. */
void SetCounterDigits(void) {
    nDigit[2] = (short)(3 * (nCounter / 100 % 10));
    nDigit[1] = (short)(3 * (nCounter / 10 % 10));
    nDigit[0] = (short)(3 * (nCounter % 10));
    ammopages = numpages;
}

void SetCounterImmediate(short nVal) {
    SetCounter(nVal);
    nCounter = nCounterDest;
    SetCounterDigits();
}

void SetItemSeq2(int nSeqOffset) {
    int nItem = nPlayerItem[nLocalPlayer];

    if (PlayerList[nLocalPlayer].nMagic < nItemMagic[nItem]) {
        nItemAltSeq = 2;
    } else {
        nItemAltSeq = 0;
    }

    nItemSeq = nSeqOffset + nItemAltSeq;
    nItemFrame = 0;
    nItemFrames = SeqSize[nStatusSeqOffset + nItemSeq];
}

void SetItemSeq(void) {
    short nItem = nPlayerItem[nLocalPlayer];
    if (nItem >= 0) {
        SetItemSeq2(nItemSeqOffset[nItem]);
    } else {
        nItemSeq = -1;
    }
}

/* RefreshStatus passes the full local player index in EAX.
 * The item update uses the signed low word. */
void SetPlayerItem(int player, short nItem) {
    short nPlayer = (short)player;

    nPlayerItem[nPlayer] = nItem;
    if (nPlayer == nLocalPlayer) {
        SetItemSeq();
        if (nItem >= 0) {
            BuildStatusAnim(156 + 2 * PlayerList[nPlayer].items[nItem], 0);
        }
    }
}

void SetNextItem(short nPlayer) {
    short nItem = nPlayerItem[nPlayer];
    short i;

    i = 6;
    do {
        nItem++;
        if ((int)nItem == 6) {
            nItem = 0;
        }
        if (PlayerList[nPlayer].items[nItem] != 0) {
            break;
        }
    } while (--i > 0);

    if (i > 0) {
        SetPlayerItem(nPlayer, nItem);
    }
}

void SetPrevItem(short nPlayer) {
    short nItem;
    short i;

    nItem = nPlayerItem[nPlayer];
    if ((int)nItem == -1) {
        return;
    }
    i = 6;
    do {
        nItem--;
        if (nItem < 0) {
            nItem = 5;
        }
        if (PlayerList[nPlayer].items[nItem] != 0) {
            break;
        }
    } while (--i > 0);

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

#ifdef RELEASE_SEPT
#define UnMaskStatus UnmaskStatus
#endif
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
