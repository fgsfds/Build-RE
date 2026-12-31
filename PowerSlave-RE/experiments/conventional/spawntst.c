/* Spawn each class through its real DOS object, using an in-memory map. */
#include "spawns.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

sectortype sector[3];
spritetype sprite[4];
short sintable[2048];
ActorRec AnubisList[MAX_ANUBIS], LionList[MAX_LION], RexList[MAX_REX];
SetRec SetList[MAX_SET];
ScorpRec ScorpList[MAX_SCORP];
RoachRec RoachList[MAX_ROACH];
short MoveHook[MAX_LION], RexChan[MAX_REX], SetChan[MAX_SET], ScorpChan[MAX_SCORP];
short AnubisCount, AnubisSprite, nAnubisDrum, LionCount, RexCount;
short SetCount, ScorpCount, RoachCount, RoachSprite, nCreaturesLeft;
short NewRun = 531;

enum { ANUBIS, LION, REX, SET, SCORP, ROACH };
static struct {
    short capacity, stat, clip, width, height;
    int tag;
} classes[] = {
    {  80, 101,  60, 40, 40, 0x090000 },
    {  40, 104,  60, 40, 40, 0x130000 },
    {  50, 119,  80, 64, 64, 0x180000 },
    {  10, 120, 110, 87, 96, 0x190000 },
    {   5, 122,  70, 80, 80, 0x220000 },
    { 100, 105,  60, 40, 40, 0x1c0000 }
};

static int kind, slot, step, total, expectedRun;
static short spr;

static short poolCount(void) {
    switch (kind) {
    case ANUBIS: return AnubisCount;
    case LION:   return LionCount;
    case REX:    return RexCount;
    case SET:    return SetCount;
    case SCORP:  return ScorpCount;
    case ROACH:  return RoachCount;
    }
    return -3;
}

void __assert(int expression, const char *text, const char *file, int line) {
    puts(text);
    exit(2);
}

int insertsprite(short sect, short stat) {
    CHECK(spr == 1 && step == 0 && sect == 1 && stat == classes[kind].stat);
    CHECK(poolCount() == slot);
    step = 1;
    sprite[spr].sectnum = sect;
    sprite[spr].statnum = stat;
    return spr;
}

int changespritestat(short id, short stat) {
    CHECK(spr == 2 && id == spr && step == 0 && stat == classes[kind].stat);
    CHECK(poolCount() == slot);
    step = 1;
    sprite[id].statnum = stat;
    /* Map coordinates must be read after the status change. */
    sprite[id].x = -110001;
    sprite[id].y = 220002;
    sprite[id].z = -77;
    sprite[id].ang = 1911;
    sprite[id].sectnum = 2;
    return 0;
}

short HeadRun(void) {
    CHECK(step == 1);
    step = 2;
    return 77;
}

short GrabTimeSlot(short time) {
    CHECK(step == 2 && time == 3 && sprite[spr].lotag == 78);
    CHECK(sprite[spr].hitag == 0 && sprite[spr].extra == -1);
    step = 3;
    return -1;
}

short AddRunRec(short head, int run) {
    CHECK(run == expectedRun && nCreaturesLeft == total);
    if (step == 3) {
        CHECK(head == 77);
        step = 4;
        return 301;
    }
    CHECK(step == 4 && head == NewRun && sprite[spr].owner == 301);
    step = 5;
    return 302 + slot;
}

#define LOCATION spr == 1 ? -1 : spr, 123456L, -234567L, 345678L, 1, 1041
static int spawn(short option) {
    switch (kind) {
    case ANUBIS: return BuildAnubis(LOCATION, option);
    case LION:   return BuildLion(LOCATION);
    case REX:    return BuildRex(LOCATION, 412);
    case SET:    return BuildSet(LOCATION, 513);
    case SCORP:  return BuildScorp(LOCATION, 614);
    case ROACH:  return BuildRoach(option, LOCATION);
    }
    return -2;
}
#undef LOCATION

static void checkSprite(void) {
    spritetype *s = &sprite[spr];

    CHECK(s->statnum == classes[kind].stat && s->sectnum == spr);
    if (spr == 1) {
        CHECK(s->x == 123456 && s->y == -234567 && s->z == 345678 && s->ang == 1041);
    } else {
        CHECK(s->x == -110001 && s->y == 220002 && s->z == 440004 && s->ang == 1911);
    }
    CHECK(s->pal == sector[spr].ceilingpal && s->shade == -12 && s->cstat == 0x101);
    CHECK(s->xrepeat == classes[kind].width && s->yrepeat == classes[kind].height);
    CHECK(s->clipdist == classes[kind].clip && s->picnum == 1);
    CHECK(s->xoffset == 0 && s->yoffset == 0 && s->owner == 301);
    CHECK(s->xvel == 0 && s->yvel == 0 && s->zvel == 0);
}

