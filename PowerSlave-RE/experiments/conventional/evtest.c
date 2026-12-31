/* Standalone event tests. The dispatch table, world, sound and status
 * callbacks belong to this driver. Switches and run lists are game C. */
#include "runlist.h"
#include "switch.h"
#include "player.h"
#include "status.h"

extern int puts(const char *);
extern void exit(int);
extern int strcmp(const char *, const char *);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

short RunCount, nRadialSpr, ChannelList, ChannelLast, RunChain, NewRun;
short RunFree[25600];
int sRunStack[200], totalmoves, nRadialDamage, nDamageRadius, nRadialOwner;
RunStack nStackCount;
RunRec RunData[25600];
RunChannel channel[4096];
RunDispatch funclist;
Player PlayerList[8];
sectortype sector[2];
walltype wall[3];
spritetype sprite[3];
short nSwitchSound, sintable[2048];
unsigned short StaticSound[2];

static int sounds, messages, lastSector;
static long lastX, lastY, lastZ;

/* The dispatch table passes a promoted index. Handlers consume its low word. */
#define ADAPTER(name) \
    static void name(int message, int damage, int run) { \
        FuncSw##name(message, damage, (short)run); \
    }
ADAPTER(Ready)
ADAPTER(Pause)
ADAPTER(StepOn)
ADAPTER(NotOnPause)
ADAPTER(PressSector)
ADAPTER(PressWall)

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

void StatusMessage(short timer, const char *fmt, ...) {
    CHECK(timer == 300);
#ifdef RELEASE_SEPT
    CHECK(!strcmp(fmt, "You do not have the key for this door"));
#else
    CHECK(!strcmp(fmt, "YOU NEED THE KEY FOR THIS DOOR"));
#endif
    messages++;
}

short PlayFXAtXYZ(int sound, long x, long y, long z, int sect) {
    CHECK(sound == 0x9234);
    lastX = x;
    lastY = y;
    lastZ = z;
    lastSector = sect;
    sounds++;
    return 0;
}

static void start(void) {
    int i;
    CHECK(LinkCount == -1 && SwitchCount == -1);
    SwitchData[0].ticks = 3;
    InitLink();
    InitSwitch();
#ifdef RELEASE_SEPT
    CHECK(SwitchData[0].ticks == 3);
#else
    CHECK(SwitchData[0].ticks == 0);
#endif
    CHECK(LinkCount == 1024 && SwitchCount == 1024);
    InitRun();
    InitChan();
    CHECK(RunCount == 25600 - 4097 && RunChain == NewRun);
    for (i = 0; i < 4096; i++) {
        CHECK(channel[i].run == RunChain - i - 1 && channel[i].value == -1);
        CHECK(channel[i].flags == 0 && channel[i].next == -1);
    }
    funclist.handlers[1] = Ready;
    funclist.handlers[2] = Pause;
    funclist.handlers[3] = StepOn;
    funclist.handlers[4] = NotOnPause;
    funclist.handlers[5] = PressSector;
    funclist.handlers[6] = PressWall;
    totalmoves = 7;
    nSwitchSound = 1;
    StaticSound[1] = 0x9234;
}

static void checkTimers(short link) {
    short ch = AllocChannel(0);
    int id = BuildSwPause(ch, link, 2);
    int duplicate = BuildSwPause(ch, link, 2);
    short timer;
#ifdef RELEASE_SEPT
    CHECK(duplicate == id - 1);
#else
    CHECK(duplicate == id);
#endif
    AddRunRec(channel[ch].run, id);
    ReadyChannel(ch);
    ProcessChannels();
    timer = RunData[NewRun].next;
    CHECK(timer >= 0 && RunData[timer].value == id);
    ExecObjects();
    CHECK(channel[ch].value == 0);
    ExecObjects();
    CHECK(channel[ch].value == 1);
#ifdef RELEASE_SEPT
    CHECK(RunData[timer].value == id);
#else
    CHECK(RunData[timer].value == -totalmoves);
#endif
    ProcessChannels();
    CleanRunRecs();
    CHECK(RunData[NewRun].next == -1 && RunData[timer].value == -1);
}

static void checkKey(short link) {
    short head = HeadRun();
    short ch = AllocChannel(0);
    short run;
    sector[1].lotag = head + 1;
    PlayerList[1].nSprite = 2;
    sprite[2].x = 100000;
    sprite[2].y = -230000;
    sprite[2].sectnum = 1;
    AddRunRec(channel[ch].run, BuildSwPressSector(ch, link, 1, 0x30));
    ChangeChannel(ch, 0);
    ProcessChannels();
    run = RunData[head].next;
    CHECK(run >= 0 && RunData[run].function == 5);
    PlayerList[1].keys = 0x10;
    SignalRun(head, 0x40001);
    CHECK(channel[ch].value == 0 && messages == 1 && sounds == 1);
    CHECK(lastX == 100000 && lastY == -230000 && lastZ == 0 && lastSector == 1);
    PlayerList[1].keys = 0x70;
    SignalRun(head, 0x40001);
    CHECK(channel[ch].value == 1 && messages == 1 && sounds == 1);
    ProcessChannels();
    CHECK(RunData[run].value == -totalmoves);
}

