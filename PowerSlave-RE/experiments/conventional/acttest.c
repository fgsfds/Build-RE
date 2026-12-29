/* Run the two enemy constructors in a small in-memory Build world.
 * The game modules own all sprite setup. We supply the engine callbacks. */
#include "build95.h"
#include "actors.h"
#include "anims.h"
#include "sequence.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

sectortype sector[3];
spritetype sprite[8];
ActorRec MummyList[MAX_MUMMIES], FishList[MAX_FISH];
short MummyCount, FishCount, FishSprite, nChunksFree, nCreaturesLeft;
int nFreeChunk[128];
short ActionSeq[10][2] = {{8, 0}};
short NewRun = 531;

static int spawned, reused, heads, timers, links, tiles, blood;
static int expectedRun, removing;
static short deadSprite;

void __assert(int expression, const char *text, const char *file, int line) {
    puts(text);
    exit(2);
}

int insertsprite(short sect, short stat) {
    short id = ++spawned;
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
    CHECK(seq == 19 && offset == 8 && !frame);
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
    CHECK(removing == 2 && run == FishList[0].nRunRec);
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
    puts("Mummy and fish spawning, combat range and cleanup passed");
    return 0;
}
