/* Standalone DOS object tests. This driver supplies the map, storage and
 * callbacks. Only the matched routines from object.c receive credit. */
#include "build95.h"
#include "player.h"
#include "channel.h"
#include "sound.h"
#include "object.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

Trail sTrail[20];
MoveSect sMoveSect[50];
Drip sDrip[50];
WallSwitch WallFace[4096];
short sMoveDir[50], ObjectCount, nTraps, nDrips, nBobs, nTrails, nTrailPoints;
short nMoveSects, nEnergyBlocks, ElevCount, nElevSound, nStoneSound;
short WallFaceCount, PointCount, PointFree[1024], SlideFree[128];
int SlideCount;
sectortype sector[3];
walltype wall[8];
spritetype sprite[5];
short headspritesect[3], nextspritesect[4];
RunRec RunData[25600];
RunChannel channel[4096];
Player PlayerList[2];
unsigned short StaticSound[80];
static int sounds, damageCalls, moved, channels;

void bail2dos(const char *fmt, ...) {
    puts(fmt);
    exit(2);
}

void __assert(int expr, const char *text, const char *file, int line) {
    if (!expr) {
        puts(text);
        exit(3);
    }
}

int GetSpriteHeight(int spr) {
    CHECK(spr == 1);
    return 100;
}

short GetPlayerFromSprite(short spr) {
    CHECK(spr == 1);
    return 1;
}

