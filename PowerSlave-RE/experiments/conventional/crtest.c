/* Run the DOS objects with a small in-memory map and deterministic callbacks. */
#include "creature.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

sectortype sector[4];
spritetype sprite[12];
RunRec RunData[25600];
ActorRec SpiderList[MAX_SPIDERS];
RatRec RatList[MAX_RATS];
LavaRec LavaList[MAX_LAVA];
short SpiderCount, SpiderSprite, LavaCount, LavaSprite, nCreaturesLeft;
short ActionSeq[9][2], SeqOffsets[64], sintable[2048];
short nRatCount, nMinChunk, nMaxChunk, nPlayerPic;
short nChunkTotal, nChunkSprite[75], nBodyTotal, nBodySprite[50];
short NewRun = 531;

static int step, expectedRun, samples, traces, hits, plots, moves, collision, pictures;
static short spr, stat;

void __assert(int expr, const char *text, const char *file, int line) {
    puts(text);
    exit(2);
}

int insertsprite(short sect, short status) {
    CHECK(step == 0 && sect == 1 && status == stat && spr != 2);
    sprite[spr].sectnum = sect;
    sprite[spr].statnum = status;
    step = 1;
    return spr;
}

int changespritestat(short id, short status) {
    CHECK(step == 0 && id == 2 && spr == id && status == stat);
    /* Preserve the old coordinates and angle across reassignment. */
    sprite[id].x = sprite[id].y = sprite[id].z = 0;
    sprite[id].ang = 0;
    sprite[id].statnum = status;
    step = 1;
    return 0;
}

short HeadRun(void) {
    CHECK(step == 1);
    step = 2;
    return 200;
}

short GrabTimeSlot(short slot) {
    CHECK(step == 2 && slot == 3 && stat != 108);
    step = 3;
    return 7;
}

short AddRunRec(short head, int value) {
    CHECK(value == expectedRun);
    if (stat == 108 && step == 2) {
        CHECK(samples == 2);
        step = 3;
    }
    CHECK((step == 3 && head == 200) || (step == 4 && head == NewRun));
    ++step;
    return step == 4 ? 600 : 601;
}

short GetSeqPicnum(short seq, short offset, short frame) {
    CHECK(frame == 0);
    if (seq == 42) {
        CHECK(step == 1 && offset == 17);
        return 323;
    }
    CHECK(seq == 25);
    if (++pictures == 11) {
        CHECK(offset == 120);
        return 912;
    }
    CHECK(offset == 121 + pictures);
    if (offset == 125) return 450;
    if (offset == 129) return 370;
    return 400;
}

static void spawn(int lava, short slot, short id) {
    spritetype *s = &sprite[id];
    short arg = id == 2 ? 2 : -1;
    int result;
    spr = id;
    step = 0;
    stat = lava ? 118 : 99;
    expectedRun = (lava ? 0x150000 : 0xc0000) | slot;
    s->x = -90123;
    s->y = 45678;
    s->z = -17123;
    s->ang = 1743;
    s->sectnum = 2;
    s->xvel = s->yvel = s->zvel = s->xoffset = s->yoffset = 5;
    s->hitag = s->extra = 31;
    if (lava) {
        LavaRec *l = &LavaList[slot];
        l->action = l->frame = l->reserved = 27;
        result = BuildLava(arg, 100000, -77, 589, 1, 1349, -79);
        CHECK(l->nSprite == id && l->health == 4000 && l->target == -1);
        CHECK(!l->action && !l->frame && l->channel == -79 && l->reserved == 27);
        CHECK(l->nRunRec == 601 && s->z == sector[id].floorz);
        CHECK(s->pal == 0 && s->clipdist == 127 && s->cstat == (short)0x8000);
        CHECK(s->xrepeat == 200 && s->yrepeat == 200 && s->picnum == 323);
    } else {
        ActorRec *a = &SpiderList[slot];
        a->action = a->frame = a->phase = a->timer = 33;
        result = BuildSpider(arg, 100000, -77, 589, 1, 1349);
        CHECK(a->nSprite == id && a->health == 160 && a->target == -1);
        CHECK(!a->action && !a->frame && a->phase == 33 && a->timer == 33);
        CHECK(a->nRunRec == 601 && s->z == (id == 2 ? -17123 : 589));
        CHECK(s->pal == sector[id].ceilingpal && s->clipdist == 15 && s->cstat == 257);
        CHECK(s->xrepeat == 40 && s->yrepeat == 40 && s->picnum == 1);
    }
    CHECK(step == 5 && result == expectedRun && s->shade == -12);
    CHECK(s->lotag == 201 && s->owner == 600 && !s->hitag && s->extra == -1);
    CHECK(!(s->xvel || s->yvel || s->zvel || s->xoffset || s->yoffset));
    CHECK(s->x == (id == 2 ? -90123 : 100000) && s->y == (id == 2 ? 45678 : -77));
    CHECK(s->ang == (id == 2 ? 1743 : 1349) && s->sectnum == id);
}

