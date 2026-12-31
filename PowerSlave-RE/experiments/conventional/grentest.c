/* Exercise the complete grenade object against an in-memory DOS scene. */
#include "grenade.h"
#include "build95.h"
#include "player.h"
#include "anims.h"
#include "sound.h"
#include "sequence.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

enum { PLAYER = GRENADE_PLAYERS - 1, OWNER = 1 };
sectortype sector[4];
spritetype sprite[52];
Player PlayerList[GRENADE_PLAYERS];
RunRec RunData[25600];
GrenadeRec GrenadeList[MAX_GRENADES];
int nGrenadeCount, nGrenadesFree;
short GrenadeFree[MAX_GRENADES], nGrenadePlayer[MAX_GRENADES], nPlayerGrenade[GRENADE_PLAYERS];
short nPlayerViewSect[GRENADE_PLAYERS], nPlayerDouble[GRENADE_PLAYERS];
int totalvel[GRENADE_PLAYERS], totalmoves;
short sintable[2048], BulletInfo[96], SectFlag[4], SectDamage[4], nRadialSpr;
short SeqOffsets[64], SeqSize[128], NewRun = 531;
unsigned short StaticSound[8];

static short slot, id, expectedSeq, expectedSize;
static int step, collision, moves, sounds, ticks, plots, switches, radiusDamage;
static int trace, held, expectedDamage, expectedHealth, expectedClip, newAngle;
static long expectedX, expectedY, expectedZ;

void __assert(int expr, const char *text, const char *file, int line) {
    puts(text);
    exit(2);
}

void DebugOut(const char *fmt, ...) {
    puts(fmt);
    exit(3);
}

int insertsprite(short sect, short stat) {
    CHECK(!step && sect == 1 && stat == 201 && nGrenadesFree == slot);
    sprite[id].sectnum = sect;
    sprite[id].statnum = stat;
    step = 1;
    return id;
}

short HeadRun(void) {
    CHECK(step == 1);
    step = 2;
    return 200 + slot;
}

short GrabTimeSlot(short value) {
    CHECK(step == 2 && value == 3);
    step = 3;
    return 7;
}

short AddRunRec(short head, int value) {
    CHECK(value == (0xf0000 | slot));
    if (step == 3) {
        CHECK(head == 200 + slot);
        step = 4;
        return 300 + slot;
    }
    CHECK(step == 4 && head == NewRun);
    RunData[400 + slot].value = value;
    step = 5;
    return 400 + slot;
}

