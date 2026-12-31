/* Exercise both enemy modules against a sparse Build sine table. */
#include "flying.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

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

int main(void) {
    nWaspCount = 37;
    InitWasps();
    CHECK(nWaspCount == 0);
    checkEggs();
    checkVelocity();
    puts("Wasp and queen movement and egg pool checks passed");
    return 0;
}
