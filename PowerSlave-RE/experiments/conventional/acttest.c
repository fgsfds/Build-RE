/* Test enemy routines in a small in-memory Build world.
 * The game modules own all sprite setup. We supply the engine callbacks. */
#include "build95.h"
#include "actors.h"
#include "anims.h"
#include "sequence.h"

extern void IdleFish(short fish, short vertical);
extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

sectortype sector[3];
spritetype sprite[8];
ActorRec MummyList[MAX_MUMMIES], FishList[MAX_FISH];
short MummyCount, FishCount, FishSprite, nChunksFree, nCreaturesLeft;
int nFreeChunk[MAX_FISH_LIMBS];
FishLimb FishChunk[MAX_FISH_LIMBS];
RunRec RunData[25600];
short SeqOffsets[20], SeqSize[64];
short sintable[2048];
short ActionSeq[10][2] = {{8, 0}};
short NewRun = 531;

static int spawned, reused, heads, timers, links, tiles, blood;
static int expectedRun, removing;
static short deadSprite;
static int limbRandom, idleRandom;
static int draws, frames, falls, moves, collisions, bitCalls, bloodBit;

void __assert(int expression, const char *text, const char *file, int line) {
    puts(text);
    exit(2);
}

int insertsprite(short sect, short stat) {
    short id;
    if (stat == 99) {
        CHECK(sect == 2 && nChunksFree == 1);
        sprite[6].sectnum = sect;
        sprite[6].statnum = stat;
        return 6;
    }
    id = ++spawned;
    CHECK(id <= 2 && sect == id && stat == 101 + id);
    sprite[id].sectnum = sect;
    sprite[id].statnum = stat;
    return id;
}

int changespritestat(short id, short stat) {
    CHECK(id == reused + 3 && stat == 102 + reused);
    reused++;
    sprite[id].statnum = stat;
    /* A replacement must have taken its position snapshot by now. */
    sprite[id].x = sprite[id].y = sprite[id].z = 0;
    sprite[id].ang = 0;
    return 0;
}

short HeadRun(void) {
    CHECK(heads == timers && links == heads * 2);
    return 100 + ++heads;
}

short GrabTimeSlot(short slot) {
    CHECK(slot == 3 && heads == ++timers);
    return -1;
}

short AddRunRec(short head, int run) {
    CHECK(run == expectedRun && heads == timers);
    CHECK(head == ((links & 1) ? NewRun : 100 + heads));
    return 200 + ++links;
}

short GetSeqPicnum(short seq, short offset, short frame) {
    CHECK(seq == 19 && !frame);
    CHECK(offset == (expectedRun == 0x20007d ? 42 : 8));
    tiles++;
    return 2234;
}

