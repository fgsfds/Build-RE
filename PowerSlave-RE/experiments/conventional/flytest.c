/* Isolate wasp spawning and the queen lifecycle with checked engine calls. */
#include "actors.h"
#include "flying.h"
#include "sequence.h"
#include "anims.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

sectortype sector[3];
WaspRec WaspList[MAX_WASPS];
short NewRun = 567, nCreaturesLeft;
spritetype sprite[14];
short sintable[2048];
short nWaspCount, QueenCount;
short nEggFree[10], nEggsFree;
QueenEggRec QueenEgg[10];
short waspVelShift, headVelShift;

QueenRec QueenList[1];
QueenHeadRec QueenHead;
short QueenChan[1], nHeadVel;
short tailspr[7], MoveQS[25];
long MoveQX[25], MoveQY[25], MoveQZ[25];
int nQHead;

enum { WASP, QUEEN, EGG, HEAD, TAIL };
static int mode, step, slot, small;
static short spr;

static void checkQueens(void) {
    int i;

    mode = QUEEN;
    sector[2].floorz = 98503;
    for (i = 1; i <= 2; i++) {
        QueenRec *q = QueenList;
        spritetype *s = &sprite[i];

        InitQueens();
        CHECK(QueenCount == 1 && nEggsFree == 10);
        spr = i;
        step = 0;
        q->phase = q->timer = q->action = q->frame = 85;
        q->reserved = 123;
        q->reservedTail[0] = q->reservedTail[6] = -196;
        s->sectnum = 2;
        s->x = -88111;
        s->y = 39017;
        s->ang = 100;
        s->xvel = s->yvel = s->zvel = s->xoffset = s->yoffset = 1;
        s->pal = s->hitag = s->extra = 5;
        CHECK(BuildQueen(i == 1 ? -1 : 2, 131402, -20700, -47193, 1, 1998, -308) == 0x1a0000);
        CHECK(step == 5 && QueenCount == 0 && QueenChan[0] == -308);
        CHECK(nCreaturesLeft == MAX_WASPS + i && nHeadVel == 800);
        CHECK(q->health == 4000 && q->shots == 5 && q->target == -1 && q->nSprite == i);
        CHECK(!(q->action || q->frame || q->phase || q->timer));
        CHECK(q->reserved == 123 && q->reservedTail[0] == -196 && q->reservedTail[6] == -196);
        CHECK(s->sectnum == i && s->statnum == 121 && s->ang == (i == 1 ? 1998 : 100));
        CHECK(s->x == (i == 1 ? 131402 : -88111) && s->y == (i == 1 ? -20700 : 39017));
        CHECK(s->z == (i == 1 ? -47193 : 98503) && s->lotag == 411 + i && s->owner == 500 + i);
        CHECK(s->cstat == 257 && s->clipdist == 100 && s->shade == -12 && s->picnum == 1);
        CHECK(s->xrepeat == 80 && s->yrepeat == 80 && !s->pal && !s->hitag && s->extra == -1);
        CHECK(!(s->xvel || s->yvel || s->zvel || s->xoffset || s->yoffset));
        CHECK(BuildQueen(-1, 0, 0, 0, 1, 0, 0) == -1 && QueenCount == -1);
        CHECK(BuildQueen(2, 0, 0, 0, 1, 0, 0) == -1 && QueenCount == -2);
        CHECK(step == 5 && nCreaturesLeft == MAX_WASPS + i && q->nSprite == i);
    }
    QueenList[0].target = 3;
    sprite[2].z = 0;
}

