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
/* Lighting adapted from PCExhumed lighting.cpp (NBlood 6f382f3).
 * The DOS builds use a signed word for the torch state, and the smaller
 * September flash pool has a different order for the BSS counters. */
#include <string.h>
#include "build95.h"
#include "sound.h"

#ifdef RELEASE_SEPT
#define MAX_FLASH 500
#define TORCH_LABEL "Torch is "
#define TORCH_LIT "lit"
#define TORCH_OUT "out"
#else
#define MAX_FLASH 2000
#define TORCH_LABEL "TORCH IS "
#define TORCH_LIT "LIT"
#define TORCH_OUT "OUT"
#endif

typedef struct {
    unsigned char type;
    short index;
    signed char shade;
} Flash;

typedef struct {
    short step;
    short ticks;
    short nSector;
    short period;
} Glow;

typedef struct {
    short amplitude;
    short nSector;
    unsigned int mask;
} Flicker;

typedef struct {
    short field_0;
    short field_2;
    int field_4;
    int field_8;
    int field_C;
    int field_10;
    int field_14;
    int field_18;
} Flow;

int bDoFlicks = 0;
int bDoGlows = 0;
short bTorch = 0;
short nFirstFlash = -1;
short nLastFlash = -1;
short nFlashDepth = 2;

/* Keep the arrays and counters in one BSS contribution. Watcom puts
 * tentative scalar definitions in first-use order in this module. */
#pragma data_seg("_BSS", "BSS")
Glow sGlow[50];
short nNextFlash[MAX_FLASH];
Flash sFlash[MAX_FLASH];
Flicker sFlicker[100];
short nFreeFlash[MAX_FLASH];
Flow sFlowInfo[375];
unsigned int flickermask[25];
short nFlashes = 0;
#ifndef RELEASE_SEPT
short nFlowCount = 0;
#endif
short nFlickerCount = 0;
short nGlowCount = 0;
#ifdef RELEASE_SEPT
short nFlowCount = 0;
#endif
#pragma data_seg()

extern int nLocalPlayer;
extern int flash;
extern char *palookup[];
extern char *origpalookup[];
extern short tilesizx[];
extern short tilesizy[];
extern short headspritesect[];
extern short nextspritesect[];

extern int Cos(short ang);
extern int Sin(short ang);
extern int StatusMessage(int duration, const char *fmt, ...);
extern void __assert(int a, char *expr, char *file, int line);

short GrabFlash(void) {
    short nFlash;

    if ((int)nFlashes >= MAX_FLASH) {
        return -1;
    }

    nFlash = nFreeFlash[nFlashes++];
    nNextFlash[nFlash] = -1;

    if ((int)nLastFlash > -1) {
        nNextFlash[nLastFlash] = nFlash;
    } else {
        nFirstFlash = nFlash;
    }

    nLastFlash = nFlash;
    return nFlash;
}

void InitLights(void) {
    int i;
    nFlickerCount = 0;

    for (i = 0; i < 25; i++) {
        flickermask[i] = RandomSize(31) * 2U;
    }

    nGlowCount = 0;
    nFlowCount = 0;
    nFlashes = 0;
    bDoFlicks = 0;
    bDoGlows = 0;

    for (i = 0; i < MAX_FLASH; i++) {
        nFreeFlash[i] = i;
    }

    nFirstFlash = -1;
    nLastFlash = -1;
}