#ifdef RELEASE_SEPT
void DoSubRunRec(int handle) {
#else
void DoSubRunRec(short handle) {
#endif
    if (step == 5) {
        CHECK(handle == 300 + slot);
        if (trace) CHECK(trace == 4 && nGrenadePlayer[slot] == -1);
        step = 6;
    } else {
        CHECK(step == 7 && handle == 200 + slot);
        step = 8;
    }
}

void SubRunRec(short handle) {
    CHECK(step == 6 && handle == 400 + slot);
    step = 7;
}

void mydeletesprite(short spr) {
    CHECK(step == 8 && spr == id && nGrenadesFree == slot);
    step = 9;
}

static void selectSlot(short index) {
    slot = index;
    id = 2 + slot;
}

static void build(short index) {
    spritetype *s;
    GrenadeRec *g;
    selectSlot(index);
    s = &sprite[id];
    g = &GrenadeList[slot];
    step = trace = moves = sounds = ticks = plots = switches = collision = 0;
    newAngle = 2047;
    sprite[OWNER].ang = 2047;
    sprite[OWNER].clipdist = 20;
    nPlayerViewSect[PLAYER] = 1;
    nPlayerGrenade[PLAYER] = -1;
    s->xoffset = s->yoffset = s->pal = 9;
    s->xvel = s->yvel = s->zvel = s->hitag = s->extra = 9;
    g->frame = g->sequence = g->exploding = 8;
    g->x = g->y = g->reserved = 12345;

    CHECK(BuildGrenade(PLAYER) == id && step == 5);
    CHECK(s->x == -12000 && s->y == 195555 && s->z == -340);
    CHECK(s->owner == OWNER && s->ang == 2047 && s->shade == -64);
    CHECK(s->cstat == (short)0x8000 && s->clipdist == 30 && s->picnum == 1);
    CHECK(s->xrepeat == 20 && s->yrepeat == 20 && !s->xoffset && !s->yoffset && !s->pal);
    CHECK(!s->xvel && !s->yvel && !s->zvel && s->extra == -1);
    CHECK(s->lotag == 201 + slot && !s->hitag);
    CHECK(g->spriteRun == 300 + slot && g->tickRun == 400 + slot);
    CHECK(!g->frame && !g->exploding && !g->sequence && g->nSprite == id);
    CHECK(g->fuse == 90 && g->frameStep == 16 && g->speed == -1);
    CHECK(g->x == 12345 && g->y == 12345 && g->reserved == 12345);
    CHECK(nGrenadePlayer[slot] == PLAYER && nPlayerGrenade[PLAYER] == slot);
}

void mychangespritesect(short spr, short sect) {
    CHECK(step == 5 && spr == id && sect == nPlayerViewSect[PLAYER]);
    sprite[spr].sectnum = sect;
    sprite[OWNER].ang = newAngle;
}

int movesprite(short spr, int dx, int dy, int dz, int ceiling, int floor, int mask) {
    CHECK(spr == id && dz == -34567 && !ceiling && !floor && mask == 1);
    CHECK(dx == 1024 * expectedClip * 8 && dy == -513 * expectedClip * 8);
    CHECK(!moves);
    ++moves;
    return collision;
}

short GetWallNormal(short wallIndex) {
    CHECK(moves == 1 && wallIndex == 53);
    return 1024;
}

short D3PlayFX(int sound, int spr) {
    CHECK(sound == 500 && spr == id && collision && !sounds);
    CHECK(GrenadeList[slot].speed == 80);
    CHECK(GrenadeList[slot].x == -65 * 80 && GrenadeList[slot].y == 16 * 80);
    ++sounds;
    return 0;
}

static void drop(int pitch) {
    CHECK(ThrowGrenade(PLAYER, 91, 53, 0, pitch) == id);
    CHECK(!moves && !sounds && !GrenadeList[slot].speed);
    CHECK(!GrenadeList[slot].x && !GrenadeList[slot].y && sprite[id].zvel == 349);
    CHECK(sprite[id].z == 3500 && nPlayerGrenade[PLAYER] == -1);
}

static void testPool(void) {
    int i;
    nGrenadeCount = 120;
    InitGrenades();
    CHECK(!nGrenadeCount && nGrenadesFree == 50);
    for (i = 49; i >= 0; --i) {
        build(i);
        drop(i ? -10000 : -3001);
    }
    CHECK(BuildGrenade(PLAYER) == -1 && !nGrenadesFree);
    CHECK(ThrowGrenade(PLAYER, 0, 0, 0, -10000) == -1);
    for (i = 0; i < 50; ++i) {
        selectSlot(i);
        step = 5;
        DestroyGrenade(slot);
        CHECK(step == 9 && nGrenadesFree == i + 1 && GrenadeFree[i] == i);
    }
}

static void toss(int bounce) {
    GrenadeRec *g = &GrenadeList[49];
    build(49);
    g->fuse = 82;
    totalvel[PLAYER] = 3;
    nPlayerViewSect[PLAYER] = 2;
    sprite[id].cstat |= 7;
    if (bounce) {
        /* A negative initial angle is sampled again after the sector change. */
        sprite[OWNER].ang = -1;
        collision = 0x8000 | 53;
        expectedClip = -3;
        sprite[OWNER].clipdist = (unsigned char)expectedClip;
    } else {
        newAngle = 103;
        expectedClip = 20;
    }
    CHECK(ThrowGrenade(PLAYER, 0, 0, -34567, bounce ? -3000 : 12) == id);
    CHECK(nPlayerGrenade[PLAYER] == -1 && moves == 1 && sounds == bounce);
    CHECK(sprite[id].sectnum == 2 && sprite[id].cstat == 7 && sprite[id].ang == 2047);
    CHECK(sprite[id].zvel == (bounce ? -8960 : -5120));
    CHECK(g->speed == (bounce ? 80 : 160));
    CHECK(g->x == (bounce ? -129 * 80 : 64 * 160));
    CHECK(g->y == (bounce ? 33 * 80 : -33 * 160));
}

int MonoOut(const char *message) {
    const char *text = expectedSeq == 34 ? "GRENBOOM\n" : "GRENPOW\n";
    CHECK(!trace && expectedSeq != 75);
    while (*text) CHECK(*text++ == *message++);
    CHECK(!*message);
    trace = 1;
    return 0;
}

int changespritesect(short spr, short sect) {
    CHECK(held && spr == id && sect == 3 && trace == (expectedSeq == 75 ? 0 : 1));
    sprite[spr].sectnum = sect;
    return 0;
}

void RadialDamageEnemy(short spr, short damage, short radius) {
    CHECK(trace == (expectedSeq == 75 ? 0 : 1) && spr == id);
    CHECK(damage == expectedDamage && radius == 499);
    CHECK(GrenadeList[slot].exploding && PlayerList[PLAYER].nHealth == expectedHealth);
    CHECK(sprite[id].sectnum == (held ? 3 : 2));
    CHECK(sprite[id].x == expectedX && sprite[id].y == expectedY && sprite[id].z == expectedZ);
    trace = 2;
}

#ifdef RELEASE_SEPT
short BuildAnim(int spr, int sequence, int offset, int x, int y, int z,
                int sect, int repeat, int flags) {
#else
short BuildAnim(short spr, short sequence, short offset, int x, int y, int z,
                short sect, short repeat, short flags) {
#endif
    CHECK(trace == 2 && spr == -1 && !offset && flags == 4);
    CHECK(x == expectedX && y == expectedY && z == expectedZ && sect == (held ? 3 : 2));
    CHECK(sequence == expectedSeq && repeat == expectedSize);
    trace = 3;
    return 12;
}

void AddFlash(short sect, int x, int y, int z, int value) {
    CHECK(trace == 3 && value == 128 && sect == (held ? 3 : 2));
    CHECK(x == expectedX && y == expectedY && z == expectedZ);
    trace = 4;
}

void MoveSequence(short spr, short seq, short frame) {
    CHECK(spr == id && seq == 72 && !frame);
    ++ticks;
}

short GetSeqPicnum2(short seq, short frame) {
    CHECK(seq == 72 && !frame);
    return 493;
}

short PlotSequence(short spr, short seq, short frame, short flags) {
    CHECK(spr == -27 && seq == 72 && !frame && flags == 1);
    ++plots;
    return -1;
}

void SelectNewWeapon(short player) {
    CHECK(player == PLAYER && !PlayerList[PLAYER].nAmmo[4]);
    PlayerList[player].nNewWeapon = 6;
    ++switches;
}

int CheckRadialDamage(short spr) {
    CHECK(spr == id);
    return radiusDamage;
}

int RandomSize(short bits) {
    CHECK(bits == 4);
    return 11;
}

int RandomByte(void) {
    exit(4);
    return 0;
}

int Gravity(short spr) {
    exit(5);
    return 0;
}

static void detonate(int inHand, int water, int floor, int boosted) {
    Player *player = &PlayerList[PLAYER];
    GrenadeRec *g;
    held = inHand;
    if (held) {
        build(49);
    } else {
        toss(floor);
    }
    g = &GrenadeList[slot];
    SectFlag[sprite[id].sectnum] = water ? 0x2000 : 0;
    sector[sprite[id].sectnum].floorz = sprite[id].z + (floor ? 0 : 1);
    expectedSeq = water ? 75 : floor ? 34 : 36;
    expectedSize = water ? 60 : floor ? 150 : 200;
    expectedDamage = boosted ? 246 : 123;
    nPlayerDouble[PLAYER] = boosted ? 10 : -2;
    player->nHealth = 800;
    player->invincibility = boosted;
    expectedHealth = held && !boosted ? 1 : 800;
    expectedX = held ? -12000 + 32 : -12000;
    expectedY = held ? 195555 - 17 : 195555;
    expectedZ = 3500;

    FuncGrenade(0x9ffe5, 0, 400 + slot);
    CHECK(plots == 1);
    nRadialSpr = 0;
    radiusDamage = 280;
    FuncGrenade(0xa0000, 0, 400 + slot);
    CHECK(g->fuse == (held ? 90 : 82));
    radiusDamage = 281;
    FuncGrenade(0xa0000, 0, 400 + slot);
    CHECK(g->fuse == 12);
    if (held) {
        player->nAmmo[4] = boosted;
        player->bIsFiring = player->nWeaponState = player->nWeaponFrame = 4;
        g->fuse = 2;
        FuncGrenade(0x20000, 0, 400 + slot);
        CHECK(ticks == 1 && g->fuse == 1 && !trace && sprite[id].picnum == 493);
        FuncGrenade(0x20000, 0, 400 + slot);
        CHECK(ticks == 2 && !player->nWeaponState && !player->nWeaponFrame);
        if (boosted) {
            CHECK(!player->bIsFiring && !switches);
        } else {
            CHECK(switches == 1 && player->nCurrentWeapon == 6 && player->nNewWeapon == -1);
        }
    } else {
        ExplodeGrenade(slot);
    }
    CHECK(step == 9 && trace == 4 && nGrenadesFree == 50 && GrenadeFree[49] == 49);
}

int main(void) {
    PlayerList[PLAYER].nSprite = OWNER;
    sprite[OWNER].x = -12000;
    sprite[OWNER].y = 195555;
    sprite[OWNER].z = 3500;
    sprite[OWNER].sectnum = 3;
    sprite[OWNER].zvel = 349;
    StaticSound[3] = 500;
    sintable[511] = 1024;
    sintable[2047] = -513;
    sintable[1024] = 528;
    sintable[1536] = -2049;
    BulletInfo[64] = 123;
    BulletInfo[72] = 499;
    SeqOffsets[33] = 72;
    testPool();
    detonate(0, 0, 0, 0);
    detonate(0, 0, 1, 1);
    detonate(1, 0, 0, 0);
    detonate(1, 1, 1, 1);
    puts("Grenade pool, throws, fuses and explosions passed");
    return 0;
}
