#include <stdarg.h>
#include <string.h>
#include "build95.h"
#include "sequence.h"
#include "player.h"
#include "status.h"
#include "cache1d.h"
#include "buildaux.h"
#include "hud.h"

extern short bFullScreen, bCoordinates, lastfps, inita;
extern short nViewLeft, nViewTop, nViewRight, nViewBottom;
extern int nNetTime, nNetPlayerCount;
extern short nTotalPlayers, nPlayerScore[];
extern volatile long totalclock;
extern short bHolly, nSnakeCam;
extern char sHollyStr[];
extern void NoClip(void);
extern void Clip(void);
extern void overwritesprite(int x, int y, int tilenum, int shade, int stat, int dapalnum);
extern int sprintf(char *dst, const char *fmt, ...);
extern char *_itoa(int value, char *buffer, int radix);
extern int MyGetStringWidth(const char *s);
/* The HUD sign-extends shade from a word. The text renderer consumes
 * the low byte of that argument. */
extern int myprintext(short x, short y, const char *s, short shade);
extern void printext(long x, long y, const unsigned char *buffer, short tilenum,
                     unsigned char invisiblecol);

extern int totalmoves;
extern short ammodelay;
extern short nMaskY;
extern short bHiRes;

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
extern StatusItems nItemSeqOffset;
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

/* Looping entries wrap. The rest hold the last frame until every
 * page has displayed it. */