void AddFlash(short nSector, int x, int y, int z, int val) {
    int var_28 = 0;
    unsigned int var_1C = (unsigned int)val >> 8;
    unsigned int var_20;
    unsigned int var_18;
    int var_14;
    short startwall;
    short endwall;
    int i;

    if (var_1C >= (unsigned int)nFlashDepth) {
        return;
    }

    var_20 = val & 0x80;
    var_18 = val & 0x40;
    val = ((var_1C + 1) << 8) | (signed char)val;
    var_14 = 0;

    startwall = sector[nSector].wallptr;
    endwall = startwall + sector[nSector].wallnum;

    for (i = startwall; i < endwall; i++) {
        short wall2 = wall[i].point2;
        int xAverage = (wall[i].x + wall[wall2].x) / 2;
        int yAverage = (wall[i].y + wall[wall2].y) / 2;
        sectortype *pNextSector = 0;
        int ebx = -255;

        if (wall[i].nextsector > -1) {
            pNextSector = &sector[wall[i].nextsector];
        }

        if (!var_18) {
            int x2 = x - xAverage;
            int y2;
            if (x2 < 0) {
                x2 = -x2;
            }
            y2 = y - yAverage;
            if (y2 < 0) {
                y2 = -y2;
            }
            ebx = ((y2 + x2) >> 4) - 255;
        }

        if (ebx < 0) {
            var_14++;
            var_28 += ebx;

            if (wall[i].pal < 5) {
                if (!pNextSector || pNextSector->floorz < sector[nSector].floorz) {
                    short nFlash = GrabFlash();
                    int eax;
                    if (nFlash < 0) {
                        return;
                    }
                    sFlash[nFlash].type = (unsigned char)(var_20 | 2);
                    sFlash[nFlash].shade = wall[i].shade;
                    sFlash[nFlash].index = i;
                    wall[i].pal += 7;
                    ebx += wall[i].shade;
                    eax = ebx;
                    if (ebx < -127) {
                        eax = -127;
                    }
                    wall[i].shade = (signed char)eax;
                    if (!var_1C && !wall[i].overpicnum && pNextSector) {
                        AddFlash(wall[i].nextsector, x, y, z, val);
                    }
                }
            }
        }
    }

    if (var_14 && sector[nSector].floorpal < 4) {
        short nFlash = GrabFlash();
        int edx;
        int eax;
        short nSprite;

        if (nFlash < 0) {
            return;
        }

        sFlash[nFlash].type = (unsigned char)(var_20 | 1);
        sFlash[nFlash].index = nSector;
        sFlash[nFlash].shade = sector[nSector].floorshade;
        sector[nSector].floorpal += 7;
        edx = sector[nSector].floorshade + var_28;
        eax = edx;
        if (edx < -127) {
            eax = -127;
        }
        sector[nSector].floorshade = (signed char)eax;

        if (!(sector[nSector].ceilingstat & 1)) {
            if (sector[nSector].ceilingpal < 4) {
                short nFlash2 = GrabFlash();
                if (nFlash2 >= 0) {
                    sFlash[nFlash2].type = (unsigned char)(var_20 | 3);
                    sFlash[nFlash2].index = nSector;
                    sFlash[nFlash2].shade = sector[nSector].ceilingshade;
                    sector[nSector].ceilingpal += 7;
                    edx = sector[nSector].ceilingshade + var_28;
                    eax = edx;
                    if (edx < -127) {
                        eax = -127;
                    }
                    sector[nSector].ceilingshade = (signed char)eax;
                }
            }
        }

        for (nSprite = headspritesect[nSector]; nSprite >= 0; nSprite = nextspritesect[nSprite]) {
            if (sprite[nSprite].pal < 4) {
                short nFlash3 = GrabFlash();
                if (nFlash3 >= 0) {
                    sFlash[nFlash3].type = (unsigned char)(var_20 | 4);
                    sFlash[nFlash3].shade = sprite[nSprite].shade;
                    sFlash[nFlash3].index = nSprite;
                    sprite[nSprite].pal += 7;
                    eax = -255;
                    if (!var_18) {
                        int xDiff = x - sprite[nSprite].x;
                        int yDiff;
                        if (xDiff < 0) {
                            xDiff = -xDiff;
                        }
                        yDiff = y - sprite[nSprite].y;
                        if (yDiff < 0) {
                            yDiff = -yDiff;
                        }
                        eax = ((xDiff + yDiff) >> 4) - 255;
                    }
                    if (eax < 0) {
                        short shade = sprite[nSprite].shade + eax;
                        if (shade < -127) {
                            shade = -127;
                        }
                        sprite[nSprite].shade = (signed char)shade;
                    }
                }
            }
        }
    }
}

