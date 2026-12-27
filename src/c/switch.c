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

/* Switch behavior adapted from PCExhumed switch.cpp (NBlood 6f382f3).
 * See licenses/GPL-2.0.txt. */
#include <stdarg.h>
#include "build95.h"
#include "player.h"
#include "channel.h"
#include "status.h"

typedef struct {
    short ticks;
    short nPause;
    short nChannel;
    short nLink;
    short timerRun;
    short nSector;
    short sectorRun;
    short nWall;
    short wallRun;
    unsigned short keyMask;
    short field_14;
    char reserved[10];
} Switch;

typedef char SwitchSize[sizeof(Switch) == 32 ? 1 : -1];

/* Both pools allocate backwards. Each link maps eight channel states. */
short LinkCount = -1;
short SwitchCount = -1;
Switch SwitchData[1024];
signed char LinkMap[1024][8];

extern void *memset(void *dst, int c, unsigned int n);

void InitLink(void) {
    LinkCount = 1024;
}

int BuildLink(int nCount, ...) {
    va_list list;
    short nLink = -1;
    short i;
    signed char val;

    /* Read the promoted arguments and keep the low byte of each state. */
    if (LinkCount > 0) {
        nLink = --LinkCount;
        va_start(list, nCount);
        for (i = 0; (int)i < 8; i++) {
            val = i < (short)nCount ? (signed char)va_arg(list, int) : -1;
            LinkMap[nLink][i] = val;
        }
        va_end(list);
    }
    return nLink;
}

void InitSwitch(void) {
    SwitchCount = 1024;
#ifndef RELEASE_SEPT
    memset(SwitchData, 0, sizeof(SwitchData));
#endif
}

int BuildSwReady(short nChannel, short nLink) {
    if (SwitchCount > 0 && nLink >= 0) {
        short sw = --SwitchCount;
        SwitchData[sw].nChannel = nChannel;
        SwitchData[sw].nLink = nLink;
        return sw | 0x10000;
    }
#ifndef RELEASE_SEPT
    bail2dos("Too many switch readys!\n");
#endif
    return -1;
}

#ifdef RELEASE_SEPT
#define SW_LINE(early, retail) (early)
#else
#define SW_LINE(early, retail) (retail)
#endif

void FuncSwReady(int a, int b, short nRun) {
    short sw = RunData[nRun].nVal;
    short nChannel;
    short nLink;

    if (sw < 0 || (int)sw >= 1024) {
        __assert(0, "sw>=0 && sw<MAXSWITCH", "switch.c", SW_LINE(104, 108));
    }

    nChannel = SwitchData[sw].nChannel;
    nLink = SwitchData[sw].nLink;
    switch (a & 0x7f0000) {
        case 0x10000:
            return;
        case 0x30000: {
            if (LinkMap[nLink][channel[nChannel].value] >= 0) {
                ChangeChannel(nChannel, LinkMap[nLink][channel[nChannel].value]);
            }
            break;
        }
        default:
            return;
    }
}

int BuildSwPause(short nChannel, short nLink, short nPause) {
#ifndef RELEASE_SEPT
    short i;
    /* Retail reuses a timed switch already attached to this channel. */
    for (i = 1023; i >= SwitchCount; i--) {
        if (SwitchData[i].nChannel == nChannel && SwitchData[i].nPause != 0) {
            return i | 0x20000;
        }
    }
#endif
    if (SwitchCount > 0 && nLink >= 0) {
        short sw = --SwitchCount;
        SwitchData[sw].nChannel = nChannel;
        SwitchData[sw].nLink = nLink;
        SwitchData[sw].nPause = nPause;
        SwitchData[sw].timerRun = -1;
        return sw | 0x20000;
    }
#ifndef RELEASE_SEPT
    bail2dos("Too many switches!\n");
#endif
    return -1;
}

void FuncSwPause(int a, int b, short nRun) {
    short sw = RunData[nRun].nVal;
    /* Local order affects register allocation in both builds. */
#ifdef RELEASE_SEPT
    short nChannel, nLink;
#else
    short nLink, nChannel;
#endif
    int message;

    if (sw < 0 || (int)sw >= 1024) {
        __assert(0, "sw>=0 && sw<MAXSWITCH", "switch.c", SW_LINE(157, 172));
    }
    message = a & 0x7f0000;
    nChannel = SwitchData[sw].nChannel;
    nLink = SwitchData[sw].nLink;

    switch (message) {
        default:
            return;
        case 0x10000:
            if (SwitchData[sw].timerRun >= 0) {
                SubRunRec(SwitchData[sw].timerRun);
                SwitchData[sw].timerRun = -1;
            }
            return;
        case 0x30000:
            if (LinkMap[nLink][channel[nChannel].value] < 0 || SwitchData[sw].timerRun >= 0) {
                return;
            }
            SwitchData[sw].timerRun = AddRunRec(NewRun, RunData[nRun].value);
            SwitchData[sw].ticks = SwitchData[sw].nPause > 0 ? SwitchData[sw].nPause : 100;
            return;
        case 0x20000:
            SwitchData[sw].ticks--;
            if (SwitchData[sw].ticks <= 0) {
#ifndef RELEASE_SEPT
                SubRunRec(SwitchData[sw].timerRun);
                SwitchData[sw].timerRun = -1;
#endif
                ChangeChannel(nChannel, LinkMap[nLink][channel[nChannel].value]);
            }
            return;
    }
}

