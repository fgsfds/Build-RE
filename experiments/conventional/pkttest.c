/* Synthetic input, network and recording integration. No packets
 * leave this program. The transport and hardware callbacks are test doubles. */
#include <stdarg.h>
#include <string.h>
#include "build95.h"
#include "input.h"
#include "net.h"
#include "record.h"
#include "save.h"
#include "status.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

Player PlayerList[INPUT_PLAYERS];
PlayerInput sPlayerInput[INPUT_PLAYERS], sLastInput;
spritetype sprite[3];
short bStackNode[INPUT_PLAYERS], nTypeStack[INPUT_PLAYERS], nInputStack;
unsigned char sInputStack[INPUT_PLAYERS * sizeof(PlayerInput)];
void *pStackPtr;
int nLocalPlayer;
unsigned long CONTROL_ButtonState1, CONTROL_ButtonState2, lLocalButtons;
unsigned int nNetMoves;
short levelnew, nTotalPlayers;
int nNetTime, nNetPlayerCount;
SyncData sSync;
unsigned long lStartupTime;
short bStatus[INPUT_PLAYERS], nDoppleSprite[INPUT_PLAYERS], nPlayerFloorSprite[INPUT_PLAYERS];
short moveframes, nNetMoveFrames, bSerialPlay, bSendBye, bModemPlay, bFirstNetMove;
short nPacketProbs, bNetInitted;
volatile long totalclock;
long lCommStartTime;
volatile unsigned char KB_KeyDown[128];
extern short record_mode;
extern int record_index, record_limit;
extern unsigned char record_buffer[RECORD_SIZE];

static int messages, sent, updates, serial, hangups, keys, flushed;
static int lastNode, lastCommand, lastSize;
static unsigned char payload[sizeof(PlayerInput)];

short bDone, nHostNode, nNodes, wConsoleNode, nLastSize, nLastType;
#ifdef RELEASE_SEPT
struct { short node, misses; } nLastNode;
#else
short nLastNode;
#endif
unsigned char cLastData[512], RecData[512];

static unsigned char incoming[10], body[32];
static int headers, blocks, listens, pending, sendFailures;
static int queries, backgrounds, discovery, shutdowns, initialized, debugLines, monoLines;
static const char *waitingFor;
static int protocol, found;

static unsigned short word(unsigned char *p) {
    return p[0] + (p[1] << 8);
}

static unsigned short packetSum(unsigned char *data, int len) {
    unsigned int value = 0;
    int i;
    for (i = 0; i < len; i++) {
        unsigned int b = data[i];
#ifndef RELEASE_SEPT
        b |= 1;
#endif
        value ^= b << ((len - i - 1) % 8);
    }
    return (unsigned short)value;
}

int __cdecl hmiNETNOWSendData(void *h, unsigned long size, void *data,
                             unsigned long n, unsigned long node) {
    unsigned char *hdr = h;
    int len = word(hdr + 6);
    CHECK(size == 10 && hdr[4] == hdr[5]);
    CHECK(node > 0 && node < nTotalPlayers);
    CHECK(len > 0 && len <= (int)sizeof(payload));
#ifdef RELEASE_SEPT
    CHECK(n == 32);
#else
    CHECK(n == len);
#endif
    CHECK(word(hdr + 8) == packetSum(data, len));
    if (sendFailures) {
        sendFailures--;
        return 0;
    }
    lastNode = node;
    lastCommand = hdr[4] - wConsoleNode;
    lastSize = len;
    memcpy(payload, data, len);
    sent++;
    return 1;
}

int __cdecl hmiNETNOWGetHeader(void *h, unsigned long len, unsigned char **node) {
    CHECK(len == sizeof(incoming));
    headers++;
    if (!pending) {
        totalclock += 121;
        return 0;
    }
    pending--;
    memcpy(h, incoming, len);
    *node = body;
    return 1;
}

void __cdecl hmiNETNOWGetBlock(void *h, void *p, unsigned long len) {
    CHECK(h == body && len <= sizeof(body));
    memcpy(p, body, len);
    blocks++;
}

int __cdecl hmiNETNOWPostListen(void) {
    listens++;
    return 1;
}

int __cdecl hmiNETNOWInitSystem(unsigned long nodes) {
    CHECK(nodes == nNodes);
    initialized++;
    return 0;
}