#ifdef RELEASE_SEPT
void DamageEnemy(int spr, int source, int damage) {
#else
void DamageEnemy(short spr, short source, short damage) {
#endif
    CHECK(spr == 1 && source == -1 && damage == 5);
    PlayerList[1].nHealth -= damage;
    damageCalls++;
}

short PlayFXAtXYZ(int sound, long x, long y, long z, int sect) {
    CHECK(sound == 0x8111 && x == 17 && y == -23 && z == 51 && sect == 0x4001);
    sounds++;
    return 0;
}

short D3PlayFX(int sound, int spr) {
    if (sounds < 3) {
        CHECK(spr == 1 && sound == (sounds == 1 ? 22 : 33));
    } else {
        CHECK((spr == 1 && sound == 444) || (spr == 2 && sound == 333));
    }
    sounds++;
    return 0;
}

int RandomSize(short bits) {
#ifndef RELEASE_SEPT
    if (bits == 9) return 256;
    if (bits == 4) return 7;
#endif
    CHECK(bits == 8);
    return 37;
}

void CreatePushBlock(short sect) {
    CHECK(sect == moved + 1);
    moved++;
}

int AllocChannel(int id) {
    CHECK(id == 37);
    channels++;
    return 12;
}

static void sectors(void) {
    headspritesect[1] = 1;
    nextspritesect[1] = 2;
    nextspritesect[2] = -1;
    sprite[1].statnum = 100;
    sprite[1].sectnum = 1;
    sprite[1].x = 17;
    sprite[1].y = -23;
    sprite[1].z = 60;
    sprite[2].statnum = 200;
    sprite[2].z = 40;
    CHECK(!CheckSectorSprites(1, 0));
    sprite[1].cstat = 0x100;
    CHECK(CheckSectorSprites(1, 0));
    MoveSectorSprites(1, -9);
    CHECK(sprite[1].z == 51 && sprite[2].z == 40);

    sector[1].floorz = 140;
    sector[1].ceilingz = 40;
    CHECK(!CheckSectorSprites(1, 1));
    sector[1].ceilingz++;
    CHECK(CheckSectorSprites(1, 2) && !damageCalls);
    PlayerList[1].nHealth = 10;
    StaticSound[60] = 0x8111;
    CHECK(CheckSectorSprites(1, 1) && damageCalls == 1 && !sounds);
    CHECK(CheckSectorSprites(1, 1) && damageCalls == 2 && sounds == 1);

    InitElev();
    CHECK(ElevCount == 1024);
    nElevSound = 1;
    nStoneSound = 2;
    StaticSound[1] = 22;
    StaticSound[2] = 33;
    StartElevSound(1, 2);
    StartElevSound(1, 4);
    CHECK(sounds == 3);
}

static void faces(void) {
    int face;
    InitWallFace();
    CHECK(WallFaceCount == 4096);
    face = BuildWallFace(2, 1, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90);
    CHECK(face == 0x70fff && WallFaceCount == 4095);
    CHECK(WallFace[4095].count == 8 && WallFace[4095].pic[7] == 80);
    RunData[3].nVal = 4095;
    channel[2].value = 7;
    FuncWallFace(0x20000, 0, 3);
    CHECK(!wall[1].picnum);
    FuncWallFace(0x10002, 0, 3);
    CHECK(wall[1].picnum == 80);
    channel[2].value = -1;
    FuncWallFace(0x10002, 0, 3);
    CHECK(wall[1].picnum == 80);

    /* Exercise the inclusive limit inside the eight-slot record. */
    face = BuildWallFace(2, 1, 2, 100, 200);
    CHECK(face == 0x70ffe);
    RunData[3].nVal = 4094;
    WallFace[4094].pic[2] = 321;
    channel[2].value = 2;
    FuncWallFace(0x10002, 0, 3);
    CHECK(wall[1].picnum == 321);
}

static void trails(void) {
    int value = 5;
    CHECK(sTrail[19].first == -1 && sTrail[19].reserved == -1);
    CHECK(FindTrail(1037) == 0 && FindTrail(1037) == 0 && nTrails == 1);
    CHECK(FindTrail(9) == 1 && sTrail[1].first == -1);
    AddMovingSector(1, 2010, 1037, 8);
    CHECK(nMoveSects == 1 && sMoveDir[0] == 1 && sMoveSect[0].trail == 0);
    CHECK(sMoveSect[0].point == -1 && sMoveSect[0].target == -1);
    CHECK(sMoveSect[0].speed == 3 && sMoveSect[0].channel == 12);
    CHECK((sector[1].floorstat & 0x40) && SectIsMoving(1) && !SectIsMoving(2));
    AddMovingSector(2, 20, 9, 0);
    CHECK(SectIsMoving(2) && sMoveSect[1].channel == -1 && sMoveSect[1].speed == 1);
    CHECK(moved == 2 && channels == 1);
    BuildDrip(3);
    CHECK(nDrips == 1 && sDrip[0].sprite == 3 && sDrip[0].delay == 127);
    CHECK(sprite[3].cstat == (short)0x8000);
    InitPoint();
    CHECK(GrabPoint() == 0 && GrabPoint() == 1);
    DropPoint(23);
    CHECK(PointCount == 1 && PointFree[2] == 23);
    InitSlide();
    CHECK(GrabSlide() == 127 && GrabSlide() == 126);
    CHECK(LongSeek(&value, 11, 1, 3) == 3 && value == 8);
    CHECK(LongSeek(&value, 4, 1, 3) == -1 && value == 7);
}

Trap sTrap[40];
short nTrapInterval[40], NewRun;
static int runs, slots;

int changespritestat(short spr, short stat) {
    CHECK(stat == 0 && (spr == 1 || spr == 2));
    sprite[spr].statnum = stat;
    return 0;
}

short HeadRun(void) { return 23; }

short AddRunRec(short run, int value) {
    if (runs < 4) {
        CHECK(run == ((runs & 1) ? 23 : 42));
        CHECK(value == (0x1f0000 | (runs >> 1)));
    } else {
        CHECK(run == ((runs & 1) ? 42 : 23));
        CHECK(value == (0x260000 | (runs >> 1) + 1));
    }
    return ++runs;
}

short GrabTimeSlot(short n) {
    CHECK(n == 3);
    return slots++;
}

static void traps(void) {
    NewRun = 42;
    sector[1].wallptr = 2;
    sector[1].wallnum = 4;
    wall[3].hitag = wall[5].hitag = 7;
    wall[3].picnum = 101;
    wall[5].picnum = 103;
    BuildFireBall(1, 7, 40);
    CHECK(nTrapInterval[0] == 5 && sTrap[0].type == 14 && sTrap[0].timer == -1);
    CHECK(sTrap[0].wall1 == 3 && sTrap[0].wall2 == 5);
    CHECK(sTrap[0].pic1 == 101 && sTrap[0].pic2 == 103);
    CHECK(sprite[1].lotag == 24 && sprite[1].hitag == 1 && sprite[1].owner == 2);
    BuildArrow(2, 3);
    CHECK(nTrapInterval[1] == 58 && sTrap[1].type == 15 && sTrap[1].sprite == 2);
    CHECK(nTraps == 2 && slots == 2 && runs == 4);
}

#ifndef RELEASE_SEPT
short nDronePitch, nFinaleStage, nSmokeSparks;
int lFinaleStart;
static int sparks, moves, removed, freed, unlinked;
short sintable[2048];

int insertsprite(short sect, short stat) {
    CHECK(sect == 1 && !stat);
    sparks++;
    if (sparks <= 30) return -1;
    CHECK(sparks <= 32);
    sprite[sparks - 28].sectnum = sect;
    return sparks - 28;
}

int movesprite(short spr, int dx, int dy, int dz, int ceiling, int floor, int mask) {
    CHECK(spr == 3 && dx == 20 * 4096 && dy == -6 * 4096);
    CHECK(dz == (moves ? 129 : -768));
    CHECK(ceiling == 2560 && floor == -2560 && mask == 1);
    return moves++;
}

void DoSubRunRec(short run) {
    CHECK(run == (unlinked ? 7 : 5));
    unlinked++;
}

int FreeRun(short run) {
    CHECK(run == 23);
    freed++;
    return run;
}

void SubRunRec(short run) {
    CHECK(run == (removed ? 8 : 6));
}

void mydeletesprite(short spr) {
    CHECK(spr == 3 + removed);
    CHECK(!sprite[spr].xvel && !sprite[spr].yvel && !sprite[spr].zvel);
    removed++;
}

void PlayFX2(int sound, int spr) {
    CHECK(sound == 123 && spr == 1 && sparks == 30);
}

static void explode(void) {
    StaticSound[78] = 123;
    ExplodeScreen(1);
    CHECK(sprite[1].z == 1 && sprite[1].cstat == (short)0x8000 && sparks == 30);

    sprite[1].ang = 0;
    sintable[512] = 640;
    sintable[0] = -192;
    CHECK(BuildSpark(1, 1) == 3);
    CHECK(sprite[3].picnum == 986 && sprite[3].shade == -127);
    CHECK(sprite[3].xvel == 20 && sprite[3].yvel == -6 && sprite[3].zvel == -896);
    CHECK(sprite[3].x == 17 && sprite[3].y == -23 && sprite[3].z == 1);
    CHECK(sprite[3].owner == 5 && sprite[3].hitag == 6);
    RunData[3].nVal = 3;
    FuncSpark(0x10000, 0, 3);
    CHECK(sprite[3].xrepeat == 50);
    FuncSpark(0x20000, 0, 3);
    CHECK(sprite[3].xrepeat == 48 && moves == 1 && !removed);
    sprite[3].zvel = 1;
    FuncSpark(0x20000, 0, 3);
    CHECK(sparks == 32 && nSmokeSparks == 1 && removed == 1 && moves == 2);
    CHECK(sprite[4].picnum == 3605 && sprite[4].xrepeat == 61);
    RunData[3].nVal = 4;
    sprite[4].shade = 98;
    FuncSpark(0x20000, 0, 3);
    CHECK(!nSmokeSparks && removed == 2 && freed == 2 && unlinked == 2);
}
#endif

SectorBob sBob[200];
short sBobID[200];
unsigned short SectFlag[3];

static void bobs(void) {
    sector[1].floorz = 300;
    sector[1].ceilingz = -900;
    sector[2].ceilingz = -1200;
    SectFlag[1] = 0x2001;
    AddSectorBob(1, 0x123, 0);
    AddSectorBob(2, -1, 1);
    CHECK(nBobs == 2 && sBobID[0] == 0x123 && sBobID[1] == -1);
    CHECK(sBob[0].sector == 1 && !sBob[0].ceiling && sBob[0].z == 300);
    CHECK(sBob[1].sector == 2 && sBob[1].ceiling && sBob[1].z == -1200);
    CHECK(sBob[0].phase == 0x30 && sBob[1].phase == 0xf0);
    CHECK(SectFlag[1] == 0x3001 && SectFlag[2] == 0x1000);
    nBobs = 199;
    AddSectorBob(1, 16, 1);
    CHECK(nBobs == 200 && sBobID[199] == 16 && !sBob[199].phase);
    CHECK(sBob[199].sector == 1 && sBob[199].ceiling && sBob[199].z == -900);
}

static int shots;

int BuildBullet(int spr, int type, int x, int y, int z, int angle, int target, int damage) {
    CHECK((spr == 1 && type == 14) || (spr == 2 && type == 15));
    CHECK(!x && !y && !z && angle == 37 && !target && damage == 1);
    sprite[3].ang = angle;
    shots++;
    return 0x70003;
}

#ifndef RELEASE_SEPT
void DebugOut(const char *fmt, ...) {
    puts(fmt);
    exit(4);
}
#endif

static void trapTicks(void) {
    int i;
    StaticSound[32] = 333;
    StaticSound[36] = 444;
    sprite[1].ang = sprite[2].ang = 37;
    RunData[3].nVal = 0;
    FuncTrap(0x20000, 0, 3);
    CHECK(sTrap[0].timer == -1 && !shots);
    channel[1].value = 1;
    FuncTrap(0x10001, 0, 3);
    CHECK(sTrap[0].timer == 12);
    for (i = 0; i < 7; i++) FuncTrap(0x20000, 0, 3);
    CHECK(shots == 1 && sprite[3].clipdist == 50 && sounds == 4);
    CHECK(wall[3].picnum == 102 && wall[5].picnum == 104);
    for (i = 0; i < 5; i++) FuncTrap(0x20000, 0, 3);
    CHECK(wall[3].picnum == 101 && wall[5].picnum == 103);
    CHECK(sTrap[0].timer == 5 && shots == 1);
    channel[1].value = 0;
    FuncTrap(0x10001, 0, 3);
    CHECK(sTrap[0].timer == -1);
    RunData[3].nVal = 1;
    sTrap[1].timer = 6;
    FuncTrap(0x30000, 0, 3);
    CHECK(sTrap[1].timer == 6);
    FuncTrap(0x20000, 0, 3);
    CHECK(shots == 2 && sprite[3].ang == 1573 && sounds == 5);
}

int main(void) {
    InitObjects();
    sectors();
    faces();
    trails();
    bobs();
    traps();
    trapTicks();
#ifndef RELEASE_SEPT
    explode();
#endif
    puts("Object pools, sector movement and triggers passed");
    return 0;
}