static void checkEggs(void) {
    int i;

    mode = EGG;
    for (i = 0; i < 10; i++) {
        QueenEgg[i].nSprite = 0x3377;
        QueenEgg[i].target = 79;
        QueenEgg[i].nRun = 239;
    }
    InitQueens();
    CHECK(QueenCount == 1 && nEggsFree == 10);
    for (i = 9; i >= 0; i--) {
        CHECK(QueenEgg[i].nRun == -1);
        CHECK(QueenEgg[i].nSprite == 0x3377 && QueenEgg[i].target == 79);
        CHECK(GrabEgg() == i && nEggsFree == i);
    }
    CHECK(GrabEgg() == -1 && nEggsFree == 0);

    InitQueens();
    sintable[2042] = -873;
    sintable[506] = 16360;
    for (slot = 9; slot >= 0; slot--) {
        QueenEggRec *egg = &QueenEgg[slot];
        spritetype *s = &sprite[4 + slot];
        int kind = slot & 1;

        spr = 4 + slot;
        step = 0;
        s->xvel = s->yvel = s->xoffset = s->yoffset = 9;
        s->hitag = s->extra = s->pal = 5;
        egg->timer = 47;
        egg->frame = 3;
        CHECK(BuildQueenEgg(0, kind) == 0 && step == 5 && nEggsFree == slot);
        CHECK(egg->nRun == (slot == 2 ? 0 : 600 + spr) && egg->nSprite == spr);
        CHECK(egg->action == (kind ? 4 : 0) && egg->kind == kind && egg->target == 3);
        CHECK(egg->health == 200 && !egg->frame && egg->timer == (kind ? 200 : 47));
        CHECK(s->x == -88111 && s->y == 39017 && s->z == 98503 && s->ang == 2042);
        CHECK(s->sectnum == 2 && s->statnum == 121 && s->clipdist == 50 && s->shade == -12);
        CHECK(!s->pal && !s->xoffset && !s->yoffset && s->picnum == 1);
        CHECK(s->xrepeat == (kind ? 60 : 30) && s->yrepeat == s->xrepeat);
        CHECK(s->cstat == (kind ? 257 : 0) && s->zvel == (kind ? -2000 : -6000));
        CHECK(s->xvel == (kind ? 0 : 16360) && s->yvel == (kind ? 0 : -873));
        CHECK(s->owner == 500 + spr && s->lotag == 411 + spr && !s->hitag && s->extra == -1);
    }
    CHECK(BuildQueenEgg(0, 1) == -1 && step == 5 && !nEggsFree);

    /* A signed low word of -32768 distinguishes the two run-list ABIs. */
    sprite[7].lotag = 0x8000;
    step = slot = 0;
    DestroyAllEggs();
    CHECK(slot == 10 && nEggsFree == 10);
    DestroyAllEggs();
    CHECK(slot == 10 && nEggsFree == 10);
    for (i = 9; i >= 0; i--) {
        CHECK(QueenEgg[i].nRun == -1 && GrabEgg() == i);
    }
    CHECK(nCreaturesLeft == MAX_WASPS + 2 && !nEggsFree);
}

static void checkTail(void) {
    int i;
    spritetype *s = &sprite[3];

    mode = HEAD;
    QueenList[0].target = 1;
    spr = 3;
    step = 0;
    QueenHead.timer = QueenHead.action = QueenHead.frame = QueenHead.tails = 41;
    sintable[100] = -411;
    sintable[612] = 1124;
    CHECK(!BuildQueenHead(0) && step == 5);
    CHECK(QueenHead.health == 800 && QueenHead.nSprite == 3 && QueenHead.nRun == 603);
    CHECK(QueenHead.target == 1 && !QueenHead.timer && !QueenHead.tails);
    CHECK(!QueenHead.frame && !QueenHead.action && s->lotag == 414 && s->owner == 503);
    CHECK(s->x == -88111 && s->y == 39017 && s->z == 98503 && s->ang == 100);
    CHECK(s->sectnum == 2 && s->statnum == 121 && s->clipdist == 70 && s->shade == -12);
    CHECK(!s->pal && !s->xoffset && !s->yoffset && s->picnum == 1);
    CHECK(!s->cstat && !s->hitag && s->extra == -1 && s->xrepeat == 80 && s->yrepeat == 80);
    CHECK(headVelShift == 2 && s->xvel == 281 && s->yvel == -103 && s->zvel == -8192);

    mode = TAIL;
    slot = step = 0;
    nQHead = -1;
    CHECK(!DestroyTailPart() && !step);
    s->z = -115524;
    BuildTail();
    CHECK(slot == 7 && QueenHead.tails == 7 && !step && !nQHead);
    for (i = 0; i < 7; i++) {
        CHECK(tailspr[i] == 4 + i);
        s = &sprite[4 + i];
        CHECK(s->owner == 504 + i && s->lotag == 415 + i && !s->hitag && s->extra == -1);
        CHECK(s->x == -88111 && s->y == 39017 && s->z == -115524 && !s->cstat);
        CHECK(s->xrepeat == 80 && s->yrepeat == 80 && !s->xoffset && !s->yoffset);
        CHECK(s->pal == 184 && s->clipdist == 100 && s->shade == -12 && s->picnum == 1);
    }
    for (i = 0; i < 25; i++) {
        CHECK(MoveQX[i] == -88111 && MoveQY[i] == 39017);
        CHECK(MoveQZ[i] == -115524 && MoveQS[i] == 2);
    }
    for (i = 6; i >= 0; i--) {
        CHECK(DestroyTailPart() == 1 && QueenHead.tails == i && slot == i && !step);
    }
    CHECK(!DestroyTailPart() && !slot && !step && nCreaturesLeft == MAX_WASPS + 2);
}

void bail2dos(const char *message, ...) {
    puts(message);
    exit(3);
}

#ifdef RELEASE_SEPT
short BuildAnim(int id, int seq, int offset, int x, int y, int z, int sect, int repeat, int flags)
#else
short BuildAnim(short id, short seq, short offset, int x, int y, int z, short sect, short repeat, short flags)
#endif
{
    CHECK(mode == EGG && !(slot & 1) && !step && id == -1 && seq == 34 && !offset);
    CHECK(x == -88111 && y == 39017 && z == 98503 && sect == 2 && repeat == 30 && flags == 4);
    step = 8;
    return -1;
}

