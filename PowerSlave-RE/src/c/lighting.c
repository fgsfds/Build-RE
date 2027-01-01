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
short nFlickerCount;
short nGlowCount;
#ifdef RELEASE_SEPT
short nFlowCount;
#endif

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

/* X and Y wrap at 32 bits. The engine reads them as signed when
 * panning and comparing wall offsets. */
typedef struct {
    short index;
    short mode;
    unsigned x;
    unsigned y;
    int xStep;
    int yStep;
    int xLimit;
    int yLimit;
} Flow;

int bDoFlicks = 0;
int bDoGlows = 0;
short bTorch = 0;
short nFirstFlash = -1;
short nLastFlash = -1;
short nFlashDepth = 2;

Glow sGlow[50];
short nNextFlash[MAX_FLASH];
Flash sFlash[MAX_FLASH];
Flicker sFlicker[100];
short nFreeFlash[MAX_FLASH];
Flow sFlowInfo[375];
unsigned int flickermask[25];
short nFlashes;
#ifndef RELEASE_SEPT
short nFlowCount;
#endif

extern int nLocalPlayer;
extern int flash;
extern char *palookup[];
extern char *origpalookup[];
extern short tilesizx[];
extern short tilesizy[];
extern short headspritesect[];
extern short nextspritesect[];

extern short sintable[];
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