int BuildSwStepOn(short nChannel, short nLink, short nSector) {
    if (SwitchCount > 0 && nLink >= 0 && nSector >= 0) {
        short sw = --SwitchCount;
        SwitchData[sw].nChannel = nChannel;
        SwitchData[sw].nLink = nLink;
        SwitchData[sw].nSector = nSector;
        SwitchData[sw].sectorRun = -1;
        return sw | 0x30000;
    }
#ifndef RELEASE_SEPT
    bail2dos("Too many switches!\n");
#endif
    return -1;
}

extern short nSwitchSound;
extern unsigned short StaticSound[];
extern short PlayFXAtXYZ(int sound, long x, long y, long z, int sect);

void FuncSwStepOn(int a, int b, short nRun) {
    short sw;
    short nChannel, nLink, nSector;
    short val, nWall;
    int message;

    sw = RunData[nRun].nVal;
    if (sw < 0 || (int)sw >= 1024) {
        __assert(0, "sw>=0 && sw<MAXSWITCH", "switch.c", SW_LINE(235, 254));
    }
    nChannel = SwitchData[sw].nChannel;
    nLink = SwitchData[sw].nLink;
    nSector = SwitchData[sw].nSector;
    val = LinkMap[nLink][channel[nChannel].value];
    message = a & 0x7f0000;

    switch (message) {
        default:
            return;
        case 0x10000:
            if (SwitchData[sw].sectorRun >= 0) {
                SubRunRec(SwitchData[sw].sectorRun);
                SwitchData[sw].sectorRun = -1;
            }
            if (val >= 0) {
                SwitchData[sw].sectorRun = AddRunRec(sector[nSector].lotag - 1, RunData[nRun].value);
            }
            return;
        case 0x50000:
            if (channel[nChannel].value != val) {
                nWall = sector[nSector].wallptr;
                PlayFXAtXYZ(StaticSound[nSwitchSound], wall[nWall].x, wall[nWall].y,
                            sector[nSector].floorz, nSector);
                ChangeChannel(nChannel, LinkMap[nLink][channel[nChannel].value]);
            }
            return;
    }
}

int BuildSwNotOnPause(short nChannel, short nLink, short nSector, short nPause) {
    if (SwitchCount > 0 && nLink >= 0 && nSector >= 0) {
        short sw = --SwitchCount;
        SwitchData[sw].nChannel = nChannel;
        SwitchData[sw].nLink = nLink;
        SwitchData[sw].nPause = nPause;
        SwitchData[sw].nSector = nSector;
        SwitchData[sw].timerRun = -1;
        SwitchData[sw].sectorRun = -1;
        return sw | 0x40000;
    }
#ifndef RELEASE_SEPT
    bail2dos("Too many switches!\n");
#endif
    return -1;
}

void FuncSwNotOnPause(int a, int b, short nRun) {
    short sw = RunData[nRun].nVal;
    short nChannel, nLink;
    int message;

    if (sw < 0 || (int)sw >= 1024) {
        __assert(0, "sw>=0 && sw<MAXSWITCH", "switch.c", SW_LINE(307, 327));
    }
    message = a & 0x7f0000;
    nChannel = SwitchData[sw].nChannel;
    nLink = SwitchData[sw].nLink;

    switch (message) {
        default:
            return;
        case 0x10000:
            if (SwitchData[sw].sectorRun >= 0) {
                SubRunRec(SwitchData[sw].sectorRun);
                SwitchData[sw].sectorRun = -1;
            }
            if (SwitchData[sw].timerRun >= 0) {
                SubRunRec(SwitchData[sw].timerRun);
                SwitchData[sw].timerRun = -1;
            }
            return;
        case 0x30000:
            if (LinkMap[nLink][channel[nChannel].value] >= 0 && SwitchData[sw].timerRun < 0) {
                SwitchData[sw].timerRun = AddRunRec(NewRun, RunData[nRun].value);
                SwitchData[sw].ticks = SwitchData[sw].nPause;
                SwitchData[sw].sectorRun = AddRunRec(sector[SwitchData[sw].nSector].lotag - 1,
                                                     RunData[nRun].value);
            }
            return;
        case 0x20000:
            SwitchData[sw].ticks -= 4;
            if (SwitchData[sw].ticks <= 0) {
                ChangeChannel(nChannel, LinkMap[nLink][channel[nChannel].value]);
            }
            return;
        case 0x50000:
            SwitchData[sw].ticks = SwitchData[sw].nPause;
            return;
    }
}