short GetSeqPicnum(short seq, short offset, short frame) {
    CHECK(step < 8 && !(step & 1) && !frame);
    if (mode == EGG) {
        CHECK((slot & 1) && seq == 56 && offset == 24 + (step / 2) % 2);
    } else {
        CHECK(mode == TAIL && slot > 0 && QueenHead.tails == slot - 1);
        CHECK(seq == 16 && offset == 41 + step / 2);
    }
    return 971 + ++step;
}

int BuildCreatureChunk(short id, short pic) {
    CHECK(step < 8 && (step & 1) && pic == 971 + step);
    CHECK(id == (mode == EGG ? slot + 4 : slot + 3));
    step++;
    return -1;
}

#ifdef RELEASE_SEPT
void DoSubRunRec(int id)
#else
void DoSubRunRec(short id)
#endif
{
    CHECK(mode == EGG && (step == 8 || step == 9));
    if (step == 9 && slot == 3) {
#ifdef RELEASE_SEPT
        CHECK(id == -32769);
#else
        CHECK(id == 32767);
#endif
    } else {
        CHECK(id == (step == 8 ? 504 : 414) + slot);
    }
    step++;
}

void SubRunRec(short id) {
    CHECK(mode == EGG && step == 10 && id == (slot == 2 ? 0 : 604 + slot));
    CHECK(QueenEgg[slot].nRun == id);
    step++;
}

void BuildExplosion(int id) {
    CHECK(mode == TAIL && step == 8 && id == slot + 3);
    step++;
}

int GetSpriteHeight(int id) {
    CHECK(mode == TAIL && step >= 9 && step < 19 && (step & 1) && id == slot + 3);
    return 305000 + ++step;
}

int BuildLavaLimb(short id, short part, unsigned height) {
    CHECK(mode == TAIL && !(step & 1) && id == slot + 3);
    CHECK(part == (step - 10) / 2 && height == 305000U + step);
    step++;
    return -1;
}

void mydeletesprite(short id) {
    if (mode == EGG) {
        CHECK(step == 11 && nEggsFree == slot && id == slot + 4 && QueenEgg[slot].nRun == -1);
        slot++;
    } else {
        CHECK(mode == TAIL && step == 19 && id == slot + 3);
        slot--;
    }
    step = 0;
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

void __assert(int expr, const char *text, const char *file, int line) {
    puts(text);
    exit(2);
}

int insertsprite(short sect, short status) {
    if (mode != WASP) {
        CHECK(!step && status == 121 && sect == (mode == QUEEN ? 1 : 2));
        if (mode == TAIL)
            spr = slot + 4;
        if (mode == EGG)
            CHECK(slot == nEggsFree);
        sprite[spr].sectnum = sect;
        sprite[spr].statnum = status;
        step = 1;
        return spr;
    }
    CHECK(nWaspCount == slot + 1 && !step && spr == 1 && sect == 1 && status == 107);
    sprite[1].sectnum = sect;
    sprite[1].statnum = status;
    step = 1;
    return 1;
}

int changespritestat(short id, short status) {
    if (mode == QUEEN) {
        CHECK(!step && !QueenCount && id == 2 && spr == 2 && status == 121);
        sprite[id].statnum = status;
        step = 1;
        return 0;
    }
    CHECK(nWaspCount == slot + 1 && !step && id == 2 && spr == 2 && status == 107);
    sprite[2].ang = 0;
    sprite[2].statnum = status;
    step = 1;
    return 0;
}

short HeadRun(void) {
    if (mode != WASP) {
        CHECK(step == (mode == EGG ? 11 : 1));
        step = 2;
        return 410 + spr;
    }
    CHECK(step == 1);
    step = 2;
    return 411;
}

short GrabTimeSlot(short time) {
    if (mode != WASP) {
        CHECK(mode != TAIL && step == 2 && time == 3 && sprite[spr].lotag == 411 + spr);
        step = 3;
        return -1;
    }
    CHECK(step == 2 && time == 3 && sprite[spr].lotag == 412);
    step = 3;
    return -1;
}

int RandomSize(short bits) {
    if (mode == EGG) {
        CHECK(step == 1 && bits == 9);
        step = 11;
        return 150;
    }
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
    if (mode == TAIL) {
        CHECK(step == 2 && head == 410 + spr && run == 0x1b0001 + slot);
        CHECK(tailspr[slot] == spr && sprite[spr].lotag == 411 + spr);
        step = 0;
        slot++;
        return 500 + spr;
    }
    if (mode != WASP) {
        CHECK(run == (mode == QUEEN ? 0x1a0000 : mode == HEAD ? 0x1b0000 : 0x1d0000 + slot));
        if (step == 3) {
            CHECK(head == 410 + spr);
            step = 4;
            return 500 + spr;
        }
        CHECK(step == 4 && head == NewRun && sprite[spr].owner == 500 + spr);
        step = 5;
        return mode == EGG && slot == 2 ? 0 : 600 + spr;
    }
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
    checkVelocity();
    checkSpawns();
    checkQueens();
    checkEggs();
    checkTail();
    puts("Wasp and queen spawning, eggs, tail and flight checks passed");
    return 0;
}
