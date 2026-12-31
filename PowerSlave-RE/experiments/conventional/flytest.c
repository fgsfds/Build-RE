/* Exercise both enemy modules against a sparse Build sine table. */
#include "actors.h"
#include "flying.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

sectortype sector[3];
WaspRec WaspList[MAX_WASPS];
short NewRun = 567, nCreaturesLeft;
spritetype sprite[4];
short sintable[2048];
short nWaspCount, QueenCount;
short nEggFree[10], nEggsFree;
QueenEggRec QueenEgg[10];
short waspVelShift, headVelShift;

static int destroyed;

void DestroyEgg(short nEgg) {
    CHECK(nEgg == (destroyed == 0 ? 2 : 9));
    CHECK(QueenEgg[nEgg].nRun == (nEgg == 2 ? 0 : 37));
    QueenEgg[nEgg].nRun = -1;
    destroyed++;
}

static void checkEggs(void) {
    int i;

    QueenCount = nEggsFree = 0;
    for (i = 0; i < 10; i++) {
        QueenEgg[i].prefix[7] = 51;
        QueenEgg[i].suffix[0] = 79;
    }
    InitQueens();
    CHECK(QueenCount == 1 && nEggsFree == 10);
    for (i = 9; i >= 0; i--) {
        CHECK(QueenEgg[i].nRun == -1);
        CHECK(QueenEgg[i].prefix[7] == 51 && QueenEgg[i].suffix[0] == 79);
        CHECK(GrabEgg() == i && nEggsFree == i);
    }
    CHECK(GrabEgg() == -1 && nEggsFree == 0);
    QueenEgg[2].nRun = 0;
    QueenEgg[9].nRun = 37;
    DestroyAllEggs();
    CHECK(destroyed == 2);
    DestroyAllEggs();
    CHECK(destroyed == 2);
}

static void checkVelocity(void) {
    sprite[0].xvel = 137;
    sprite[3].yvel = 255;
    sprite[1].ang = -1;
    sprite[1].zvel = -720;
    sprite[2].ang = 2048 + 1792;
    sprite[2].zvel = 130;
    sintable[511] = -9;
    sintable[2047] = 19;
    sintable[256] = 97;
    sintable[1792] = -71;

    /* The modules must use different shift variables even when linked. */
    waspVelShift = 2;
    headVelShift = -2;
    SetWaspVel(1);
    CHECK(sprite[1].xvel == -3 && sprite[1].yvel == 4);
    CHECK(sprite[2].xvel == 0 && sprite[2].yvel == 0);
    SetHeadVel(2);
    CHECK(sprite[2].xvel == 388 && sprite[2].yvel == -284);
    CHECK(sprite[1].xvel == -3 && sprite[1].yvel == 4);

    waspVelShift = -1;
    headVelShift = 2;
    SetWaspVel(1);
    SetHeadVel(2);
    CHECK(sprite[1].xvel == -18 && sprite[1].yvel == 38);
    CHECK(sprite[2].xvel == 24 && sprite[2].yvel == -18);
    CHECK(sprite[1].zvel == -720 && sprite[1].ang == -1);
    CHECK(sprite[2].zvel == 130 && sprite[2].ang == 2048 + 1792);

    /* Body speed uses its argument, independent of the two flight shifts. */
    SetQueenSpeed(1, 0);
    CHECK(sprite[1].xvel == -3 && sprite[1].yvel == 4);
    SetQueenSpeed(2, 1);
    CHECK(sprite[2].xvel == 48 && sprite[2].yvel == -36);
    SetQueenSpeed(2, 2);
    CHECK(sprite[2].xvel == 97 && sprite[2].yvel == -71);
    CHECK(sprite[2].zvel == 130 && sprite[2].ang == 2048 + 1792);
    CHECK(sprite[1].xvel == -3 && sprite[1].yvel == 4);

    /* A stopped queen head can retain the bounce counter past 100. */
    headVelShift = 101;
    SetHeadVel(2);
    CHECK(sprite[2].xvel == 3 && sprite[2].yvel == -3);
    sprite[1].ang = 0;
    sintable[512] = 16384;
    waspVelShift = 0;
    SetWaspVel(1);
    CHECK(sprite[1].xvel == 16384 && sprite[1].yvel == 0);
    waspVelShift = -2;
    SetWaspVel(1);
    CHECK(sprite[1].xvel == 0 && sprite[1].yvel == 0);
    CHECK(sprite[0].xvel == 137 && sprite[3].yvel == 255);
}

