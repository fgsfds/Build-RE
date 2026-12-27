/* Synthetic retail input, network and recording integration. No packets
 * leave this program. The transport and hardware callbacks are test doubles. */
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
unsigned char KB_KeyDown[106];
extern short record_mode;
extern int record_index, record_limit;
extern unsigned char record_buffer[RECORD_SIZE];

static int messages, sent, updates, serial, hangups, keys, flushed;
static int lastNode, lastCommand, lastSize;
static unsigned char payload[sizeof(PlayerInput)];

void SendToNode(int node, int cmd, void *data, int len) {
    CHECK(node > 0 && node < nTotalPlayers);
    CHECK(len > 0 && len <= (int)sizeof(payload));
    lastNode = node;
    lastCommand = cmd;
    lastSize = len;
    memcpy(payload, data, len);
    sent++;
}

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
int __cdecl hmiNETNOWGetHeader(void *h, unsigned short len, void *node) { exit(2); return 0; }
int __cdecl hmiNETNOWGetBlock(void *h, void *p, unsigned short len) { exit(2); return 0; }
int __cdecl hmiNETNOWPostListen(void) { exit(2); return 0; }
int __cdecl hmiNETNOWUnInitSystem(void) { exit(2); return 0; }

static void tick(void) { totalclock += 60; }

static void testStack(void) {
    unsigned char src[32], dst[32];
    int i;

    InitInput();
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
}

static void testControls(void) {
    PlayerInput *p = &sPlayerInput[0];

    ClearPlayerInput(p);
    CHECK(p->nItem == -1 && p->nTarget == -1 && !p->moveNumber);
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
    SendToUnAckd();
    CHECK(sent == 1 && lastNode == 1 && lastCommand == 0x60 && lastSize == 8);
    CHECK(sSync.level == 17 && sSync.nettime == 2 && sSync.startuptime == 123456UL);
    CHECK(!memcmp(payload, &sSync, sizeof(sSync)));
    nNetMoves = 1;
    SendInput(2);
    CHECK(sent == 2 && lastNode == 2 && lastCommand == 0x20 && lastSize == 32);
    CHECK(!memcmp(payload, sPlayerInput, sizeof(PlayerInput)));
    SendACK(1, ack);
    CHECK(sent == 3 && lastNode == 1 && lastCommand == 0x80 && lastSize == 4);
    CHECK(!memcmp(payload, &ack, sizeof(ack)));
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
}

int main(void) {
    testStack();
    testControls();
    testPackets();
    puts("Input, packets and recording passed");
    return 0;
}