static void checkWall(short link) {
    short head = HeadRun();
    short ch = AllocChannel(0);
    short run;
    wall[2].lotag = head + 1;
    wall[2].x = -81400;
    wall[2].y = 256;
    AddRunRec(channel[ch].run, BuildSwPressWall(ch, link, 2));
    ReadyChannel(ch);
    ProcessChannels();
    run = RunData[head].next;
    CHECK(run >= 0 && RunData[run].function == 6);
    SignalRun(head, 0x40000);
    CHECK(channel[ch].value == 1 && RunData[run].value == -totalmoves);
    CHECK(sounds == 2 && lastX == -81400 && lastY == 256 && !lastZ && !lastSector);
    ProcessChannels();
}

static void checkSteps(short link) {
    short head = HeadRun();
    short ch = AllocChannel(0);
    sector[0].lotag = head + 1;
    sector[0].wallptr = 2;
    sector[0].floorz = -1024;
    AddRunRec(channel[ch].run, BuildSwStepOn(ch, link, 0));
    ChangeChannel(ch, 0);
    ProcessChannels();
    SignalRun(head, 0x50000);
    CHECK(channel[ch].value == 1 && sounds == 3);
    CHECK(lastX == -81400 && lastY == 256 && lastZ == -1024 && !lastSector);
    ProcessChannels();

    ch = AllocChannel(0);
    AddRunRec(channel[ch].run, BuildSwNotOnPause(ch, link, 0, 8));
    ReadyChannel(ch);
    ProcessChannels();
    ExecObjects();
    CHECK(channel[ch].value == 0);
    SignalRun(head, 0x50000);
    ExecObjects();
    CHECK(channel[ch].value == 0);
    ExecObjects();
    CHECK(channel[ch].value == 1);
    ProcessChannels();
    CleanRunRecs();
    CHECK(RunData[NewRun].next == -1);
}

static int explosions;

static void observeExplosion(int message, int damage, int run) {
    CHECK(message == 0xa0000 && damage == 0 && RunData[run].nVal == 9);
    CHECK(nRadialSpr == 1 && nRadialOwner == 7 && funclist.radialDepth == 1);
    CHECK(nDamageRadius == 10 && nRadialDamage == 92);
    explosions++;
}

static void checkExplosion(void) {
    short run;
    funclist.handlers[0] = observeExplosion;
    sprite[1].owner = 7;
    run = AddRunRec(NewRun, 9);
    RadialDamageEnemy(1, 23, 0);
    CHECK(!explosions && nRadialSpr == -1);
    RadialDamageEnemy(1, 23, 10);
    CHECK(explosions == 1 && nRadialSpr == -1 && !funclist.radialDepth);
    SubRunRec(run);
    RadialDamageEnemy(1, 23, 10);
    CHECK(explosions == 1);
    CleanRunRecs();
    CHECK(RunData[NewRun].next == -1);
}

/* Visit live entries around a pair of stale records, including the
 * most negative high word. Unlinking one must preserve the next link. */
static int visits;

static void observeTick(int message, int damage, int run) {
    CHECK(message == 0x20000 && !damage);
    CHECK(RunData[run].nVal == (visits & 1 ? 5 : 9));
    visits++;
}

static void checkCleanup(void) {
    short count = RunCount;
    short last, first, stale, marked;
    funclist.handlers[7] = observeTick;
    last = AddRunRec(NewRun, 0x70005);
    stale = AddRunRec(NewRun, 0x70006);
    marked = AddRunRec(NewRun, 0x70007);
    first = AddRunRec(NewRun, 0x70009);
    RunData[stale].value = (int)0x80000001UL;
    SubRunRec(marked);
    ExecObjects();
    CHECK(visits == 2 && RunCount == count - 4);
    CleanRunRecs();
    CHECK(RunCount == count - 2);
    CHECK(RunData[NewRun].next == first && RunData[first].next == last);
    CHECK(RunData[last].prev == first && RunData[last].next == -1);
    CHECK(RunData[stale].value == -1 && RunData[marked].value == -1);
    ExecObjects();
    CHECK(visits == 4);
    SubRunRec(first);
    SubRunRec(last);
    CleanRunRecs();
    CHECK(RunCount == count && RunData[NewRun].next == -1);
}

/* Keep the geometry callbacks strict. Equal horizontal distance still
 * reaches ksqrt, and cansee sees the temporary collision mask. */
