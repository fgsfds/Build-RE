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
spritetype sprite[4];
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
    CHECK(spr == 1 && sound == (sounds == 1 ? 22 : 33));
    sounds++;
    return 0;
}

int RandomSize(short bits) {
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

#ifdef RELEASE_SEPT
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
    CHECK(run == ((runs & 1) ? 23 : 42));
    CHECK(value == (0x1f0000 | (runs >> 1)));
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
#else
short nDronePitch, nFinaleStage, nSmokeSparks;
int lFinaleStart;
static int sparks, trapsBuilt;

int BuildTrap(short spr, short fire, short tag, short speed) {
    CHECK(spr == 1 && speed == 3);
    CHECK(trapsBuilt ? (fire && tag == 7) : (!fire && tag == -1));
    return trapsBuilt++;
}

void BuildSpark(int spr, int kind) {
    CHECK(spr == 1 && !kind);
    sparks++;
}

void PlayFX2(int sound, int spr) {
    CHECK(sound == 123 && spr == 1 && sparks == 30);
}

static void traps(void) {
    BuildArrow(1, 3);
    BuildFireBall(1, 7, 3);
    CHECK(trapsBuilt == 2);
    StaticSound[78] = 123;
    ExplodeScreen(1);
    CHECK(sprite[1].z == 1 && sprite[1].cstat == (short)0x8000 && sparks == 30);
}
#endif

int main(void) {
    InitObjects();
    sectors();
    faces();
    trails();
    traps();
    puts("Object pools, sector movement and triggers passed");
    return 0;
}