void MoveStatusAnims(void) {
    short anim = nFirstAnim;

    while ((int)anim != -1) {
        short seq = nStatusSeqOffset + StatusAnim[anim].nSeq;
        MoveSequence(-1, seq, StatusAnim[anim].nFrame);
        if (++StatusAnim[anim].nFrame >= SeqSize[seq]) {
            if ((int)(unsigned char)(StatusAnimFlags[anim] & 0x10))
                StatusAnim[anim].nFrame = 0;
            else
                StatusAnim[anim].nFrame = SeqSize[seq] - 1;
        }
        anim = StatusAnim[anim].nPrevAnim;
    }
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

void DrawStatusAnims(void) {
    short anim = nFirstAnim, next, seq;
    while ((int)anim != -1) {
        next = StatusAnim[anim].nPrevAnim;
        seq = nStatusSeqOffset + StatusAnim[anim].nSeq;
        DrawStatusSequence(seq, StatusAnim[anim].nFrame, 0);
        if (StatusAnim[anim].nFrame >= SeqSize[seq] - 1 &&
            !(int)(unsigned char)(StatusAnimFlags[anim] & 0x10) &&
            --StatusAnim[anim].nPage <= 0) {
            DestroyStatusAnim(anim);
        }
        anim = next;
    }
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
        SetItemSeq2(nItemSeqOffset.sequence[nItem]);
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

void MoveStatus(void) {
    short i;
    int delta, halfway;

    if (nItemSeq >= 0 && ++nItemFrame >= nItemFrames) {
        if ((int)nItemSeq == 67) {
            SetItemSeq();
        } else {
            nItemSeq -= nItemAltSeq;
            if (!nItemAltSeq && !(totalmoves & 31))
                nItemAltSeq = 1;
            else if ((int)nItemAltSeq < 2)
                nItemAltSeq = 0;

            nItemSeq += nItemAltSeq;
            nItemFrame = 0;
            nItemFrames = SeqSize[nStatusSeqOffset + nItemSeq];
        }
    }
    if (message_timer && (message_timer -= 4) <= 0) {
        if (screensize < nScreenWidth)
            textpages = numpages;
        message_timer = 0;
    }
    MoveStatusAnims();
    if (nCounter != nCounterDest) {
        if (--ammodelay > 0)
            return;

        ammopages = numpages;
        delta = (int)((unsigned)nCounterDest - nCounter);
        halfway = nCounter + (delta >> 1);
        if (delta > 0) {
            if (delta > 30) {
                nCounter = halfway;
                SetCounterDigits();
                return;
            }
            for (i = 0; (int)i < 3; i++) {
                if ((int)++nDigit[i] <= 27)
                    break;
                if ((int)nDigit[i] >= 30)
                    nDigit[i] -= 30;
            }
        } else {
            if (delta < -30) {
                nCounter = halfway;
                SetCounterDigits();
                return;
            }
            for (i = 0; (int)i < 3; i++) {
                if (--nDigit[i] < 0)
                    nDigit[i] += 30;
                if ((int)nDigit[i] < 27)
                    break;
            }
        }

        /* A wheel takes three animation frames to advance one digit. */
        if (!(nDigit[0] % 3)) {
            int value = nDigit[2] / 3 * 100 + nDigit[1] / 3 * 10;
            value += nDigit[0] / 3;
            nCounter = value;
        }
        ammodelay = 4 - (klabs((int)((unsigned)nCounterDest - nCounter)) >> 1);
        if ((int)ammodelay < 1)
            ammodelay = 1;
    } else {
        nCounter = nCounterDest;
        ammopages = numpages;
        ammodelay = 3;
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

void LoadStatus(void) {
    short width;
    short i;
    short count;
    short entries[1024];
    int handle;
    int n, height;
    short *out;

    for (i = 0; i < nScreenWidth; i++)
        statusmask[i] = nScreenHeight;
    nMaskY = nScreenHeight;
    handle = kopen4load("status.msk", 1);
    if (!handle)
        return;
    /* The first word is a byte count. The other header word is
     * discarded. The original trusts the size of this game resource. */
    kread(handle, &width, 2);
    count = (unsigned)width >> 1;
    kread(handle, &i, 2);
    kread(handle, entries, width);
    kclose(handle);
    i = 0;
    out = &statusmask[i];
    for (n = 0; n < count; n++) {
        height = entries[n] * nScreenHeight;
        height /= 200;
        height = nScreenHeight - height;
        *out++ = nScreenHeight - height;
        if (bHiRes)
            *out++ = nScreenHeight - height;
        if (nScreenHeight - height < nMaskY)
            nMaskY = nScreenHeight - height;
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

void DrawStatus(void) {
    int i, x;
    short spacing, flash, center;
    char fps[12], score[20], coords[50];
    spritetype *player;

    if (!bFullScreen && nNetTime) {
        if (bHiRes)
            NoClip();
        if (barpages > 0) {
            DrawStatusSequence(nStatusSeqOffset, 0, 0);
            barpages--;
        }
        DrawStatusSequence(nStatusSeqOffset + 128, 0, 0);
        DrawStatusSequence(nStatusSeqOffset + 127, 0, 0);
        DrawStatusSequence(nStatusSeqOffset + 1, nHealthFrame, nHealthLevel);
        DrawStatusSequence(nStatusSeqOffset + 129, nMagicFrame, nMagicLevel);
        if (++nHealthFrame >= nHealthFrames)
            nHealthFrame = 0;
        if (++nMagicFrame >= nMagicFrames)
            nMagicFrame = 0;
        DrawStatusSequence(nStatusSeqOffset + 125, 0, 0);
        DrawStatusSequence(nStatusSeqOffset + 130, 0, 0);
        DrawStatusSequence(nStatusSeqOffset + 131, 0, 0);
        if (nItemSeq >= 0)
            DrawStatusSequence(nStatusSeqOffset + nItemSeq, nItemFrame, 0);
        DrawStatusAnims();
        if (airpages) {
            DrawStatusSequence(nStatusSeqOffset + 133, airframe, 0);
            airpages--;
        }
        DrawStatusSequence(nStatusSeqOffset + 35, ((inita + 128) & 2047) >> 8, 0);
        if (bCoordinates)
            printext(nScreenWidth - 20, nViewTop,
                     (const unsigned char *)_itoa(lastfps, fps, 10), 159, 255);
        if (ammopages) {
            ammopages--;
            DrawStatusSequence(nStatusSeqOffset + 44, nDigit[2], 0);
            DrawStatusSequence(nStatusSeqOffset + 45, nDigit[1], 0);
            DrawStatusSequence(nStatusSeqOffset + 46, nDigit[0], 0);
        }
        if (bHiRes)
            Clip();
    }

    if (nNetPlayerCount) {
        NoClip();
        spacing = 320 / (nTotalPlayers + 1);
        x = spacing;
        if ((totalclock / 120) & 1)
            flash = -100;
        else
            flash = 127;
        for (i = 0; i < nTotalPlayers; i++) {
            short shade;
            if (nItemSeqOffset.score[i] != nPlayerScore[i]) {
                nItemSeqOffset.score[i] = nPlayerScore[i];
                nItemSeqOffset.expires[i] = totalclock + 30;
            } else if (nItemSeqOffset.expires[i] && nItemSeqOffset.expires[i] <= totalclock) {
                nItemSeqOffset.expires[i] = 0;
            }
            overwritesprite(x, 7, (short)(i + 3593), 0, 3, 0);
            if (i != nLocalPlayer)
#ifdef RELEASE_SEPT
                shade = 127;
#else
                shade = -100;
#endif
            else
                shade = flash;
            sprintf(score, "%d", nPlayerScore[i]);
            myprintext(x - (MyGetStringWidth(score) >> 1), 4, score, shade);
            x += spacing;
        }
        /* Round a running clock up to whole seconds. Zero replaces
         * the clock with the end-of-game message. */
        if (nNetTime >= 0) {
            int y;
            if (nNetTime) {
                nNetTime += 29;
                sprintf(score, "%d.%02d", nNetTime / 1800, nNetTime / 30 % 60);
#ifdef RELEASE_EU
                y = nViewTop;
                if (bHiRes)
                    y /= 2;
                if (nViewTop > 0)
                    y += 15;
                else
                    y += 20;
#elif defined(RELEASE_SEPT)
                if (nViewTop > 0)
                    y = nViewTop + 1;
                else
                    y = nViewTop + 15;
#else
                if (nViewTop > 0)
                    y = nViewTop + 15;
                else
                    y = nViewTop + 20;
#endif
                nNetTime -= 29;
            } else {
#ifdef RELEASE_EU
                y = 100;
#else
                y = (nViewTop + nViewBottom) / 2 - 5;
#endif
                strcpy(score, "GAME OVER");
            }
#ifdef RELEASE_EU
            myprintext((320 - MyGetStringWidth(score)) / 2, y, score, 0);
#else
            myprintext((nScreenWidth - MyGetStringWidth(score)) / 2, y, score, 0);
#endif
        }
        Clip();
    }

    if (bCoordinates) {
        center = (nViewLeft + nViewRight) >> 1;
        player = &sprite[PlayerList[nLocalPlayer].nSprite];
        sprintf(coords, "X %d", player->x);
        printext(center, nViewTop + 1, (const unsigned char *)coords, 159, 255);
        sprintf(coords, "Y %d", player->y);
        printext(center, nViewTop + 10, (const unsigned char *)coords, 159, 255);
    }
    if (bHolly) {
        sprintf(message_text, "HOLLY: %s", sHollyStr);
        printext(0, 0, (const unsigned char *)message_text, 159, 255);
    } else if (nSnakeCam >= 0) {
        printext(0, 0, (const unsigned char *)"S E R P E N T   C A M", 159, 255);
    } else if (message_timer) {
        printext(0, 0, (const unsigned char *)message_text, 159, 255);
    }
}