static int step, slot, small;
static short spr;

void __assert(int expr, const char *text, const char *file, int line) {
    puts(text);
    exit(2);
}

int insertsprite(short sect, short status) {
    CHECK(nWaspCount == slot + 1 && !step && spr == 1 && sect == 1 && status == 107);
    sprite[1].sectnum = sect;
    sprite[1].statnum = status;
    step = 1;
    return 1;
}

int changespritestat(short id, short status) {
    CHECK(nWaspCount == slot + 1 && !step && id == 2 && spr == 2 && status == 107);
    sprite[2].ang = 0;
    sprite[2].statnum = status;
    step = 1;
    return 0;
}

short HeadRun(void) {
    CHECK(step == 1);
    step = 2;
    return 411;
}

short GrabTimeSlot(short time) {
    CHECK(step == 2 && time == 3 && sprite[spr].lotag == 412);
    step = 3;
    return -1;
}

int RandomSize(short bits) {
    if (bits == 5) {
        CHECK(!small && step == 3);
        step = 4;
        return 21;
    }
    CHECK(bits == 7 && step == (small ? 3 : 4));
    step = 5;
    return 115;
}

short AddRunRec(short head, int run) {
    CHECK(nCreaturesLeft == slot && run == (0x1e0000 | slot));
    if (step == 5) {
        CHECK(head == 411);
        step = 6;
        return 501;
    }
    CHECK(step == 6 && head == NewRun && sprite[spr].owner == 501);
    step = 7;
    return 601;
}

static void checkSpawns(void) {
    sector[1].ceilingpal = 17;
    sector[2].ceilingpal = 184;
    for (slot = 0; slot < MAX_WASPS; slot++) {
        WaspRec *w = &WaspList[slot];
        spritetype *s;

        step = 0;
        small = slot % 3 == 0;
        spr = slot % 3 == 2 ? 2 : 1;
        s = &sprite[spr];
        s->x = -63100;
        s->y = 12401;
        s->z = -531;
        s->ang = 1245;
        s->sectnum = 2;
        s->xvel = s->yvel = s->zvel = s->xoffset = s->yoffset = 11;
        s->hitag = s->extra = 8;
        w->action = w->frame = w->phase = w->speed = w->state = 44;
        w->reserved[0] = w->reserved[3] = 29;
        CHECK(BuildWasp(small ? -2 : spr == 1 ? -1 : 2, -72, 219000, 811, 1, 1553) == spr);
        CHECK(step == 7 && nCreaturesLeft == slot + 1 && nWaspCount == nCreaturesLeft);
        CHECK(!w->action && !w->frame && !w->phase && !w->speed && !w->state);
        CHECK(w->health == 800 && w->target == -1 && w->nSprite == spr && w->nRunRec == 601);
        CHECK(w->step == 242 && w->damage == (small ? 5 : 10) && w->timer == (small ? 60 : 21));
        CHECK(w->reserved[0] == 29 && w->reserved[3] == 29);
        CHECK(s->statnum == 107 && s->sectnum == spr && s->ang == (spr == 1 ? 1553 : 1245));
        CHECK(s->x == (spr == 1 ? -72 : -63100) && s->y == (spr == 1 ? 219000 : 12401));
        CHECK(s->z == (spr == 1 ? 811 : -531) && s->pal == sector[spr].ceilingpal);
        CHECK(s->xrepeat == (small ? 20 : 50) && s->yrepeat == s->xrepeat);
        CHECK(s->cstat == 257 && s->clipdist == 70 && s->shade == -12 && s->picnum == 1);
        CHECK(!(s->xvel || s->yvel || s->zvel || s->xoffset || s->yoffset));
        CHECK(s->lotag == 412 && s->owner == 501 && !s->hitag && s->extra == -1);
    }
    step = -1;
    CHECK(BuildWasp(-2, 0, 0, 0, 1, 0) == -1 && nWaspCount == MAX_WASPS);
    CHECK(BuildWasp(2, 0, 0, 0, 1, 0) == -1 && nWaspCount == MAX_WASPS);
    CHECK(nCreaturesLeft == MAX_WASPS && step == -1);
}

int main(void) {
    nWaspCount = 37;
    InitWasps();
    CHECK(nWaspCount == 0);
    checkEggs();
    checkVelocity();
    checkSpawns();
    puts("Wasp spawning, queen eggs and flight checks passed");
    return 0;
}
