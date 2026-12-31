#include "build95.h"
#include "actors.h"
#include "buildaux.h"

extern long cansee(long x1, long y1, long z1, short sect1,
                   long x2, long y2, long z2, short sect2);

#if defined(__WATCOMC__) && !defined(RELEASE_SEPT)
/* Retail keeps the incoming Z in EDI until the map sprite takes over.
 * This register declaration emits no code and changes no registers. */
extern long incomingZ(long);
#pragma aux incomingZ = "" parm nomemory [edi] value [edi] modify exact nomemory [];
#endif

void InitMummy(void) {
    MummyCount = 0;
}

int BuildMummy(short spr, long x, long y, long z, short sect, short angle) {
    short enemy;
    int run;

    /* A full pool leaves the count unchanged. */
    if ((int)MummyCount >= MAX_MUMMIES)
        return -1;
    enemy = MummyCount++;
    if (spr != -1) {
#if defined(__WATCOMC__) && !defined(RELEASE_SEPT)
        (void)incomingZ(z);
#endif
        x = sprite[spr].x;
        y = sprite[spr].y;
        z = sprite[spr].z;
        angle = sprite[spr].ang;
        changespritestat(spr, 102);
    } else {
        spr = insertsprite(sect, 102);
    }
    if (!(spr >= 0 && (int)spr < 4096))
        __assert(0, "spr>=0 && spr<MAXSPRITES", "mummy.c", 91);

    sprite[spr].x = x;
    sprite[spr].y = y;
    sprite[spr].z = z;
    sprite[spr].cstat = 0x101;
    sprite[spr].shade = -12;
    sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
    sprite[spr].clipdist = 32;
    sprite[spr].xrepeat = 42;
    sprite[spr].yrepeat = 42;
    sprite[spr].xoffset = 0;
    sprite[spr].yoffset = 0;
    sprite[spr].picnum = 1;
    sprite[spr].ang = angle;
    sprite[spr].xvel = 0;
    sprite[spr].yvel = 0;
    sprite[spr].zvel = 0;
    sprite[spr].lotag = HeadRun() + 1;
    sprite[spr].hitag = 0;
    sprite[spr].extra = -1;
    GrabTimeSlot(3);

    MummyList[enemy].action = 0;
    MummyList[enemy].health = 640;
    MummyList[enemy].frame = 0;
    MummyList[enemy].nSprite = spr;
    MummyList[enemy].target = -1;
    MummyList[enemy].phase = enemy;
    MummyList[enemy].timer = 0;

    run = enemy | 0xe0000;
    sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
    MummyList[enemy].nRunRec = AddRunRec(NewRun, run);
    nCreaturesLeft++;
    return run;
}

void CheckMummyRevive(short enemy) {
    spritetype *caster;
    short spr;
    spritetype *corpse;
    ActorRec *actor;
    int i, dx, dy;

    spr = MummyList[enemy].nSprite;
    caster = &sprite[spr];
    for (i = 0, actor = MummyList; i < MummyCount; i++, actor++) {
        if ((int)enemy == i)
            continue;
        corpse = &sprite[actor->nSprite];
        if ((int)corpse->statnum != 102 || (int)actor->action != 5)
            continue;
        /* Truncate the two distances to 256-unit steps independently. */
        dx = klabs((int)((unsigned long)corpse->x - caster->x)) >> 8;
        dy = klabs((int)((unsigned long)corpse->y - caster->y)) >> 8;
        if (dx > 20 || dy > 20)
            continue;
        if ((short)cansee(caster->x, caster->y, (long)((unsigned long)caster->z - 8192),
                          caster->sectnum, corpse->x, corpse->y,
                          (long)((unsigned long)corpse->z - 8192), corpse->sectnum)) {
            corpse->cstat = 0;
            MummyList[i].action = 6;
            MummyList[i].frame = 0;
        }
    }
}
