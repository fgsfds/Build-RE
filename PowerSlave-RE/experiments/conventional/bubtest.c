/* Exercise the game bubble module with an isolated two-sector world.
 * This driver supplies the engine, run-list and animation callbacks. */
#include "build95.h"
#include "anims.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

extern void InitBubbles(void);
extern short GetBubbleSprite(short);
extern void FuncBubble(int, int, int);
extern void BuildBubbleMachine(short);
extern void DoBubbleMachines(void);
extern void DoBubbles(short);
extern short nFreeCount, nMachineCount, BubbleCount;
extern unsigned char nBubblesFree[];

sectortype sector[2];
spritetype sprite[4], tsprite[2];
RunRec RunData[25600];
short SeqOffsets[16], SeqSize[4];
short NewRun, inita, levelnew;
int SectAbove[1024];
static int added, removed, deleted, moves, plots, ripples, timers;

void __assert(int expr, const char *str, const char *file, int line) {
    puts(str);
    exit(2);
}

void DebugOut(const char *fmt, ...) { exit(3); }
void bail2dos(const char *fmt, ...) { exit(4); }

int RandomSize(short bits) {
    CHECK(bits == 3);
    return 7;
}

unsigned RandomWord(void) {
    timers++;
    return 78;
}

void WheresMyMouth(short spr, long *x, long *y, long *z, short *sect) {
    CHECK(spr == 2);
    *x = 13;
    *y = -290;
    *z = 2400;
    *sect = 0;
}

int insertsprite(short sect, short stat) {
    CHECK(sect == 0 && stat == 402);
    sprite[3].sectnum = sect;
    return 3;
}

void mydeletesprite(short spr) {
    CHECK(spr == 3 && removed == 3);
    removed = 0;
    deleted++;
}

short GrabTimeSlot(short slot) {
    CHECK(slot == 3);
    return 0;
}

short HeadRun(void) { return 12; }

short AddRunRec(short head, int id) {
    short rec = head == 12 ? 14 : 15;
    CHECK(head == ((added & 1) ? NewRun : 12));
    CHECK(id == (0x140000 | 199));
    RunData[rec].value = id;
    added++;
    return rec;
}

#ifdef RELEASE_SEPT
void DoSubRunRec(int rec) {
#else
void DoSubRunRec(short rec) {
#endif
    CHECK(removed < 2 && rec == (removed == 0 ? 12 : 14));
    removed++;
}

void SubRunRec(short rec) {
    CHECK(removed == 2 && rec == 15);
    removed++;
}

void MoveSequence(short spr, short seq, short frame) {
    CHECK(spr == 3 && seq == 3 && frame == (moves & 1));
    moves++;
}

short PlotSequence(short spr, short seq, short frame, short flags) {
    CHECK(spr == 1 && seq == 3 && frame == (moves & 1) && flags == 1);
    plots++;
    return -1;
}

#ifdef RELEASE_SEPT
short BuildAnim(int spr, int seq, int off, int x, int y, int z,
                int sect, int repeat, int flags) {
#else
short BuildAnim(short spr, short seq, short off, int x, int y, int z,
                short sect, short repeat, short flags) {
#endif
    CHECK(spr == -1 && seq == 70 && off == 0 && repeat == 64 && flags == 0);
    CHECK(sect == 1 && x == 13 && y == -290 && z == -8100);
    ripples++;
    return 0;
}

int main(void) {
    int i;
    NewRun = 7;
    inita = 234;
    SeqSize[3] = 2;
    SectAbove[0] = 0x10001; /* Only the signed low word selects a sector. */
    sector[1].floorz = -8100;
    InitBubbles();
    CHECK(BubbleCount == 0 && nMachineCount == 0 && nFreeCount == 200);
    for (i = 0; i < 200; ++i) CHECK(nBubblesFree[i] == i);

    DoBubbles(2);
    CHECK(added == 2 && nFreeCount == 199 && GetBubbleSprite(199) == 3);
    CHECK(sprite[3].lotag == 13 && sprite[3].owner == 14 && sprite[3].hitag == 2);
    CHECK(sprite[3].ang == inita && sprite[3].zvel == -1200);
    FuncBubble(0x20000, 0, 15);
    CHECK(moves == 1 && sprite[3].z == 1200 && !deleted);
    FuncBubble(0x90001, 0, 14);
    CHECK(plots == 1 && tsprite[1].owner == -1);
    FuncBubble(0x20000, 0, 15);
    CHECK(moves == 2 && deleted == 1 && ripples == 1);
    CHECK(nFreeCount == 200 && nBubblesFree[199] == 199);

    SectAbove[0] = 0x1ffff;
    DoBubbles(2);
    FuncBubble(0x20000, 0, 15);
    FuncBubble(0x20000, 0, 15);
    CHECK(deleted == 2 && ripples == 1 && nFreeCount == 200);

    SectAbove[0] = 1;
    sprite[1].z = 2400;
    BuildBubbleMachine(1);
    CHECK(nMachineCount == 1 && sprite[1].cstat == -32768);
    for (i = 0; i < 74; ++i) DoBubbleMachines();
    CHECK(!timers && added == 4);
    DoBubbleMachines();
    CHECK(timers == 1 && added == 6 && sprite[3].hitag == -1);
    FuncBubble(0x20000, 0, 15);
    FuncBubble(0x20000, 0, 15);
    CHECK(deleted == 3 && ripples == 1 && nFreeCount == 200);
    for (i = 0; i < 32; ++i) DoBubbleMachines();
    CHECK(timers == 1);
    DoBubbleMachines();
    CHECK(timers == 2 && added == 8);
    puts("Bubble allocation, motion and machines passed");
    return 0;
}