#define CORE(rec, hp, act) do { \
    CHECK((rec).health == (hp) && (rec).nSprite == spr && (rec).frame == 0); \
    CHECK((rec).target == -1 && (rec).action == (act)); \
} while (0)

static void checkRecord(short option) {
    static int drum = 1;
    switch (kind) {
    case ANUBIS:
        CORE(AnubisList[slot], 540, option ? 6 + drum : 0);
        if (option)
            drum = (drum + 1) % 5;
        CHECK(nAnubisDrum == drum && AnubisList[slot].timer == 0);
        break;
    case LION:
        CORE(LionList[slot], 500, 0);
        CHECK(LionList[slot].phase == slot && LionList[slot].timer == 0);
        CHECK(MoveHook[slot] == 302 + slot);
        break;
    case REX:
        CORE(RexList[slot], 4000, 0);
        CHECK(RexList[slot].phase == 0 && RexChan[slot] == 412);
        break;
    case SET:
        CORE(SetList[slot], 8000, 1);
        CHECK(SetList[slot].timer == 90 && SetChan[slot] == 513);
        CHECK(SetList[slot].state == 0 && SetList[slot].flags == 0);
        break;
    case SCORP:
        CORE(ScorpList[slot], 20000, 0);
        CHECK(ScorpList[slot].timer == 0 && ScorpList[slot].moveTimer == 1);
        CHECK(ScorpList[slot].nRunRec == 302 + slot && ScorpChan[slot] == 614);
        break;
    case ROACH:
        CORE(RoachList[slot], 600, !option);
        CHECK(RoachList[slot].timer == 0 && RoachList[slot].nRunRec == 302 + slot);
        break;
    }
}

static void fill(void *p, unsigned size) {
    unsigned char *bytes = p;
    while (size--)
        *bytes++ = 0x55;
}

static void checkRoachVelocity(void) {
    sprite[1].ang = -1;
    sprite[1].zvel = 51;
    sintable[511] = 6;
    sintable[2047] = -2;
    /* Shifting each term before subtracting changes both rounded results. */
    GoRoach(1);
    CHECK(sprite[1].xvel == 3 && sprite[1].yvel == 0);
    CHECK(sprite[1].ang == -1 && sprite[1].zvel == 51);

    sprite[2].ang = 2048 + 1792;
    sintable[256] = 97;
    sintable[1792] = -71;
    GoRoach(2);
    CHECK(sprite[2].xvel == 36 && sprite[2].yvel == -27);
    CHECK(sprite[1].xvel == 3 && sprite[1].yvel == 0);
}

int main(void) {
    short option;

    sector[1].ceilingpal = 17;
    sector[2].ceilingpal = 83;
    sector[2].floorz = 440004;
    fill(AnubisList, sizeof(AnubisList));
    fill(LionList, sizeof(LionList));
    fill(RexList, sizeof(RexList));
    fill(SetList, sizeof(SetList));
    fill(ScorpList, sizeof(ScorpList));
    fill(RoachList, sizeof(RoachList));

    InitAnubis();
    InitLion();
    InitRexs();
    InitSets();
    InitScorp();
    InitRoachs();
    CHECK(AnubisSprite == 1 && RoachSprite == 1 && nAnubisDrum == 1);
    for (kind = ANUBIS; kind <= ROACH; kind++) {
        CHECK(poolCount() == classes[kind].capacity);
        for (slot = classes[kind].capacity - 1; slot >= 0; slot--) {
            spr = 1 + (slot & 1);
            fill(&sprite[spr], sizeof(sprite[spr]));
            expectedRun = classes[kind].tag | slot;
            step = 0;
            option = (slot >> 1) & 1;
            CHECK(spawn(option) == expectedRun);
            total++;
            CHECK(step == 5 && poolCount() == slot && nCreaturesLeft == total);
            checkSprite();
            checkRecord(option);
        }
        /* Both failed calls must leave the engine and run lists untouched. */
        step = -1;
        CHECK(spawn(1) == -1 && poolCount() == -1);
        CHECK(spawn(0) == -1 && poolCount() == -2);
        CHECK(step == -1 && nCreaturesLeft == total);
    }
    CHECK(total == 285 && sprite[0].x == 0 && sprite[3].x == 0);
    checkRoachVelocity();
    puts("Six enemy pools, 285 spawns, exhaustion and roach movement passed");
    return 0;
}
