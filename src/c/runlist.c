#include "build95.h"

typedef struct {
    short a;
    short b;
    short c;
    short d;
} RunChannel;

typedef struct {
    short nRun_pad[31];
    short nRun;
} PlayerRun;

extern short RunCount;
extern short nRadialSpr;
extern short nStackCount;
extern short word_966BE;
extern short ChannelList;
extern short ChannelLast;
extern short RunChain;
extern int sRunStack[];
extern short RunFree[];
extern RunChannel channel[];
extern PlayerRun PlayerList[];
extern int totalmoves;
extern void (*funclist[])(int, int, int);
extern int nRadialDamage;
extern int nDamageRadius;
extern int nRadialOwner;
extern void ExplodeSignalRun(void);

int GrabRun(void) {
    if (RunCount <= 0 || RunCount > 25600) {
        __assert(0, "RunCount > 0 && RunCount <= MAXRUNS", "runlist.c", 122);
    }
    RunCount--;
    return RunFree[RunCount];
}

int FreeRun(short nRun) {
    if (RunCount < 0 || RunCount >= 25600) {
        __assert(0, "RunCount >= 0 && RunCount < MAXRUNS", "runlist.c", 135);
    }
    if (nRun < 0 || nRun >= 25600) {
        __assert(0, "nRun >= 0 && nRun < MAXRUNS", "runlist.c", 136);
    }

    RunFree[RunCount] = nRun;
    RunCount++;

    RunData[nRun].f6 = -1;
    *(int *)&RunData[nRun] = -1;
    RunData[nRun].f4 = RunData[nRun].f6;
    return 1;
}

int HeadRun(void) {
    int nRun = GrabRun();
    RunData[nRun].f4 = -1;
    RunData[nRun].f6 = -1;
    return nRun;
}

void InitRun(void) {
    short i;
    RunCount = 25600;
    nStackCount = 0;

    for (i = 0; i < 25600; i++) {
        *(int *)&RunData[i] = -1;
        RunData[i].f6 = -1;
        RunFree[i] = i;
        RunData[i].f4 = -1;
    }

    RunChain = (short)HeadRun();
    NewRun = RunChain;

    for (i = 0; i < 8; i++) {
        PlayerList[i].nRun = -1;
    }

    nRadialSpr = -1;
}

short UnlinkRun(short nRun) {
    if (nRun < 0 || nRun >= 25600) {
        __assert(0, "nRun >= 0 && nRun < MAXRUNS", "runlist.c", 218);
    }

    if (nRun == RunChain) {
        RunChain = RunData[nRun].f4;
        return nRun;
    }

    if (RunData[nRun].f6 >= 0) {
        RunData[RunData[nRun].f6].f4 = RunData[nRun].f4;
    }
    if (RunData[nRun].f4 >= 0) {
        RunData[RunData[nRun].f4].f6 = RunData[nRun].f6;
    }

    return nRun;
}

int InsertRun(int RunLst, int RunNum) {
    short val;
    if (RunLst < 0 || RunLst >= 25600) {
        __assert(0, "RunLst >= 0 && RunLst < MAXRUNS", "runlist.c", 240);
    }
    if (RunNum < 0 || RunNum >= 25600) {
        __assert(0, "RunNum >= 0 && RunNum < MAXRUNS", "runlist.c", 241);
    }

    RunData[RunNum].f6 = (short)RunLst;
    val = RunData[RunLst].f4;
    RunData[RunNum].f4 = val;

    if (val >= 0) {
        RunData[val].f6 = (short)RunNum;
    }

    RunData[RunLst].f4 = (short)RunNum;
    return RunNum;
}

int AddRunRec(int a, int val) {
    int nRun = GrabRun();
    *(int *)&RunData[nRun] = val;
    InsertRun(a, nRun);
    return nRun;
}

void DoSubRunRec(short RunPtr) {
    if (RunPtr < 0 || RunPtr >= 25600) {
        __assert(0, "RunPtr >= 0 && RunPtr < MAXRUNS", "runlist.c", 286);
    }
    UnlinkRun(RunPtr);
    FreeRun(RunPtr);
}

void CleanRunRecs(void) {
    short nextPtr = RunChain;
    if (nextPtr >= 0) {
        if (nextPtr >= 25600) {
            __assert(0, "nextPtr < MAXRUNS", "runlist.c", 300);
        }
        nextPtr = RunData[nextPtr].f4;
    }

    while (nextPtr >= 0) {
        short runPtr = nextPtr;
        int val;
        if (runPtr >= 25600) {
            __assert(0, "runPtr < MAXRUNS", "runlist.c", 307);
        }
        val = *(int *)&RunData[runPtr] >> 16;
        nextPtr = RunData[runPtr].f4;
        if (val < 0) {
            DoSubRunRec(runPtr);
        }
    }
}

