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
short nSwitchSound;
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
    puts("Switches and run lists passed");
    return 0;
}