#ifdef RELEASE_SEPT
short BuildAnim(int id, int seq, int offset, int x, int y, int z,
                int sect, int repeat, int flags) {
#else
short BuildAnim(short id, short seq, short offset, int x, int y, int z,
                short sect, short repeat, short flags) {
#endif
    CHECK(id == -1 && seq == 19 && offset == 36);
    CHECK(x == -10 && y == 20 && z == -30 && sect == 2);
    CHECK(repeat == 75 && flags == 128);
    blood++;
    return 1;
}

#ifdef RELEASE_SEPT
void DoSubRunRec(int run) {
#else
void DoSubRunRec(short run) {
#endif
    CHECK(!removing && run == sprite[deadSprite].owner);
    removing++;
}

#ifdef RELEASE_SEPT
int FreeRun(int run) {
#else
int FreeRun(short run) {
#endif
    CHECK(removing == 1 && run == sprite[deadSprite].lotag - 1);
    removing++;
    return 0;
}

void SubRunRec(short run) {
    CHECK(removing == 2 && run == (deadSprite == 6 ? sprite[6].hitag : FishList[0].nRunRec));
    removing++;
}

void mydeletesprite(short id) {
    CHECK(removing == 3 && id == deadSprite);
    removing++;
}

static void check_actor(ActorRec *actor, int id, int fish) {
    spritetype *s = &sprite[id];
    CHECK(actor->nSprite == id && actor->target == -1);
    CHECK(!actor->action && !actor->frame);
    CHECK(actor->health == (fish ? 200 : 640));
    CHECK(actor->timer == (fish ? 60 : 0));
    CHECK(actor->phase == (fish ? -7 : MummyCount - 1));
    CHECK(s->sectnum == (fish ? 2 : 1) && s->statnum == (fish ? 103 : 102));
    CHECK(s->cstat == 0x101 && s->shade == -12);
    CHECK(s->pal == sector[s->sectnum].ceilingpal);
    CHECK(s->clipdist == (fish ? 80 : 32));
    CHECK(s->xrepeat == (fish ? 40 : 42) && s->yrepeat == s->xrepeat);
    CHECK(!s->xoffset && !s->yoffset && !s->xvel && !s->yvel && !s->zvel);
    CHECK(s->picnum == (fish ? 2234 : 1));
    CHECK(s->lotag == 101 + heads && !s->hitag && s->extra == -1);
    CHECK(s->owner == 199 + links && actor->nRunRec == 200 + links);
    CHECK(links == heads * 2 && nCreaturesLeft == heads + 12);
}

static void test_new_sprites(void) {
    expectedRun = 0xe0000;
    CHECK(BuildMummy(-1, 123456, -1, 3333, 1, 1050) == expectedRun);
    check_actor(&MummyList[0], 1, 0);
    CHECK(sprite[1].x == 123456 && sprite[1].y == -1);
    CHECK(sprite[1].z == 3333 && sprite[1].ang == 1050);

    expectedRun = 0x120000;
#ifdef RELEASE_SEPT
    CHECK(BuildFish(-1, -222, 90000, -77777, 0x10002, -1) == expectedRun);
#else
    CHECK(BuildFish(-1, -222, 90000, -77777, 2, -1) == expectedRun);
#endif
    check_actor(&FishList[0], 2, 1);
    CHECK(sprite[2].x == -222 && sprite[2].y == 90000);
    CHECK(sprite[2].z == -77777 && sprite[2].ang == -1);
    CHECK(spawned == 2 && !reused && heads == 2 && tiles == 1);
}

static void test_map_sprites(void) {
    MummyCount = MAX_MUMMIES - 1;
    FishCount = MAX_FISH - 1;
    expectedRun = 0xe0000 | MummyCount;
    CHECK(BuildMummy(3, 0, 0, 0, 0, 0) == expectedRun);
    check_actor(&MummyList[MAX_MUMMIES - 1], 3, 0);
    CHECK(sprite[3].x == -60 && sprite[3].y == 90);
    CHECK(sprite[3].z == 123003 && sprite[3].ang == 903);

    expectedRun = 0x120000 | FishCount;
    CHECK(BuildFish(4, 0, 0, 0, 0, 0) == expectedRun);
    check_actor(&FishList[MAX_FISH - 1], 4, 1);
    CHECK(sprite[4].x == -80 && sprite[4].y == 120);
    CHECK(sprite[4].z == 123004 && sprite[4].ang == 904);

    CHECK(BuildMummy(-1, 0, 0, 0, 1, 0) == -1 && MummyCount == MAX_MUMMIES);
    CHECK(BuildFish(-1, 0, 0, 0, 2, 0) == -1 && FishCount == MAX_FISH + 1);
    CHECK(spawned == 2 && reused == 2 && heads == 4 && tiles == 2);
    CHECK(links == 8 && nCreaturesLeft == 16);
}

static void test_fish(void) {
    sprite[5].x = sprite[2].x - 0x500;
    sprite[5].y = sprite[2].y + 0x500;
    sprite[5].z = sprite[2].z - 0xa00;
    CHECK(FishBitesEnemy(2, 5));
    sprite[5].x--;
    CHECK(!FishBitesEnemy(2, 5));
    sprite[5].x++;
    sprite[5].y++;
    CHECK(!FishBitesEnemy(2, 5));
    sprite[5].y--;
    sprite[5].z--;
    CHECK(!FishBitesEnemy(2, 5));
    BuildBlood(-10, 20, -30, 2);
    CHECK(blood == 1);
    deadSprite = FishList[0].nSprite;
    DestroyFish(0);
    CHECK(removing == 4);
}

int RandomSize(short width) {
    if (width == 9) {
        CHECK(idleRandom < 2);
        return idleRandom++ ? 123 : 256;
    }
    CHECK(limbRandom < 3 && width == (limbRandom == 0 ? 3 : 5));
    limbRandom++;
    return limbRandom == 1 ? 7 : limbRandom == 2 ? 1 : 31;
}

int RandomByte(void) {
    CHECK(++limbRandom == 4);
    return 255;
}

int RandomBit(void) {
    bitCalls++;
    return bloodBit;
}

short GetSeqPicnum2(short seq, short frame) {
    CHECK(seq == 62 && frame == FishChunk[125].frame);
    frames++;
    return 1950 + frame;
}

short PlotSequence(short view, short seq, short frame, short flags) {
    CHECK(view == -32767 && seq == 62 && frame == 1 && flags == 1);
    draws++;
    return -1;
}

int Gravity(short spr) {
    CHECK(spr == 6 && frames == ++falls);
    CHECK(sprite[spr].picnum == 1950 + FishChunk[125].frame);
    return 0;
}

int movesprite(short spr, int dx, int dy, int dz, int ceiling, int floor, int mask) {
    CHECK(spr == 6 && dx == -3840 * 256 && dy == 3840 * 256 && dz == -1534);
    CHECK(ceiling == 2560 && floor == -2560 && mask == 1);
    moves++;
    return collisions;
}

static void test_limbs(void) {
    spritetype *s = &sprite[6];
    FishLimb *limb = &FishChunk[125];
    limb->reserved = 1234;
    SeqOffsets[19] = 20;
    SeqSize[62] = 3;
    sprite[4].x = -10;
    sprite[4].y = 20;
    sprite[4].z = -30;
    nChunksFree = -1;
    CHECK(BuildFishLimb(MAX_FISH - 1, 2) == -1 && nChunksFree == -1);
    nChunksFree = 0;
    CHECK(BuildFishLimb(MAX_FISH - 1, 2) == -1);
    CHECK(!limbRandom && nChunksFree == 0 && heads == 4);
    expectedRun = 0x20007d;
    nChunksFree = 2;
    nFreeChunk[1] = 125;
    CHECK(BuildFishLimb(MAX_FISH - 1, 2) == expectedRun);
    CHECK(limb->nSprite == 6 && limb->frame == 1 && limb->sequence == 42);
    CHECK(limb->reserved == 1234 && nChunksFree == 1 && limbRandom == 4);
    CHECK(s->x == -10 && s->y == 20 && s->z == -30 && s->statnum == 99);
    CHECK(!s->cstat && !s->pal && s->shade == -12 && !s->clipdist);
    CHECK(s->xrepeat == 64 && s->yrepeat == 64 && !s->xoffset && !s->yoffset);
    CHECK(s->xvel == -3840 && s->yvel == 3840 && s->zvel == -1534);
    CHECK(tiles == 3 && s->picnum == 2);
    CHECK(s->lotag == 106 && s->extra == -1 && s->owner == 209 && s->hitag == 210);

    /* Rendering uses the signed low word of the message. */
    RunData[210].value = 0x20007d;
    FuncFishLimb(0x50000, 0, 210);
    FuncFishLimb(0x98001, 0, 210);
    CHECK(draws == 1 && !frames && !moves && !bitCalls);

    sector[2].floorz = 1000;
    FuncFishLimb(0x20000, 0, 210);
    CHECK(frames == 1 && moves == 1 && limb->frame == 2 && !bitCalls);
    CHECK(s->xvel == -3840 && s->yvel == 3840);
    collisions = bloodBit = 1;
    FuncFishLimb(0x20000, 0, 210);
    CHECK(frames == 2 && moves == 2 && !limb->frame && bitCalls == 1 && blood == 2);
    CHECK(!s->xvel && !s->yvel);

    /* Sinking by 256 reaches the exact removal threshold first. */
    removing = 0;
    deadSprite = 6;
    bloodBit = 0;
    s->z = sector[2].floorz + 0x6300;
    FuncFishLimb(0x20000, 0, 210);
    CHECK(!removing && s->z == 1000 + 0x6400 && s->zvel == 1024);
    limb->frame = 2;
    FuncFishLimb(0x20000, 0, 210);
    CHECK(frames == 4 && moves == 2 && removing == 4 && !s->zvel);
    CHECK(bitCalls == 2 && blood == 2 && limb->reserved == 1234 && nChunksFree == 1);
}

static int sightChecks;

long cansee(long x1, long y1, long z1, short sect1,
            long x2, long y2, long z2, short sect2) {
    spritetype *caster = &sprite[5];
    spritetype *other = &sprite[sightChecks == 0 ? 7 : sightChecks == 1 ? 6 : 0];
    CHECK(sightChecks < 3);
    CHECK(x1 == caster->x && y1 == caster->y);
    CHECK(z1 == caster->z - 8192 && sect1 == caster->sectnum);
    CHECK(x2 == other->x && y2 == other->y);
    CHECK(z2 == other->z - 8192 && sect2 == other->sectnum);
    /* Only the low word determines visibility. */
    return ++sightChecks == 2 ? 0x10000 : 1;
}

static void test_revival(void) {
    int i;
    MummyCount = 8;
    for (i = 0; i < 8; i++) {
        spritetype *s = &sprite[7 - i];
        MummyList[i].nSprite = 7 - i;
        MummyList[i].action = 5;
        MummyList[i].frame = 13;
        s->statnum = 102;
        s->sectnum = i & 1;
        s->x = 10001;
        s->y = -9000;
        s->z = 11000 + i;
        s->cstat = 0x101;
    }
    /* Distance is truncated to whole 256-unit steps on each axis. */
    sprite[7].x += 5375;
    sprite[7].y -= 5375;
    sprite[4].statnum = 103;
    MummyList[4].action = 4;
    sprite[2].x -= 5376;
    sprite[1].y += 5376;
    MummyList[8].action = 5;
    MummyList[8].nSprite = 0;

    CheckMummyRevive(2);
    CHECK(sightChecks == 3 && MummyList[8].action == 5);
    for (i = 0; i < 8; i++) {
        int revived = i == 0 || i == 7;
        CHECK(MummyList[i].action == (revived ? 6 : i == 4 ? 4 : 5));
        CHECK(MummyList[i].frame == (revived ? 0 : 13));
        CHECK(sprite[7 - i].cstat == (revived ? 0 : 0x101));
    }
}

static void test_idle(void) {
    ActorRec *fish = &FishList[MAX_FISH - 1];
    spritetype *s = &sprite[5];
    int vertical;

    fish->nSprite = 5;
    sintable[257] = -1024;
    sintable[769] = 768;
    for (vertical = -1; vertical <= 1; vertical++) {
        for (bloodBit = 0; bloodBit <= 1; bloodBit++) {
            bitCalls = idleRandom = 0;
            s->ang = 1281;
            fish->action = 3;
            fish->frame = 9;
            IdleFish(MAX_FISH - 1, vertical);
            CHECK(idleRandom == 2 && bitCalls == (vertical == 0));
            CHECK(s->ang == 257 && s->xvel == 3 && s->yvel == -4);
            CHECK(s->zvel == (vertical < 0 || (!vertical && bloodBit) ? -123 : 123));
            CHECK(!fish->action && !fish->frame);
        }
    }
}

int main(void) {
    int i;
    MummyCount = FishCount = 9;
    nCreaturesLeft = 12;
    InitMummy();
    InitFishes();
    CHECK(!MummyCount && !FishCount && FishSprite == 1 && nChunksFree == 128);
    for (i = 0; i < 128; i++)
        CHECK(nFreeChunk[i] == i);
    sector[1].ceilingpal = 21;
    sector[2].ceilingpal = 41;
    for (i = 1; i <= 4; i++) {
        sprite[i].sectnum = (i & 1) ? 1 : 2;
        sprite[i].x = -20 * i;
        sprite[i].y = 30 * i;
        sprite[i].z = 123000L + i;
        sprite[i].ang = 900 + i;
        sprite[i].xoffset = sprite[i].yoffset = -1;
        sprite[i].xvel = sprite[i].yvel = sprite[i].zvel = 7;
    }
    FishList[0].phase = FishList[MAX_FISH - 1].phase = -7;
    test_new_sprites();
    test_map_sprites();
    test_fish();
    test_limbs();
    test_revival();
    test_idle();
    puts("Mummy revival, fish spawning, combat and limb tests passed");
    return 0;
}