void UndoFlashes(void) {
    Flash *flash;
    short current;
    short previous = -1;
    signed char *shade;
    short value;
    unsigned char code;
    short index;
    short kind;
    int fade;
    short old;

    if (!nFlashes)
        return;

    for (current = nFirstFlash; current >= 0; current = nNextFlash[current]) {
        flash = &sFlash[current];
        index = flash->index;
        code = flash->type & 0x3f;
        kind = code;
        fade = flash->type & 0x80;
        if (fade) {
            /* AddFlash is the only producer. It queues kinds 1 through 4. */
            switch (kind) {
            case 1:
                shade = &sector[index].floorshade;
                break;
            case 3:
                shade = &sector[index].ceilingshade;
                break;
            case 2:
                shade = &wall[index].shade;
                break;
            case 4:
                if ((int)(signed char)sprite[index].pal < 7)
                    goto release;
                shade = &sprite[index].shade;
                break;
            }
            value = *shade + 6;
            old = flash->shade;
            if (value < old) {
                *shade = value;
                previous = current;
                continue;
            }
        }

        switch (kind) {
        case 1:
            sector[index].floorpal -= 7;
            sector[index].floorshade = flash->shade;
            break;
        case 3:
            sector[index].ceilingpal -= 7;
            sector[index].ceilingshade = flash->shade;
            break;
        case 2:
            wall[index].pal -= 7;
            wall[index].shade = flash->shade;
            break;
        case 4:
            if ((int)(signed char)sprite[index].pal < 7)
                break;
            sprite[index].pal -= 7;
            sprite[index].shade = flash->shade;
            break;
        }

release:
        nFreeFlash[--nFlashes] = current;
        if ((int)previous != -1)
            nNextFlash[previous] = nNextFlash[current];
        if (current == nFirstFlash)
            nFirstFlash = nNextFlash[nFirstFlash];
        if (current == nLastFlash)
            nLastFlash = previous;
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
        signed char nShade;
        int startwall;
        int endwall;
        int nWall;

        nSector = sGlow[i].nSector;
        nShade = sGlow[i].step;
        sGlow[i].ticks++;

        if (sGlow[i].ticks >= sGlow[i].period) {
            sGlow[i].ticks = 0;
            sGlow[i].step = -sGlow[i].step;
        }

        sector[nSector].ceilingshade += nShade;
        sector[nSector].floorshade += nShade;

        startwall = sector[nSector].wallptr;
        endwall = startwall + sector[nSector].wallnum;
        for (nWall = endwall - 1; nWall >= startwall; nWall--) {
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
        unsigned int bit, rotated;
        short nSector;

        bit = sFlicker[i].mask & 1;
        rotated = (bit << 31) | (sFlicker[i].mask >> 1);
        nSector = sFlicker[i].nSector;
        sFlicker[i].mask = rotated;

        if ((rotated & 1) ^ bit) {
            signed char shade;
            int startwall;
            int endwall;
            int nWall;

            if (!bit) {
                shade = -sFlicker[i].amplitude;
            } else {
                shade = sFlicker[i].amplitude;
            }

            sector[nSector].ceilingshade += shade;
            sector[nSector].floorshade += shade;

            startwall = sector[nSector].wallptr;
            endwall = startwall + sector[nSector].wallnum;
            for (nWall = endwall - 1; nWall >= startwall; nWall--) {
                wall[nWall].shade += shade;
            }
        }
    }
}

void AddFlow(short source, short speed, short mode) {
    short direction, tile;
    Flow *flow;
    short index;
    int kind;

    if ((int)nFlowCount >= 375) {
        return;
    }

    flow = &sFlowInfo[nFlowCount++];

    kind = mode;
    if (kind < 2) {
        /* Both horizontal surfaces use the floor tile for wrapping. */
        index = sprite[source].sectnum;
        tile = sector[index].floorpicnum;
        direction = sprite[source].ang;
        flow->xLimit = ((unsigned)tilesizx[tile] << 14) - 1;
        flow->yLimit = ((unsigned)tilesizy[tile] << 14) - 1;
        flow->xStep = -sintable[(direction + 512) & 2047] * speed;
        flow->yStep = sintable[direction & 2047] * speed;
    } else {
        if (kind == 2)
            direction = 512;
        else
            direction = 1536;
        /* The September wall lookup uses an incoming SI here and
         * remains outside the verified function list. */
        index = source;
        tile = wall[index].picnum;
        flow->xLimit = ((unsigned)tilesizx[tile] * wall[index].xrepeat) << 8;
        flow->yLimit = ((unsigned)tilesizy[tile] * wall[index].yrepeat) << 8;
        flow->xStep = -sintable[(direction + 512) & 2047] * speed;
        flow->yStep = sintable[direction & 2047] * speed;
    }

    flow->x = flow->y = 0;
    flow->index = index;
    flow->mode = mode;
}

void DoFlows(void) {
    int i;
    Flow *flow = sFlowInfo;

    for (i = 0; i < nFlowCount; i++, flow++) {
        flow->x += flow->xStep;
        flow->y += flow->yStep;

        switch (flow->mode) {
            case 1: {
                sector[flow->index].ceilingxpanning = (unsigned char)((int)flow->x >> 14);
                sector[flow->index].ceilingypanning = (unsigned char)((int)flow->y >> 14);
                flow->x &= flow->xLimit;
                flow->y &= flow->yLimit;
                break;
            }
            case 0: {
                flow->x &= flow->xLimit;
                flow->y &= flow->yLimit;
                sector[flow->index].floorxpanning = (unsigned char)((int)flow->x >> 14);
                sector[flow->index].floorypanning = (unsigned char)((int)flow->y >> 14);
                break;
            }
            case 2: {
                wall[flow->index].xpanning = (unsigned char)((int)flow->x >> 14);
                wall[flow->index].ypanning = (unsigned char)((int)flow->y >> 14);
                if ((int)flow->x < 0) {
                    flow->x += flow->xLimit;
                }
                if ((int)flow->y < 0) {
                    flow->y += flow->yLimit;
                }
                break;
            }
            case 3: {
                wall[flow->index].xpanning = (unsigned char)((int)flow->x >> 14);
                wall[flow->index].ypanning = (unsigned char)((int)flow->y >> 14);
                if ((int)flow->x >= flow->xLimit) {
                    flow->x -= flow->xLimit;
                }
                if ((int)flow->y >= flow->yLimit) {
                    flow->y -= flow->yLimit;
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