void AddGlow(short nSector, short nVal) {
    if ((int)nGlowCount >= 50) {
        return;
    }

    sGlow[nGlowCount].step = -1;
    sGlow[nGlowCount].ticks = 0;
    sGlow[nGlowCount].period = nVal;
    sGlow[nGlowCount].nSector = nSector;
    nGlowCount++;
}

void AddFlicker(short nSector, short nVal) {
    if ((int)nFlickerCount >= 100) {
        return;
    }

    sFlicker[nFlickerCount].amplitude = nVal;
    sFlicker[nFlickerCount].nSector = nSector;

    if ((int)nVal >= 25) {
        nVal = 24;
    }

    sFlicker[nFlickerCount].mask = flickermask[nVal];
    nFlickerCount++;
}

void DoGlows(void) {
    int i;
    bDoGlows++;
    if (bDoGlows < 3) {
        return;
    }
    bDoGlows = 0;

    for (i = 0; i < nGlowCount; i++) {
        short nSector;
        short nShade;
        int startwall;
        int endwall;
        int nWall;

        sGlow[i].ticks++;
        nSector = sGlow[i].nSector;
        nShade = sGlow[i].step;

        if (sGlow[i].ticks >= sGlow[i].period) {
            sGlow[i].ticks = 0;
            sGlow[i].step = -sGlow[i].step;
        }

        sector[nSector].ceilingshade += nShade;
        sector[nSector].floorshade += nShade;

        startwall = sector[nSector].wallptr;
        endwall = startwall + sector[nSector].wallnum - 1;
        for (nWall = startwall; nWall <= endwall; nWall++) {
            wall[nWall].shade += nShade;
        }
    }
}

void DoFlickers(void) {
    int i;
    bDoFlicks ^= 1;
    if (!bDoFlicks) {
        return;
    }

    for (i = 0; i < nFlickerCount; i++) {
        short nSector = sFlicker[i].nSector;
        unsigned int eax = sFlicker[i].mask & 1;
        unsigned int edx = (sFlicker[i].mask & 1) << 31;
        unsigned int ebp = sFlicker[i].mask >> 1;

        ebp |= edx;
        edx = ebp & 1;
        sFlicker[i].mask = ebp;

        if (edx ^ eax) {
            short shade;
            int startwall;
            int endwall;
            int nWall;

            if (eax) {
                shade = sFlicker[i].amplitude;
            } else {
                shade = -sFlicker[i].amplitude;
            }

            sector[nSector].ceilingshade += shade;
            sector[nSector].floorshade += shade;

            startwall = sector[nSector].wallptr;
            endwall = startwall + sector[nSector].wallnum - 1;
            for (nWall = endwall; nWall >= startwall; nWall--) {
                wall[nWall].shade += shade;
            }
        }
    }
}

void AddFlow(int nSprite, int nSpeed, int b) {
    short nFlow;
    short var_18;

    if (nFlowCount >= 375) {
        return;
    }

    nFlow = nFlowCount;
    nFlowCount++;

    if (b < 2) {
        short nPic;
        short nAngle;
        var_18 = sprite[nSprite].sectnum;
        nPic = sector[var_18].floorpicnum;
        nAngle = sprite[nSprite].ang;
        sFlowInfo[nFlow].field_14 = (tilesizx[nPic] << 14) - 1;
        sFlowInfo[nFlow].field_18 = (tilesizy[nPic] << 14) - 1;
        sFlowInfo[nFlow].field_C = -Cos(nAngle) * nSpeed;
        sFlowInfo[nFlow].field_10 = Sin(nAngle) * nSpeed;
    } else {
        short nAngle = (b == 2) ? 512 : 1536;
        short nPic;
        var_18 = (short)nSprite;
        nPic = wall[var_18].picnum;
        sFlowInfo[nFlow].field_14 = (tilesizx[nPic] * wall[var_18].xrepeat) << 8;
        sFlowInfo[nFlow].field_18 = (tilesizy[nPic] * wall[var_18].yrepeat) << 8;
        sFlowInfo[nFlow].field_C = -Cos(nAngle) * nSpeed;
        sFlowInfo[nFlow].field_10 = Sin(nAngle) * nSpeed;
    }

    sFlowInfo[nFlow].field_8 = 0;
    sFlowInfo[nFlow].field_4 = 0;
    sFlowInfo[nFlow].field_0 = var_18;
    sFlowInfo[nFlow].field_2 = (short)b;
}