static int roots, rays, kicks;
static long visible;

int ksqrt(int squared) {
    roots++;
    if (!squared) return 0;
    if (squared == 100) return 10;
    CHECK(squared == 25);
    return 5;
}

long cansee(long x1, long y1, long z1, short sect1,
            long x2, long y2, long z2, short sect2) {
    CHECK(x1 == -900 && y1 == 1800 && z1 == -2512 && sect1 == 1);
    CHECK(x2 == -132 && y2 == 776 && z2 == 30768 && sect2 == 0);
    CHECK(sprite[0].cstat == 0x101);
    rays++;
    return visible;
}

short GetMyAngle(int dx, int dy) {
    CHECK((dx == 3 && dy == -4) || (!dx && !dy));
    kicks++;
    return 1792;
}

static void checkRadius(void) {
    spritetype *target = &sprite[0];
    spritetype *blast = &sprite[1];
    nRadialSpr = 1;
    nRadialOwner = 0;
    nRadialDamage = 42;
    nDamageRadius = 10;
    blast->x = -900;
    blast->y = 1800;
    blast->z = -2000;
    blast->sectnum = 1;
    blast->cstat = 0x101;
    target->sectnum = 0;
    target->x = -132;
    target->y = 776;
    target->z = 38960;
    target->statnum = 101;
    target->cstat = 0x801;
    CHECK(!CheckRadialDamage(1) && !CheckRadialDamage(0));
    target->statnum = 100;
    target->cstat = 0x800;
    CHECK(!CheckRadialDamage(0));
    target->cstat = 0x801;
    blast->statnum = 1024;
    CHECK(!CheckRadialDamage(0));
    blast->statnum = 99;
    target->statnum = 1024;
    CHECK(!CheckRadialDamage(0));
    target->statnum = 100;
    target->z += 4096;
    CHECK(!CheckRadialDamage(0));
    target->z -= 4096;
    target->x = blast->x - 11 * 256;
    CHECK(!CheckRadialDamage(0));
    target->x = blast->x - 6 * 256;
    target->y = blast->y + 11 * 256;
    CHECK(!CheckRadialDamage(0));
    CHECK(!roots && !rays && !kicks);
    target->y = blast->y + 8 * 256;
    CHECK(!CheckRadialDamage(0));
    CHECK(roots == 1 && !rays && target->cstat == 0x801);

    target->x = -132;
    target->y = 776;
    visible = 0x10000;
    CHECK(!CheckRadialDamage(0));
    CHECK(rays == 1 && target->cstat == 0x801);
    visible = 1;
    nRadialDamage = -4;
    CHECK(!CheckRadialDamage(0));
    nRadialDamage = 41;
    CHECK(CheckRadialDamage(0) == 20 && !kicks && !target->zvel);
    CHECK(rays == 3 && target->cstat == 0x801);
    nRadialDamage = 42;
    sintable[256] = 9;
    sintable[1792] = -17;
    target->xvel = 32760;
    target->yvel = -32750;
    target->zvel = -3200;
    CHECK(CheckRadialDamage(0) == 21 && rays == 4 && kicks == 1);
    CHECK(target->xvel == -32753 && target->yvel == 32741);
    CHECK(target->zvel == -3584 && target->cstat == 0x801);

    nRadialOwner = 2;
    target->statnum = 150;
    target->cstat = 0x100;
    target->zvel = 1;
    visible = 0;
    CHECK(!CheckRadialDamage(0) && rays == 5 && kicks == 1);
    target->statnum++;
    CHECK(CheckRadialDamage(0) == 21 && kicks == 2);
    CHECK(target->zvel == -503 && target->cstat == 0x100);
    target->x = blast->x;
    target->y = blast->y;
    nRadialDamage = 65541;
    CHECK(CheckRadialDamage(0) == 32767 && kicks == 3);
    CHECK(target->zvel == -623 && rays == 5 && target->cstat == 0x100);
    nRadialSpr = -1;
}

int main(void) {
    short link, ch;
    int i;
    start();
    link = BuildLink(2, 1, -1);
    CHECK(link == 1023 && LinkMap[link][0] == 1);
    for (i = 1; i < 8; i++) CHECK(LinkMap[link][i] == -1);
    ch = AllocChannel(0);
    CHECK(ch == 0);
    AddRunRec(channel[ch].run, BuildSwReady(ch, link));
    SignalRun(channel[ch].run, 0x30000);
    CHECK(channel[ch].value == 1 && channel[ch].flags == 2);
    ProcessChannels();
    CHECK(channel[ch].flags == 0 && ChannelList == -1);
    checkTimers(link);
    checkKey(link);
    checkWall(link);
    checkSteps(link);
    checkExplosion();
    checkCleanup();
    checkRadius();
    puts("Switches, run lists and radial damage passed");
    return 0;
}
