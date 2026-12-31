/* Spawn each class through its real DOS object, using an in-memory map. */
#include "spawns.h"
#include "sequence.h"

extern int puts(const char *);
extern int strcmp(const char *, const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

sectortype sector[3];
spritetype sprite[4];
short sintable[2048];
RunRec RunData[25600];
short SeqOffsets[64];
ActorRec AnubisList[MAX_ANUBIS], LionList[MAX_LION], RexList[MAX_REX];
SetRec SetList[MAX_SET];
ScorpRec ScorpList[MAX_SCORP];
RoachRec RoachList[MAX_ROACH];
short MoveHook[MAX_LION], RexChan[MAX_REX], SetChan[MAX_SET], ScorpChan[MAX_SCORP];
short AnubisCount, AnubisSprite, nAnubisDrum, LionCount, RexCount;
short SetCount, ScorpCount, RoachCount, RoachSprite, nCreaturesLeft;
short NewRun = 531;

enum { ANUBIS, LION, REX, SET, SCORP, ROACH, SOUL };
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
    CHECK(step == 0 && sect == 1);
    if (kind == SOUL) {
        CHECK(spr == 3 && stat == 0);
    } else {
        CHECK(spr == 1 && stat == classes[kind].stat);
        CHECK(poolCount() == slot);
    }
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
    if (kind == SOUL) {
        CHECK(sprite[spr].hitag == slot && !sprite[spr].extra);
    } else {
        CHECK(sprite[spr].hitag == 0 && sprite[spr].extra == -1);
    }
    step = 3;
    return -1;
}

short AddRunRec(short head, int run) {
    CHECK(run == expectedRun && nCreaturesLeft == total);
    if (kind == SOUL) {
        CHECK(step == 3 && head == NewRun);
        step = 4;
        return 402;
    }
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

static int samples, motion, diagnostics;

short GetSeqPicnum(short group, short offset, short frame) {
    CHECK(step == 1 && group == 48 && offset == 75 && !frame && !samples);
    return 394;
}

int RandomSize(short bits) {
    CHECK(step == 1);
    if (++samples == 1) {
        CHECK(bits == 11);
        return 2047;
    }
    if (samples == 2) {
        CHECK(bits == 10);
        return 788;
    }
    CHECK(samples == 3 && bits == 8);
    return 190;
}

int GetSpriteHeight(int id) {
    if (step == 1) {
        CHECK(id == spr && samples == 2);
        return 913;
    }
    CHECK(step == 4 && id == 2 && motion == 4);
    return 4037;
}

void MoveSequence(short id, short seq, short frame) {
    CHECK(id == spr && seq == 781 && !frame && (motion == 0 || motion == 2));
    motion++;
}

int movesprite(short id, int dx, int dy, int dz, int ceiling, int floor, int mask) {
    CHECK(id == spr && dz == -1044 && ceiling == 5120 && !floor && !mask);
    CHECK(sprite[id].xrepeat == 32);
    if (motion == 1) {
        CHECK(dx == -4794 && dy == 782 && sprite[id].extra == 0);
        CHECK(sprite[id].yrepeat == 28);
        motion++;
        return 0x20000;
    }
    CHECK(motion == 3 && dx == 2397 && dy == -391 && sprite[id].extra == 8);
    CHECK(sprite[id].yrepeat == 28);
    motion++;
    return 0x10003;
}

void mychangespritesect(short id, short sect) {
    CHECK(motion == 4 && id == spr && sect == 2);
    sprite[id].sectnum = sect;
    motion++;
}

void DebugOut(const char *fmt, ...) {
    CHECK(kind == SOUL && !strcmp(fmt, "unknown msg %d for Soul\n"));
    diagnostics++;
}

/* The September dispatcher prints its diagnostic directly. */
int printf(const char *fmt, ...) {
    DebugOut(fmt);
    return 0;
}

static void checkSoul(void) {
    spritetype *s = &sprite[3];
    kind = SOUL;
    slot = 8;
    spr = 3;
    step = 0;
    expectedRun = 0x230000 | spr;
    SetList[slot].nSprite = 1;
    sprite[1].sectnum = 1;
    sprite[1].x = 81007;
    sprite[1].y = -90111;
    sector[1].ceilingz = -85109;
    fill(s, sizeof(*s));
    CHECK(BuildSoul(slot) == 0x230000 && step == 4 && samples == 3);
    CHECK(!s->statnum && s->sectnum == 1 && s->picnum == 394 && s->ang == 2047);
    CHECK(s->x == 81007 && s->y == -90111 && s->z == -85109 - 913 + 8192 + 190 * 256);
    CHECK(s->cstat == (short)0x8000 && s->shade == -127 && !s->pal && s->clipdist == 5);
    CHECK(s->xrepeat == 1 && s->yrepeat == 1 && !s->xoffset && !s->yoffset);
    CHECK(!s->xvel && !s->yvel && s->zvel == -1044 && s->owner == 402);
    CHECK(s->lotag == 78 && s->hitag == slot && !s->extra);

    RunData[89].value = expectedRun;
    SeqOffsets[48] = 706;
    FuncSoul(0x80000, 9, 89);
    FuncSoul(0x90011, 9, 89);
    FuncSoul(0xa0000, 9, 89);
    CHECK(!motion && !diagnostics);
    FuncSoul(0x30221, 9, 89);
    CHECK(!motion && diagnostics == 1);

    /* Wrap the phase, then stop growing at width 32. Only bit 16
     * of the move result sends the soul back to its current parent. */
    s->xrepeat = 31;
    s->yrepeat = 27;
    s->extra = 2040;
    sintable[511] = 2397;
    sintable[2047] = -391;
    sintable[512] = -129;
    sintable[520] = 128;
    FuncSoul(0x820043, 0, 89);
    CHECK(motion == 2 && s->cstat == (short)0x8000 && s->sectnum == 1);
    SetList[slot].nSprite = 2;
    sprite[2].sectnum = 2;
    sprite[2].x = -37003;
    sprite[2].y = 477;
    sprite[2].z = 179003;
    FuncSoul(0x20000, 0, 89);
    CHECK(motion == 5 && diagnostics == 1 && s->sectnum == 2 && !s->cstat);
    CHECK(s->xrepeat == 1 && s->yrepeat == 1 && s->extra == 8 && s->zvel == -1044);
    CHECK(s->x == -37003 && s->y == 477 && s->z == 179003 - 2018);
    CHECK(s->owner == 402 && s->hitag == slot && nCreaturesLeft == total);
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
    checkSoul();
    puts("Enemy pools, 285 spawns, roach movement and soul tests passed");
    return 0;
}