static void testPools(void) {
    int i;
    sector[1].ceilingpal = 17;
    sector[2].ceilingpal = 253;
    sector[1].floorz = 278902;
    sector[2].floorz = -143099;
    ActionSeq[3][0] = 17;
    SpiderCount = LavaCount = 1000;
    InitSpider();
    InitLava();
    CHECK(!SpiderCount && !LavaCount && SpiderSprite == 1 && LavaSprite == 1);
    for (i = 0; i < MAX_SPIDERS; ++i)
        spawn(0, i, 1 + i % 2);
    CHECK(BuildSpider(-1, 0, 0, 0, 1, 0) == -1 && SpiderCount == 101);
    for (i = 0; i < MAX_LAVA; ++i)
        spawn(1, i, 1 + i % 2);
    CHECK(BuildLava(-1, 0, 0, 0, 1, 0, 0) == -1 && LavaCount == 21);
    CHECK(nCreaturesLeft == 120);
}

int RandomLong(void) {
    CHECK(step == 1 && spr == 3 && !samples);
    ++samples;
    return -1;
}

int RandomSize(short bits) {
    if (stat == 108) {
        CHECK(step == 2 && ((samples == 0 && bits == 5) || (samples == 1 && bits == 3)));
        return ++samples == 1 ? 29 : 6;
    }
    if (bits == 5) {
        CHECK(spr == 3 && samples >= 1 && samples <= 3);
        ++samples;
        return samples == 2 ? 0 : samples == 3 ? 31 : 27;
    }
    CHECK(bits == 7 && samples < 2);
    return ++samples == 1 ? 127 : 99;
}

int movesprite(short id, int dx, int dy, int dz, int ceiling, int floor, int mask) {
    CHECK(id == 3 && step == 5 && dx == -4096 * 4096 && dy == 3840 * 4096);
    CHECK(dz == -4352 && ceiling == 2560 && floor == -2560 && mask == 1);
    ++moves;
    return collision;
}

short PlotSequence(short id, short seq, short frame, short flags) {
    CHECK(id == -19 && seq == 732 && !frame && flags == 1);
    ++plots;
    return -1;
}