int __cdecl hmiNETNOWGetNetworkType(void) { return protocol; }
int __cdecl hmiNETNOWGetConsoleNode(void) { return 1; }

int __cdecl hmiNETNOWFindNodes(unsigned long nodes) {
    CHECK(nodes == nNodes);
    discovery++;
    return found;
}

int __cdecl hmiNETNOWUnInitSystem(void) {
    shutdowns++;
    return 0;
}

int MonoOut(const char *fmt) {
    CHECK(fmt && *fmt);
    monoLines++;
    return 0;
}

void DebugOut(const char *fmt, ...) {
    CHECK(fmt && *fmt);
    debugLines++;
}

int printf(const char *fmt, ...) {
    CHECK(!strcmp(fmt, "Attempting to locate %d other nodes...\n"));
    return 0;
}

void bail2dos(const char *fmt, ...) { exit(2); }

int Query(int count, int flags, ...) {
    va_list args;
    CHECK(count == 2 && !flags && waitingFor);
    va_start(args, flags);
    CHECK(!strcmp(va_arg(args, const char *), waitingFor));
    CHECK(!strcmp(va_arg(args, const char *), "Press ESC to abort multiplayer"));
    va_end(args);
    queries++;
    return 0;
}

void RefreshBackground(void) { backgrounds++; }

#ifdef RELEASE_SEPT
static int nextByte;

int CharsInBuffer(void) { return 14 - nextByte; }
int Serial_Read(void) {
    int i = nextByte++;
    CHECK(i >= 0 && i < 14);
    return i < 10 ? incoming[i] : body[i - 10];
}
void CharToBuff(int ch) { exit(2); }
void SendBuff(void) { exit(2); }
void Close_Serial(void) { exit(2); }
int kbhit(void) { exit(2); return 0; }
int getch(void) { exit(2); return 0; }
#endif

unsigned long time(unsigned long *timer) {
    CHECK(!timer);
    return 123456UL;
}

void StatusMessage(short timer, const char *fmt, ...) {
    if (timer == 150) {
        CHECK(!strcmp(fmt, "Player %d has left the game"));
    } else {
        CHECK(timer == 500 && !strcmp(fmt, "Aborting network play"));
    }
    messages++;
}

void CONTROL_ClearButton(int button) { CHECK(button == 11); }
void KB_ClearKeysDown(void) { keys++; }
void KB_FlushKeyboardQueue(void) { CHECK(keys == 1); flushed++; }
void UpdateSerialInputs(void) { serial++; }
void UpdateNetInputs(void) { updates++; }
void HangUp(void) { hangups++; }
int savegame(short slot) { exit(2); return 0; }
static void tick(void) { totalclock += 60; }

static void testStack(void) {
    unsigned char src[32], dst[32];
#ifndef RELEASE_SEPT
    int i;
#endif

    InitInput();
#ifdef RELEASE_SEPT
    memset(src, 0x3c, sizeof(src));
    PushInput(src, 2, 0x40);
    PushInput(src, 2, 0x40);
    CHECK(nInputStack == 1 && bStackNode[2]);
    CHECK(PopInput(dst) == 0x42 && !memcmp(src, dst, 32));
    CHECK(!nInputStack && !bStackNode[2] && PopInput(dst) == -1);
#else
    CHECK(pStackPtr == sInputStack && PopInput(dst) == -1);
    /* Simulate one outstanding packet. Retail slot zero begins before
     * the public stack symbol and requires the original surrounding BSS. */
    nInputStack = 1;
    for (i = 0; i < 32; i++) {
        src[i] = (unsigned char)(i + 1);
    }
    memset(dst, 0xaa, sizeof(dst));
    PushInput(src, 2);
    PushInput(src, 2);
    CHECK(nInputStack == 2 && bStackNode[2] && nTypeStack[1] == 0x22);
    CHECK(!memcmp(sInputStack + 21, src, 21));
    CHECK(PopInput(dst) == 0x22 && !memcmp(src, dst, 21) && dst[21] == 0xaa);
    CHECK(nInputStack == 1 && !bStackNode[2] && !nTypeStack[1]);
    InitInput();
#endif
}

