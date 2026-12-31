/*
Copyright (C) 2010-2019 EDuke32 developers and contributors
Copyright (C) 2019 sirlemonhead, Nuke.YKT

This file is part of PCExhumed.

PCExhumed is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License version 2
as published by the Free Software Foundation.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.
*/

/* Dispatch and channel logic adapted from PCExhumed runlist.cpp
 * (NBlood 6f382f3). The DOS versions pack the message into one dword
 * and keep 16-bit links. See licenses/GPL-2.0.txt. */
#include "build95.h"
#include "player.h"
#include "runlist.h"
#include "trigdat.h"
#include "buildaux.h"

extern short sintable[2048];
extern int ksqrt(int n);
extern long cansee(long x1, long y1, long z1, short sect1,
                   long x2, long y2, long z2, short sect2);

#ifdef RELEASE_SEPT
#define RUN_LINE(early, retail) (early)
#else
#define RUN_LINE(early, retail) (retail)
#endif

short GrabRun(void) {
    if (RunCount <= 0 || (int)RunCount > 25600) {
        __assert(0, "RunCount >0 && RunCount<=MAXRUN", "runlist.c", RUN_LINE(115, 122));
    }
    RunCount--;
    return RunFree[RunCount];
}

#ifdef RELEASE_SEPT
int FreeRun(nRun)
short nRun;
{
#else
int FreeRun(short nRun) {
#endif
    RunRec *rec;
    if (RunCount < 0 || (int)RunCount >= 25600) {
        __assert(0, "RunCount>=0 && RunCount<MAXRUN", "runlist.c", RUN_LINE(128, 135));
    }
    if (nRun < 0 || (int)nRun >= 25600) {
        __assert(0, "run>=0 && run<MAXRUN", "runlist.c", RUN_LINE(129, 136));
    }

    RunFree[RunCount++] = nRun;

    rec = &RunData[nRun];
    rec->prev = -1;
    rec->value = -1;
    rec->next = rec->prev;
    return 1;
}

short HeadRun(void) {
    short nRun = GrabRun();
    RunData[nRun].next = -1;
    RunData[nRun].prev = -1;
    return nRun;
}

void InitRun(void) {
    short i;
    RunCount = 25600;
    nStackCount.depth = 0;

    for (i = 0; (int)i < 25600; i++) {
        RunFree[i] = i;
        RunData[i].value = -1;
        RunData[i].next = RunData[i].prev = -1;
    }

    RunChain = HeadRun();
    NewRun = RunChain;

    for (i = 0; (int)i < 8; i++) {
        PlayerList[i].nRun = -1;
    }

    nRadialSpr = -1;
}

short UnlinkRun(short nRun) {
    RunRec *rec;
    if (nRun < 0 || (int)nRun >= 25600) {
        __assert(0, "RunNum >= 0 && RunNum<MAXRUN", "runlist.c", RUN_LINE(211, 218));
    }

    rec = &RunData[nRun];
    if (nRun == RunChain) {
        RunChain = rec->next;
        return nRun;
    }

    if (rec->prev >= 0) {
        RunData[rec->prev].next = rec->next;
    }
    if (rec->next >= 0) {
        RunData[rec->next].prev = rec->prev;
    }

    return nRun;
}

short InsertRun(short RunLst, short RunNum) {
    RunRec *rec;

    if (RunLst < 0 || (int)RunLst >= 25600) {
        __assert(0, "RunLst >= 0 && RunLst<MAXRUN", "runlist.c", RUN_LINE(233, 240));
    }
    if (RunNum < 0 || (int)RunNum >= 25600) {
        __assert(0, "RunNum >= 0 && RunNum<MAXRUN", "runlist.c", RUN_LINE(234, 241));
    }

    rec = &RunData[RunNum];
    rec->prev = RunLst;
    rec->next = RunData[RunLst].next;
    if (rec->next >= 0) {
        RunData[RunData[RunLst].next].prev = RunNum;
    }

    RunData[RunLst].next = RunNum;
    return RunNum;
}

short AddRunRec(short head, int val) {
    short nRun = GrabRun();
    RunData[nRun].value = val;
    InsertRun(head, nRun);
    return nRun;
}

#ifdef RELEASE_SEPT
/* C89 promotes the parameter at the call site. The callee still uses
 * the low word for the range check and both subsequent calls. */
void DoSubRunRec(RunPtr)
short RunPtr;
{
#else
void DoSubRunRec(short RunPtr) {
#endif
    if (RunPtr < 0 || (int)RunPtr >= 25600) {
        __assert(0, "RunPtr>=0 && RunPtr<MAXRUN", "runlist.c", RUN_LINE(279, 286));
    }
    UnlinkRun(RunPtr);
    FreeRun(RunPtr);
}

void CleanRunRecs(void) {
    short runPtr = RunChain;
    short nextPtr = runPtr;
    if (runPtr >= 0) {
        if ((int)runPtr >= 25600) {
            __assert(0, "NxtPtr<MAXRUN", "runlist.c", RUN_LINE(311, 318));
        }
        nextPtr = RunData[nextPtr].next;
    }

    while ((runPtr = nextPtr) >= 0) {
        if ((int)runPtr >= 25600) {
            __assert(0, "RunPtr<MAXRUN", "runlist.c", RUN_LINE(317, 324));
        }
        /* DoSubRunRec unlinks and frees the current record. */
        nextPtr = RunData[runPtr].next;
        if ((RunData[runPtr].value >> 16) < 0) {
            DoSubRunRec(runPtr);
        }
    }
}

void SubRunRec(short RunPtr) {
    if (RunPtr < 0 || (int)RunPtr >= 25600) {
        __assert(0, "RunPtr>=0 && RunPtr<MAXRUN", "runlist.c", RUN_LINE(351, 358));
    }
    RunData[RunPtr].value = 0U - (unsigned)totalmoves;
}

void SendMessageToRunRec(short nRun, int nMessage, int nDamage) {
    /* The original compares the extracted index with a packed constant.
     * Preserve the September strict bound and the retail inclusive one. */
    short nFunc = (short)(RunData[nRun].value >> 16);
    if (nFunc < 0) {
        return;
    }
#ifdef RELEASE_SEPT
    if (nFunc < 0 || (int)nFunc >= 0x320000) {
        __assert(0, "func>=0 && func<FUNC_MAX", "runlist.c", 369);
    }
    funclist.handlers[nFunc](nMessage, nDamage, nRun);
#else
    if (nFunc < 0 || (int)nFunc > 0x260000) {
        __assert(0, "func>=0 && func<=FUNC_MAX", "runlist.c", 376);
    }
    if ((int)nFunc <= 0x260000) {
        funclist.handlers[nFunc](nMessage, nDamage, nRun);
    }
#endif
}

void ExplodeSignalRun(void) {
    short nextPtr = RunChain;
    short runPtr;
    if (nextPtr >= 0) {
        if ((int)nextPtr >= 25600) {
            __assert(0, "NxtPtr<MAXRUN", "runlist.c", RUN_LINE(390, 403));
        }
        nextPtr = RunData[nextPtr].next;
    }

    while ((runPtr = nextPtr) >= 0) {
        int val;
        if ((int)runPtr >= 25600) {
            __assert(0, "RunPtr<MAXRUN", "runlist.c", RUN_LINE(396, 409));
        }
        val = RunData[runPtr].value;
        nextPtr = RunData[runPtr].next;
        if (val >= 0) {
            SendMessageToRunRec(runPtr, 0xa0000, 0);
        }
    }
}

void PushMoveRun(int val) {
    if ((int)nStackCount.depth < 200) {
        sRunStack[nStackCount.depth++] = val;
    }
}

int PopMoveRun(void) {
    if (nStackCount.depth <= 0) {
        bail2dos("PopMoveRun() called inappropriately\n");
    }
    nStackCount.depth--;
    return sRunStack[nStackCount.depth];
}

void SignalRun(int number, int msg) {
    short NxtPtr = (short)number;
    short runPtr;
    if (NxtPtr == RunChain && nStackCount.signaling != 0) {
#ifdef RELEASE_SEPT
        bail2dos("run within a run\n");
#endif
        PushMoveRun(msg);
        return;
    }

    while (1) {
        nStackCount.signaling = 1;
        if (NxtPtr >= 0) {
            if ((int)NxtPtr >= 25600) {
                __assert(0, "NxtPtr<MAXRUN", "runlist.c", RUN_LINE(460, 473));
            }
            NxtPtr = RunData[NxtPtr].next;
        }

        while ((runPtr = NxtPtr) >= 0) {
            if ((int)runPtr >= 25600) {
                __assert(0, "RunPtr<MAXRUN", "runlist.c", RUN_LINE(466, 479));
            }
            NxtPtr = RunData[runPtr].next;
            if (RunData[runPtr].value >= 0) {
                SendMessageToRunRec(runPtr, msg, 0);
            }
        }

        nStackCount.signaling = 0;
        if (nStackCount.depth == 0) {
            return;
        }
        msg = PopMoveRun();
        NxtPtr = RunChain;
    }
}

void InitChan(void) {
    short i;
    ChannelList = -1;
    ChannelLast = -1;
    for (i = 0; (int)i < 4096; i++) {
        channel[i].value = -1;
        channel[i].run = HeadRun();
        channel[i].next = -1;
        channel[i].flags = 0;
    }
}

void ChangeChannel(short nChannel, short nVal) {
    if (channel[nChannel].next < 0) {
        channel[nChannel].next = ChannelList;
        ChannelList = nChannel;
    }
    channel[nChannel].value = nVal;
    channel[nChannel].flags |= 2;
}

void ReadyChannel(short nChannel) {
    if (channel[nChannel].next < 0) {
        channel[nChannel].next = ChannelList;
        ChannelList = nChannel;
    }
    channel[nChannel].flags |= 1;
}

void ProcessChannels(void) {
    short tail;
    short first;

    do {
        tail = -1;
        first = -1;
        while (ChannelList >= 0) {
            RunChannel *ch = &channel[ChannelList];
            short next = ch->next;
            short flags = ch->flags;

            if ((int)(short)(flags & 2)) {
                ch->flags ^= 2;
                SignalRun(ch->run, ChannelList | 0x10000);
            }
            if ((int)(short)(flags & 1)) {
                ch->flags ^= 1;
                SignalRun(ch->run, 0x30000);
            }
            if (!ch->flags) {
                channel[ChannelList].next = -1;
            } else if ((int)first == -1) {
                first = ChannelList;
                tail = ChannelList;
            } else {
                channel[tail].next = ChannelList;
                tail = ChannelList;
            }
            ChannelList = next;
        }
        ChannelList = first;
    } while ((int)first != -1);
}

int FindChannel(int value) {
    int i;
    for (i = 0; i < 4096; i++) {
        if (channel[i].value == -1) {
            channel[i].value = value;
            return i;
        }
    }
    return -1;
}

int AllocChannel(int value) {
    if (value) {
        int i;
        for (i = 0; i < 4096; i++) {
            if (channel[i].value == value) {
                return i;
            }
        }
    }
    return FindChannel(value);
}

void ExecObjects(void) {
    ProcessChannels();
    SignalRun(RunChain, 0x20000);
}

/* Test each axis against the radius before measuring horizontal distance.
 * The deltas wrap at 32 bits. Height uses a coarser scale. */
int CheckRadialDamage(short spr) {
    spritetype *s, *blast;
    int damage, distance;
    /* September keeps Y in a register where retail keeps X. */
#ifdef RELEASE_SEPT
    int dx, dy, dz;
#else
    int dy, dx, dz;
#endif
    short saved, angle;

    if (spr == nRadialSpr)
        return 0;
    s = &sprite[spr];
    if (!(int)(short)(s->cstat & 0x101))
        return 0;
    blast = &sprite[nRadialSpr];
    if ((int)s->statnum >= 1024 || (int)blast->statnum >= 1024)
        return 0;
    if ((int)s->statnum != 100 && spr == nRadialOwner)
        return 0;
    dx = (int)((unsigned long)s->x - blast->x) >> 8;
    dy = (int)((unsigned long)s->y - blast->y) >> 8;
    dz = (int)((unsigned long)s->z - blast->z) >> 12;
    if (klabs(dx) > nDamageRadius || klabs(dy) > nDamageRadius || klabs(dz) > nDamageRadius)
        return 0;

    damage = 0;
    distance = ksqrt((unsigned)dx * dx + (unsigned)dy * dy);
    if (distance < nDamageRadius) {
        /* The sight check sees a collidable target, even when the
         * original flags only enabled one of the two collision bits. */
        saved = s->cstat;
        s->cstat = 0x101;
        /* The signed test bypasses visibility for every status >= 151. */
        if (152 - s->statnum <= 1 || (short)cansee(
                blast->x, blast->y, (long)((unsigned long)blast->z - 512), blast->sectnum,
                s->x, s->y, (long)((unsigned long)s->z - 8192), s->sectnum)) {
            damage = (int)((unsigned)(nDamageRadius - distance) * nRadialDamage) / nDamageRadius;
            if (damage < 0)
                damage = 0;
            else if (damage > 20) {
                angle = GetMyAngle(dx, dy);
                s->xvel += (int)((unsigned)sintable[(angle + 512) & 2047] * damage) >> 3;
                s->yvel += (int)((unsigned)sintable[angle & 2047] * damage) >> 3;
                /* Apply the vertical kick before clamping the signed word. */
                s->zvel -= ((unsigned)damage << 5) - ((unsigned)damage << 3);
                if ((int)s->zvel < -3584)
                    s->zvel = -3584;
            }
        }
        s->cstat = saved;
    }
    if (damage > 32767)
        damage = 32767;
    return damage;
}

void RadialDamageEnemy(short nSprite, short nDamage, short nRadius) {
    if (!nRadius) {
        return;
    }
    funclist.radialDepth++;
#ifdef RELEASE_SEPT
    if ((int)funclist.radialDepth > 1) {
        bail2dos("RadialDamageEnemy called recursively!\n");
    }
#endif
    if ((int)nRadialSpr != -1) {
        return;
    }
    nRadialDamage = nDamage * 4;
    nDamageRadius = nRadius;
    nRadialSpr = nSprite;
    nRadialOwner = sprite[nSprite].owner;
    ExplodeSignalRun();
    nRadialSpr = -1;
    funclist.radialDepth--;
}