void DoFlows(void) {
    int i;
    for (i = 0; i < nFlowCount; i++) {
        sFlowInfo[i].field_4 += sFlowInfo[i].field_C;
        sFlowInfo[i].field_8 += sFlowInfo[i].field_10;

        switch (sFlowInfo[i].field_2) {
            case 0: {
                short nSector = sFlowInfo[i].field_0;
                sFlowInfo[i].field_4 &= sFlowInfo[i].field_14;
                sFlowInfo[i].field_8 &= sFlowInfo[i].field_18;
                sector[nSector].floorxpanning = (unsigned char)(sFlowInfo[i].field_4 >> 14);
                sector[nSector].floorypanning = (unsigned char)(sFlowInfo[i].field_8 >> 14);
                break;
            }
            case 1: {
                short nSector = sFlowInfo[i].field_0;
                sector[nSector].ceilingxpanning = (unsigned char)(sFlowInfo[i].field_4 >> 14);
                sector[nSector].ceilingypanning = (unsigned char)(sFlowInfo[i].field_8 >> 14);
                sFlowInfo[i].field_4 &= sFlowInfo[i].field_14;
                sFlowInfo[i].field_8 &= sFlowInfo[i].field_18;
                break;
            }
            case 2: {
                short nWall = sFlowInfo[i].field_0;
                wall[nWall].xpanning = (unsigned char)(sFlowInfo[i].field_4 >> 14);
                wall[nWall].ypanning = (unsigned char)(sFlowInfo[i].field_8 >> 14);
                if (sFlowInfo[i].field_4 < 0) {
                    sFlowInfo[i].field_4 += sFlowInfo[i].field_14;
                }
                if (sFlowInfo[i].field_8 < 0) {
                    sFlowInfo[i].field_8 += sFlowInfo[i].field_18;
                }
                break;
            }
            case 3: {
                short nWall = sFlowInfo[i].field_0;
                wall[nWall].xpanning = (unsigned char)(sFlowInfo[i].field_4 >> 14);
                wall[nWall].ypanning = (unsigned char)(sFlowInfo[i].field_8 >> 14);
                if (sFlowInfo[i].field_4 >= sFlowInfo[i].field_14) {
                    sFlowInfo[i].field_4 -= sFlowInfo[i].field_14;
                }
                if (sFlowInfo[i].field_8 >= sFlowInfo[i].field_18) {
                    sFlowInfo[i].field_8 -= sFlowInfo[i].field_18;
                }
                break;
            }
        }
    }
}

void DoLights(void) {
    DoFlickers();
    DoGlows();
    DoFlows();
}

void SetTorch(short nPlayer, short bTorchOnOff) {
    char buf[52];
    char *pTemp;

    if (bTorchOnOff == bTorch) {
        return;
    }

    if (nPlayer != nLocalPlayer) {
        return;
    }

    pTemp = palookup[2];
    palookup[2] = palookup[3];
    palookup[3] = pTemp;

    pTemp = origpalookup[2];
    origpalookup[2] = origpalookup[3];
    origpalookup[3] = pTemp;

    pTemp = origpalookup[9];
    origpalookup[9] = origpalookup[10];
    origpalookup[10] = pTemp;

    pTemp = palookup[9];
    palookup[9] = palookup[10];
    palookup[10] = pTemp;

    if ((int)bTorchOnOff == 2) {
        bTorch = !bTorch;
    } else {
        bTorch = bTorchOnOff;
    }

    if (bTorch) {
        PlayLocalSound(12, 0);
    }

    strcpy(buf, TORCH_LABEL);
    strcat(buf, bTorch ? TORCH_LIT : TORCH_OUT);

    StatusMessage(150, buf);
}

void BuildFlash(short nPlayer, short nSector, short nVal) {
    if (nPlayer == nLocalPlayer) {
        /* Both stores are present, with a full-width negation. */
        flash = nVal;
        flash = -flash;
    }
}