#ifdef RELEASE_SEPT
void DoSubRunRec(int id) {
#else
void DoSubRunRec(short id) {
#endif
    CHECK(step == 5 && id == 600);
    CHECK(!sprite[3].xvel && !sprite[3].yvel && !sprite[3].zvel);
    step = 6;
}

#ifdef RELEASE_SEPT
int FreeRun(int id) {
#else
int FreeRun(short id) {
#endif
    CHECK(step == 6 && id == 200);
    step = 7;
    return 0;
}

void SubRunRec(short id) {
    CHECK(step == 7 && id == 601);
    step = 8;
}

void mydeletesprite(short id) {
    CHECK(step == 8 && id == 3);
    step = 9;
}

static void testLimbs(void) {
    short i;
    spritetype *s = &sprite[3];
    spr = 3;
    stat = 118;
    SeqOffsets[42] = 700;
    RunData[87].value = expectedRun = 0x160003;
    for (i = -1; i <= 6; ++i) {
        step = samples = collision = 0;
        s->cstat = 1;
        s->xoffset = s->yoffset = s->clipdist = 7;
        CHECK(BuildLavaLimb(1, i, 64000) == 3 && step == 5 && samples == 4);
        CHECK(s->x == 100000 && s->y == -77 && s->z == 278902 - 4294967295UL % 64000);
        CHECK(s->xvel == -4096 && s->yvel == 3840 && s->zvel == -4352);
        CHECK(s->xrepeat == 90 && s->yrepeat == 90 && s->picnum == (i & 3) % 3);
        CHECK(!s->clipdist && !s->xoffset && !s->yoffset && s->extra == -1);
        CHECK(!s->cstat && s->shade == -127 && s->pal == 1 && s->lotag == 201);
        CHECK(s->owner == 600 && s->hitag == 601);
        if (i == 6) {
            FuncLavaLimb(0x40000, 0, 87);
            CHECK(step == 5 && s->shade == -127 && !plots);
            FuncLavaLimb(0x89ffed, 0, 87);
            CHECK(step == 5 && plots == 1 && s->shade == -127);
            s->shade = 97;
            FuncLavaLimb(0x20000, 0, 87);
            CHECK(s->shade == 100 && step == 5);
        } else {
            collision = 0x4000;
        }
        FuncLavaLimb(0x20000, 0, 87);
        CHECK(step == 9 && s->shade == (collision ? -124 : 103));
    }
    CHECK(moves == 9 && plots == 1 && nCreaturesLeft == 120);
}

long cansee(long x1, long y1, long z1, short sect1,
            long x2, long y2, long z2, short sect2) {
    CHECK(x1 == -123456 && y1 == 78910);
    ++traces;
    if (sect2 == 2) {
        CHECK(traces == 1 && sect1 == 1 && z1 == -10);
        CHECK(x2 == 400 && y2 == 700 && z2 == 605);
        /* Body lookup keeps the original X/Y but reloads the height and sector. */
        sprite[4].x = sprite[4].y = 0;
        sprite[4].z = 131070;
        sprite[4].sectnum = 3;
        return hits == 1 ? 1 : 0x10000;
    }
    CHECK(sect2 == 3 && x2 == 54321 && y2 == 901 && z2 == -2);
    if (traces == 2) {
        CHECK(sect1 == 3 && z1 == 131070);
    } else {
        CHECK(traces == 1 && sect1 == 1 && z1 == 4);
    }
    return hits == 2 ? -1 : 0;
}

static void search(int visible, short result, int draws, int lines) {
    hits = visible;
    samples = traces = 0;
    sprite[4].x = -123456;
    sprite[4].y = 78910;
    sprite[4].z = 4;
    sprite[4].sectnum = 1;
    CHECK(FindFood(4) == result);
    CHECK(samples == draws && traces == lines);
}

static void testRats(void) {
    InitRats();
    CHECK(pictures == 11 && nMinChunk == 370 && nMaxChunk == 450);
    CHECK(nRatCount == 0 && nPlayerPic == 912);
    sprite[4].ang = 2047;
    sintable[511] = -13;
    sintable[2047] = 16383;
    SetRatVel(4);
    CHECK(sprite[4].xvel == -4 && sprite[4].yvel == 4095);

    sector[1].ceilingz = -25;
    sprite[5].x = 400;
    sprite[5].y = 700;
    sprite[5].z = 605;
    sprite[5].sectnum = 2;
    sprite[6].x = 54321;
    sprite[6].y = 901;
    sprite[6].z = -2;
    sprite[6].sectnum = 3;
    search(0, -1, 0, 0);
    nChunkTotal = 75;
    nChunkSprite[52] = -1;
    search(0, -1, 1, 0);
    nBodyTotal = 50;
    nBodySprite[49] = -1;
    search(0, -1, 2, 0);
    nBodySprite[49] = 6;
    search(2, -1, 2, 0);
    sprite[6].picnum = 912;
    search(2, 6, 2, 1);
    nChunkSprite[52] = 5;
    search(1, 5, 1, 1);
    search(2, 6, 2, 2);
    search(0, -1, 2, 2);
    nChunkTotal = 0;
    nBodySprite[27] = 6;
    search(2, 6, 1, 1);
}

static void testRatSpawns(void) {
    int i;
    stat = 108;
    for (i = 0; i < MAX_RATS; i++) {
        short angle = (i & 2) ? -1 : 1722;
        RatRec *r = &RatList[i];
        spritetype *s;

        spr = 1 + (i & 1);
        s = &sprite[spr];
        s->x = s->y = s->z = 33;
        s->ang = angle;
        s->sectnum = 2;
        s->xvel = s->yvel = s->zvel = s->xoffset = s->yoffset = 9;
        s->extra = s->hitag = 5;
        r->reserved = r->frame = 11;
        expectedRun = 0x240000 | i;
        step = samples = 0;
        /* A map sprite keeps the angle read before changing status,
         * but takes the coordinates from changespritestat. */
        CHECK(BuildRat(spr == 1 ? -2 : spr, 165000, -230001, 9812, 1,
                       spr == 1 ? angle : 7) == 0);
        CHECK(nRatCount == i + 1 && step == 5 && nCreaturesLeft == 120);
        CHECK(r->frame == 0 && r->action == (angle < 0 ? 4 : 2));
        CHECK(r->nSprite == spr && r->target == -1 && r->nRunRec == 601);
        CHECK(r->timer == 29 && r->count == 6 && r->reserved == 11);
        CHECK(s->statnum == 108 && s->sectnum == spr && s->ang == angle);
        CHECK(s->x == (spr == 1 ? 165000 : 0) && s->y == (spr == 1 ? -230001 : 0));
        CHECK(s->z == (spr == 1 ? 9812 : 0) && s->pal == sector[spr].ceilingpal);
        CHECK(s->xrepeat == 50 && s->yrepeat == 50 && s->clipdist == 30);
        CHECK(s->cstat == 257 && s->shade == -12 && s->picnum == 1);
        CHECK(!(s->xvel || s->yvel || s->zvel || s->xoffset || s->yoffset));
        CHECK(s->lotag == 201 && s->owner == 600 && !s->hitag && s->extra == -1);
    }
    step = -1;
    CHECK(BuildRat(-1, 0, 0, 0, 1, 1) == -1 && nRatCount == MAX_RATS);
    CHECK(BuildRat(2, 0, 0, 0, 1, 1) == -1 && nRatCount == MAX_RATS);
    CHECK(nCreaturesLeft == 120 && step == -1);
}

int main(void) {
    testPools();
    testLimbs();
    testRats();
    testRatSpawns();
    puts("Spider, lava, debris, rat spawning and food tests passed");
    return 0;
}