int BuildSwPressSector(short nChannel, short nLink, short nSector, unsigned short keyMask) {
    if (SwitchCount > 0 && nLink >= 0 && nSector >= 0) {
        short sw = --SwitchCount;
        SwitchData[sw].nChannel = nChannel;
        SwitchData[sw].nLink = nLink;
        SwitchData[sw].nSector = nSector;
        SwitchData[sw].keyMask = keyMask;
        SwitchData[sw].sectorRun = -1;
        return sw | 0x50000;
    }
#ifndef RELEASE_SEPT
    bail2dos("Too many switches!\n");
#endif
    return -1;
}

void FuncSwPressSector(int a, int b, short nRun) {
    short sw = RunData[nRun].nVal;
    short nLink, nChannel;
    int message;
    short spr;
    unsigned short mask;

    if (sw < 0 || (int)sw >= 1024) {
        __assert(0, "sw>=0 && sw<MAXSWITCH", "switch.c", SW_LINE(405, 426));
    }
    message = a & 0x7f0000;
    nChannel = SwitchData[sw].nChannel;
    nLink = SwitchData[sw].nLink;

    switch (message) {
        default:
            return;
        case 0x10000:
            if (SwitchData[sw].sectorRun >= 0) {
                SubRunRec(SwitchData[sw].sectorRun);
                SwitchData[sw].sectorRun = -1;
            }
            if (LinkMap[nLink][channel[nChannel].value] >= 0) {
                SwitchData[sw].sectorRun = AddRunRec(sector[SwitchData[sw].nSector].lotag - 1,
                                                     RunData[nRun].value);
            }
            return;
        case 0x40000: {
            short player = a & 0xffff;
            mask = SwitchData[sw].keyMask;
            if ((unsigned short)(PlayerList[player].keys & mask) == mask) {
                ChangeChannel(nChannel, LinkMap[nLink][channel[nChannel].value]);
            } else if (mask) {
                spr = PlayerList[player].nSprite;
                PlayFXAtXYZ(StaticSound[nSwitchSound], sprite[spr].x, sprite[spr].y, 0,
                            sprite[spr].sectnum);
#ifdef RELEASE_SEPT
                StatusMessage(300, "You do not have the key for this door");
#else
                StatusMessage(300, "YOU NEED THE KEY FOR THIS DOOR");
#endif
            }
            return;
        }
    }
}

int BuildSwPressWall(short nChannel, short nLink, short nWall) {
    if (SwitchCount > 0 && nLink >= 0 && nWall >= 0) {
        short sw = --SwitchCount;
        SwitchData[sw].nChannel = nChannel;
        SwitchData[sw].nLink = nLink;
        SwitchData[sw].nWall = nWall;
        SwitchData[sw].wallRun = -1;
        SwitchData[sw].field_14 = 0;
        return sw | 0x60000;
    }
#ifndef RELEASE_SEPT
    bail2dos("Too many switches!\n");
#endif
    return -1;
}

void FuncSwPressWall(int a, int b, short nRun) {
    short sw = RunData[nRun].nVal;
    short nChannel, nLink;
    int message;
    short nWall;

    if (sw < 0 || (int)sw >= 1024) {
        __assert(0, "sw>=0 && sw<MAXSWITCH", "switch.c", SW_LINE(478, 500));
    }
    message = a & 0x7f0000;
    nChannel = SwitchData[sw].nChannel;
    nLink = SwitchData[sw].nLink;

    switch (message) {
        default:
            return;
        case 0x30000:
            if (SwitchData[sw].wallRun >= 0) {
                SubRunRec(SwitchData[sw].wallRun);
                SwitchData[sw].wallRun = -1;
            }
            if (LinkMap[nLink][channel[nChannel].value] >= 0) {
                SwitchData[sw].wallRun = AddRunRec(wall[SwitchData[sw].nWall].lotag - 1,
                                                   RunData[nRun].value);
            }
            return;
        case 0x40000: {
            int sect;
            short val = LinkMap[nLink][channel[nChannel].value];
            ChangeChannel(nChannel, val);
            if (val < 0 || LinkMap[nLink][val] < 0) {
                SubRunRec(SwitchData[sw].wallRun);
                SwitchData[sw].wallRun = -1;
            }
            nWall = SwitchData[sw].nWall;
            sect = SwitchData[sw].nSector;
            PlayFXAtXYZ(StaticSound[nSwitchSound], wall[nWall].x, wall[nWall].y, 0, sect);
            return;
        }
    }
}