static void testControls(void) {
    PlayerInput *p = &sPlayerInput[0];

#ifndef RELEASE_SEPT
    ClearPlayerInput(p);
    CHECK(p->nItem == -1 && p->nTarget == -1 && !p->moveNumber);
#endif
    p->buttons = 0xff;
    ClearSpaceBar(0);
    CHECK(p->buttons == 0xfb);
    p->moveNumber = 0x12345678UL;
    BackupInput();
    CHECK(!memcmp(p, &sLastInput, sizeof(*p)));

    PlayerList[0].nHealth = 100;
    CONTROL_ButtonState1 = (1UL << 24) | (1UL << 18) | (15UL << 8);
    record_mode = RECORD_WRITING;
    record_index = 0;
    GetLocalInput();
    CHECK(lLocalButtons == 0xe01d && record_index == 32);
    CHECK(!memcmp(record_buffer, p, sizeof(*p)));
    PlayerList[0].nHealth = 0;
    memset(p, 0, sizeof(*p));
    record_mode = RECORD_READING;
    record_limit = 32;
    record_index = 0;
    GetLocalInput();
    CHECK(lLocalButtons == 4 && record_index == 32);
    CHECK(!memcmp(p, &sLastInput, sizeof(*p)));
    record_mode = RECORD_CLOSED;

    CHECK(WaitNoKey(1, tick) == -1 && totalclock == 120);
    CHECK(WaitAnyKey(0) == -1);
    KB_KeyDown[105] = 1;
    CHECK(WaitAnyKey(1) == 105 && !KB_KeyDown[105]);
    ClearAllKeys();
    CHECK(keys == 1 && flushed == 1);
}

static void testPackets(void) {
    int ack = 0x4321;

    nTotalPlayers = 3;
    PlayerList[1].someNetVal = -4;
    PlayerList[2].someNetVal = -4;
    bStatus[2] = 2;
    levelnew = 17;
    nNetTime = 3600;
    sendFailures = 2;
    SendToUnAckd();
    CHECK(!sendFailures);
    CHECK(sent == 1 && lastNode == 1 && lastCommand == 0x60 && lastSize == 8);
    CHECK(sSync.level == 17 && sSync.nettime == 2 && sSync.startuptime == 123456UL);
    CHECK(!memcmp(payload, &sSync, sizeof(sSync)));
    nNetMoves = 1;
    SendInput(2);
    CHECK(sent == 2 && lastNode == 2 && lastCommand == 0x20 && lastSize == 32);
    CHECK(!memcmp(payload, sPlayerInput, sizeof(PlayerInput)));
    CHECK(nLastSize == 32 && nLastType == 0x20 && !memcmp(cLastData, payload, 32));
    SendACK(1, ack);
    CHECK(sent == 3 && lastNode == 1 && lastCommand == 0x80 && lastSize == 4);
    CHECK(!memcmp(payload, &ack, sizeof(ack)));
#ifdef RELEASE_SEPT
    CHECK(nLastNode.node == 1 && !memcmp(cLastData, &ack, 4));
#else
    CHECK(nLastNode == 1 && !memcmp(cLastData, sPlayerInput, sizeof(PlayerInput)));
    nNetPlayerCount = 1;
    moveframes = 11;
    nNetMoves = ~0U;
    SendGoodbye();
    CHECK(bSendBye && updates == 1 && nNetMoves == 1 && nNetMoveFrames == 11);
    bSerialPlay = bModemPlay = bFirstNetMove = 1;
    UpdateInputs();
    CHECK(serial == 1 && nNetMoves == 2);

    PlayerList[2].someNetVal = -3;
    PlayerList[1].nSprite = 2;
    nPlayerFloorSprite[1] = 1;
    LogoffPlayer(0);
    CHECK(messages == 0 && nNetPlayerCount == 1);
    AbortNetworkPlay();
    CHECK(messages == 2 && hangups == 1 && !nNetPlayerCount && nTotalPlayers == 1);
    CHECK(!bFirstNetMove && levelnew == 1 && PlayerList[1].someNetVal == -1);
    CHECK(sPlayerInput[1].nTarget == -1 && sPlayerInput[1].nItem == -1);
    CHECK(sprite[0].cstat == (short)0x8000 && sprite[1].cstat == sprite[0].cstat);
    CHECK(sprite[2].cstat == sprite[0].cstat);
    LogoffPlayer(1);
    CHECK(messages == 2 && !nNetPlayerCount);
#endif
}