void SubRunRec(short RunPtr) {
    if (RunPtr < 0 || RunPtr >= 25600) {
        __assert(0, "RunPtr >= 0 && RunPtr < MAXRUNS", "runlist.c", 358);
    }
    *(int *)&RunData[RunPtr] = -totalmoves;
}

void SendMessageToRunRec(short nRun, int nMessage, int nDamage) {
    short nFunc = (short)(*(int *)&RunData[nRun] >> 16);
    if (nFunc < 0) {
        return;
    }
    if (nFunc > 0x260000) {
        __assert(0, "nFunc <= 0x260000", "runlist.c", 376);
    }
    if (nFunc <= 0x260000) {
        funclist[nFunc](nMessage, nDamage, nRun);
    }
}

void PushMoveRun(int val) {
    if (nStackCount < 200) {
        sRunStack[nStackCount] = val;
        nStackCount++;
    }
}

int PopMoveRun(void) {
    if (nStackCount <= 0) {
        bail2dos("PopMoveRun() called inappropriately\n");
    }
    nStackCount--;
    return sRunStack[nStackCount];
}

void SignalRun(short NxtPtr, int msg) {
    if (NxtPtr == RunChain && word_966BE != 0) {
        PushMoveRun(msg);
        return;
    }

    while (1) {
        word_966BE = 1;
        if (NxtPtr >= 0) {
            if (NxtPtr >= 25600) {
                __assert(0, "NxtPtr < MAXRUNS", "runlist.c", 420);
            }
            NxtPtr = RunData[NxtPtr].f4;
        }

        while (NxtPtr >= 0) {
            short runPtr = NxtPtr;
            if (runPtr >= 25600) {
                __assert(0, "runPtr < MAXRUNS", "runlist.c", 427);
            }
            NxtPtr = RunData[runPtr].f4;
            if (*(int *)&RunData[runPtr] >= 0) {
                SendMessageToRunRec(runPtr, msg, 0);
            }
        }

        word_966BE = 0;
        if (nStackCount == 0) {
            return;
        }
        msg = PopMoveRun();
        NxtPtr = RunChain;
    }
}

void InitChan(void) {
    int i;
    ChannelList = -1;
    ChannelLast = -1;
    for (i = 0; i < 4096; i++) {
        channel[i].c = -1;
        channel[i].a = (short)HeadRun();
        channel[i].b = -1;
        channel[i].d = 0;
    }
}

void ChangeChannel(int nChannel, short nVal) {
    if (channel[nChannel].b < 0) {
        short tmp = ChannelList;
        ChannelList = (short)nChannel;
        channel[nChannel].b = tmp;
    }
    channel[nChannel].c = nVal;
    channel[nChannel].d |= 2;
}

void ReadyChannel(int nChannel) {
    if (channel[nChannel].b < 0) {
        short tmp = ChannelList;
        ChannelList = (short)nChannel;
        channel[nChannel].b = tmp;
    }
    channel[nChannel].d |= 1;
}

void ProcessChannels(void) {
    short v0;
    short v1;

    do {
        v0 = -1;
        v1 = -1;
        while (ChannelList >= 0) {
            short b = channel[ChannelList].b;
            short d = channel[ChannelList].d;

            if (d & 2) {
                channel[ChannelList].d ^= 2;
                SignalRun(channel[ChannelList].a, ChannelList | 0x10000);
            }
            if (d & 1) {
                channel[ChannelList].d ^= 1;
                SignalRun(channel[ChannelList].a, 0x30000);
            }
            if (channel[ChannelList].d) {
                if (v1 == -1) {
                    v1 = ChannelList;
                    v0 = ChannelList;
                } else {
                    short v5 = v0;
                    v0 = ChannelList;
                    channel[v5].b = ChannelList;
                }
            } else {
                channel[ChannelList].b = -1;
            }
            ChannelList = b;
        }
        ChannelList = v1;
    } while (v1 != -1);
}

int FindChannel(short ax) {
    int i;
    for (i = 0; i < 4096; i++) {
        if (channel[i].c == -1) {
            channel[i].c = ax;
            return i;
        }
    }
    return -1;
}

int AllocChannel(short a) {
    if (a) {
        int i;
        for (i = 0; i < 4096; i++) {
            if (channel[i].c == a) {
                return i;
            }
        }
    }
    return FindChannel(a);
}

void ExecObjects(void) {
    ProcessChannels();
    SignalRun(RunChain, 0x20000);
}

void RadialDamageEnemy(short nSprite, short nDamage, short nRadius) {
    if (!nRadius) {
        return;
    }
    (*(short *)(funclist + 39))++;
    if (nRadialSpr != -1) {
        return;
    }
    nRadialDamage = nDamage * 4;
    nDamageRadius = nRadius;
    nRadialSpr = nSprite;
    nRadialOwner = sprite[nSprite].owner;
    ExplodeSignalRun();
    nRadialSpr = -1;
    (*(short *)(funclist + 39))--;
}
