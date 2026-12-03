#include <stdarg.h>
#include "build95.h"

typedef struct {
    short field_0;
    short nPause;
    short nChannel;
    short nLink;
    short field_8;
    short nSector;
    short field_C;
    short nWall;
    short field_10;
    unsigned short field_12;
    short field_14;
    char pad[10];
} Switch;

typedef struct {
    short a;
    short b;
    short c;
    short d;
} RunChannel;

extern short LinkCount;
extern short SwitchCount;
extern signed char LinkMap[][8];
extern Switch SwitchData[];
extern RunChannel channel[];

extern void *memset(void *dst, int c, unsigned int n);
extern void ChangeChannel(short nChannel, short nVal);

void InitLink(void) {
    LinkCount = 1024;
}

int BuildLink(short nCount, ...) {
    va_list list;
    short nLink = -1;
    short i;

    if (LinkCount <= 0) {
        return -1;
    }

    va_start(list, nCount);
    LinkCount--;
    nLink = LinkCount;

    for (i = 0; i < 8; i++) {
        signed char val;
        if (i >= nCount) {
            val = -1;
        } else {
            val = (signed char)va_arg(list, int);
        }
        LinkMap[nLink][i] = val;
    }
    va_end(list);
    return nLink;
}

void InitSwitch(void) {
    SwitchCount = 1024;
    memset(SwitchData, 0, 32768);
}

int BuildSwReady(short nChannel, short nLink) {
    short cnt = SwitchCount;
    if (cnt <= 0 || nLink < 0) {
        bail2dos("Too many switch readys!\n");
        return -1;
    }

    SwitchCount = cnt - 1;
    SwitchData[SwitchCount].nChannel = nChannel;
    SwitchData[SwitchCount].nLink = nLink;
    return SwitchCount | 0x10000;
}

void FuncSwReady(int a, int b, short nRun) {
    short nSwitch = RunData[nRun].nVal;
    short nChannel;
    short nLink;
    int nMessage;

    if (nSwitch < 0 || nSwitch >= 1024) {
        __assert(0, "nSwitch >= 0 && nSwitch < MAXSWITCHES", "switch.c", 108);
    }

    nChannel = SwitchData[nSwitch].nChannel;
    nLink = SwitchData[nSwitch].nLink;
    nMessage = a & 0x7f0000;

    switch (nMessage) {
        case 0x10000:
            return;
        case 0x30000: {
            signed char nVal = LinkMap[nLink][channel[nChannel].c];
            if (nVal >= 0) {
                ChangeChannel(nChannel, nVal);
            }
            break;
        }
        default:
            return;
    }
}

int BuildSwPause(short nChannel, short nLink, short nPause) {
    short i;
    for (i = 1023; i >= SwitchCount; i--) {
        if (SwitchData[i].nChannel == nChannel && SwitchData[i].nPause != 0) {
            return i | 0x20000;
        }
    }

    if (SwitchCount <= 0 || nLink < 0) {
        bail2dos("Too many switches!\n");
        return -1;
    }

    SwitchCount--;
    SwitchData[SwitchCount].nChannel = nChannel;
    SwitchData[SwitchCount].nLink = nLink;
    SwitchData[SwitchCount].nPause = nPause;
    SwitchData[SwitchCount].field_8 = -1;
    return SwitchCount | 0x20000;
}

int BuildSwStepOn(short nChannel, short nLink, short nSector) {
    if (SwitchCount <= 0 || nLink < 0 || nSector < 0) {
        bail2dos("Too many switches!\n");
    }

    SwitchCount--;
    SwitchData[SwitchCount].nChannel = nChannel;
    SwitchData[SwitchCount].nLink = nLink;
    SwitchData[SwitchCount].nSector = nSector;
    SwitchData[SwitchCount].field_C = -1;
    return SwitchCount | 0x30000;
}

int BuildSwNotOnPause(short nChannel, short nLink, short nSector, short nPause) {
    if (SwitchCount <= 0 || nLink < 0 || nSector < 0) {
        bail2dos("Too many switches!\n");
    }

    SwitchCount--;
    SwitchData[SwitchCount].nChannel = nChannel;
    SwitchData[SwitchCount].nLink = nLink;
    SwitchData[SwitchCount].nPause = nPause;
    SwitchData[SwitchCount].nSector = nSector;
    SwitchData[SwitchCount].field_8 = -1;
    SwitchData[SwitchCount].field_C = -1;
    return SwitchCount | 0x40000;
}

int BuildSwPressSector(short nChannel, short nLink, short nSector, unsigned short keyMask) {
    if (SwitchCount <= 0 || nLink < 0 || nSector < 0) {
        bail2dos("Too many switches!\n");
    }

    SwitchCount--;
    SwitchData[SwitchCount].nChannel = nChannel;
    SwitchData[SwitchCount].nLink = nLink;
    SwitchData[SwitchCount].nSector = nSector;
    SwitchData[SwitchCount].field_12 = keyMask;
    SwitchData[SwitchCount].field_C = -1;
    return SwitchCount | 0x50000;
}