static void testDiagnostics(void) {
    memset(RecData, '1', sizeof(RecData));
    RecData[1] = 255;
    RecData[500] = '0';
    DumpRecData();
    CHECK(bDone && monoLines == 520);
    DumpHexData(RecData, 33);
    CHECK(debugLines == 35);
}

static void testInit(void) {
    found = 1;
    protocol = 4;
#ifdef RELEASE_EU
    nLocalPlayer = 7;
    CHECK(InitNet(0, 1) && bNetInitted && nLocalPlayer == 7);
    CHECK(!initialized && !discovery);
    bNetInitted = 0;
#endif
    CHECK(InitNet(0, 2) && bNetInitted && nNodes == 2);
    CHECK(nLocalPlayer == 1 && wConsoleNode == 1 && discovery == 1 && initialized == 1);
    UnInitNet();
    UnInitNet();
    CHECK(!bNetInitted && shutdowns == 1);
    nLocalPlayer = wConsoleNode = bFirstNetMove = 0;
}

static void testReceive(void) {
    unsigned int result = 0;
    unsigned short sum;
    body[0] = 2;
    body[1] = 5;
    body[2] = 0;
    body[3] = 254;
    sum = GetChecksum(body, 4);
#ifdef RELEASE_SEPT
    CHECK(sum == 250);
#else
    CHECK(sum == 241);
#endif
    incoming[4] = incoming[5] = 0x21;
    incoming[6] = 4;
    incoming[8] = (unsigned char)sum;
    nTotalPlayers = 2;
    pending = 1;
#ifdef RELEASE_SEPT
    CHECK(GetPacket(&result, 4) == 0x21 && !memcmp(&result, body, 4));
    CHECK(!pending && headers == 1 && blocks == 1 && !listens);
    bSerialPlay = 1;
    result = 0;
    CHECK(GetPacket(&result, 4) == 0x21 && !memcmp(&result, body, 4));
    CHECK(nextByte == 14 && headers == 1 && blocks == 1);
    bSerialPlay = 0;
    nLastNode.misses = 4;
    waitingFor = "Waiting for player...";
    CHECK(GetPacket(&result, 4) == -1);
    CHECK(nLastNode.misses == 5 && queries == 1 && backgrounds == 1);
    /* No remote peers and no interaction with the keyboard or serial port. */
    SyncUp();
    CHECK(!sent && !pending);
#else
    CHECK(MyGetPacket(&result, 4) == 0x21 && !memcmp(&result, body, 4));
    CHECK(!pending && headers == 1 && blocks == 1 && !listens);
    pending = 1;
    CHECK(MyGetPacket(&result, 3) == -1 && listens == 1 && blocks == 1);
    incoming[5] = 0x20;
    pending = 1;
    CHECK(MyGetPacket(&result, 4) == -1 && listens == 2 && blocks == 1);
    incoming[5] = 0x21;
    incoming[8] ^= 1;
    pending = 1;
    CHECK(MyGetPacket(&result, 4) == -1 && blocks == 2 && nPacketProbs == 3);
    pending = 2;
    GetExtraPackets();
    CHECK(!pending && listens == 4);
    ResetCommTimeout();
    CHECK(!nPacketProbs && lCommStartTime == totalclock);
    CHECK(MyGetPacket(&result, 4) == -1 && nPacketProbs == 1);

    totalclock = lCommStartTime + 120;
    nPacketProbs = 9;
    waitingFor = "Waiting for player... 29 sec left";
    CHECK(IncrementPacketProbs() && queries == 1 && backgrounds == 1);
    nHostNode = 1;
    nNetMoves = 1;
    waitingFor = "Waiting for response... 19 sec left";
    CHECK(IncrementPacketProbs() && queries == 2 && backgrounds == 2);
    totalclock = lCommStartTime + 2400;
    waitingFor = "Waiting for response... 0 sec left";
    CHECK(!IncrementPacketProbs() && queries == 3 && backgrounds == 3);
    ResetCommTimeout();
    nHostNode = nNetMoves = 0;
#endif
}

int main(void) {
    testStack();
    testControls();
    testDiagnostics();
    testInit();
    testReceive();
    testPackets();
    puts("Input, packets and recording passed");
    return 0;
}
