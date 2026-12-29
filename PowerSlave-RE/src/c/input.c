/* September calls the external memory routines. Retail expands the
 * Watcom intrinsics from string.h, including the short packet copies. */
#ifdef RELEASE_SEPT
extern void *memcpy(void *dst, const void *src, unsigned len);
extern void *memset(void *dst, int val, unsigned len);
#else
#include <string.h>
#endif
#include "build95.h"
#include "input.h"
#include "net.h"
#include "record.h"
#include "status.h"

extern short bStackNode[INPUT_PLAYERS];
extern short nInputStack;
extern short nTypeStack[INPUT_PLAYERS];
extern unsigned char sInputStack[];
#ifndef RELEASE_SEPT
extern void *pStackPtr;
#endif
extern PlayerInput sLastInput;
extern int nLocalPlayer;
extern unsigned long CONTROL_ButtonState1;
extern unsigned long CONTROL_ButtonState2;
extern unsigned long lLocalButtons;
extern unsigned int nNetMoves;
extern short levelnew;
extern int nNetTime;
extern SyncData sSync;
extern unsigned long lStartupTime;
extern short nTotalPlayers;
extern short bStatus[];
extern short nDoppleSprite[];
extern short nPlayerFloorSprite[];
extern int nNetPlayerCount;
extern short moveframes;
extern short nNetMoveFrames;
extern short bSerialPlay;
extern volatile long totalclock;
extern unsigned char KB_KeyDown[];

extern void CONTROL_ClearButton(int which);
extern unsigned long time(unsigned long *timer);
extern void UpdateSerialInputs(void);
extern void UpdateNetInputs(void);
extern void KB_ClearKeysDown(void);
extern void KB_FlushKeyboardQueue(void);

#define BUTTON(x) (((x) > 31 ? (CONTROL_ButtonState2 >> ((x) - 32)) : \
                    (CONTROL_ButtonState1 >> (x))) & 1)

#ifdef RELEASE_SEPT
void PushInput(void *pInput, short nPlayer, int type) {
    if (!bStackNode[nPlayer]) {
        memcpy(sInputStack + nInputStack * sizeof(PlayerInput), pInput, sizeof(PlayerInput));
        nTypeStack[nInputStack] = nPlayer | type;
        bStackNode[nPlayer] = 1;
        nInputStack++;
    }
}
#else
/* Retail copies 21 bytes at a 32-byte stride, starting 11 bytes before
 * the stack symbol. Do the displacement in the DOS flat address space. */
#define INPUT_PAYLOAD 21
#define INPUT_STRIDE 32
#define INPUT_SKIP (INPUT_STRIDE - INPUT_PAYLOAD)

void PushInput(void *pInput, short nPlayer) {
    if (!bStackNode[nPlayer]) {
        int off = nInputStack * INPUT_STRIDE - INPUT_SKIP;
        memcpy((void *)((unsigned long)sInputStack + off), pInput, INPUT_PAYLOAD);
        nTypeStack[nInputStack] = nPlayer | 0x20;
        bStackNode[nPlayer] = 1;
        nInputStack++;
    }
}
#endif

short PopInput(void *pInput) {
    short nType;
    int off;

    if (!nInputStack) {
        return -1;
    }
    nInputStack--;
#ifdef RELEASE_SEPT
    off = nInputStack * sizeof(PlayerInput);
    memcpy(pInput, sInputStack + off, sizeof(PlayerInput));
#else
    off = nInputStack * INPUT_STRIDE - INPUT_SKIP;
    memcpy(pInput, (void *)((unsigned long)sInputStack + off), INPUT_PAYLOAD);
#endif
    nType = nTypeStack[nInputStack];
    nTypeStack[nInputStack] = 0;
    bStackNode[nType & 0xf] = 0;
    return nType;
}

void InitInput(void) {
    memset(nTypeStack, 0, sizeof(nTypeStack));
    nInputStack = 0;
    memset(bStackNode, 0, sizeof(bStackNode));
#ifndef RELEASE_SEPT
    pStackPtr = sInputStack;
#endif
}

void ClearSpaceBar(short nPlayer) {
#ifdef RELEASE_SEPT
    sPlayerInput[nPlayer].buttons ^= 4;
#else
    sPlayerInput[nPlayer].buttons &= 0xfb;
#endif
    CONTROL_ClearButton(11);
}

void GetLocalInput(void) {
    int i;
    unsigned long pressed;

    for (i = 6; i >= 0; i--) {
        pressed = BUTTON(18 + i);
        if (pressed) {
            break;
        }
    }
    i++;

    if (PlayerList[nLocalPlayer].nHealth) {
        lLocalButtons = (BUTTON(10) << 3) | (BUTTON(9) << 4) |
                        BUTTON(8) | (i << 13);
    } else {
        lLocalButtons = 0;
    }

    lLocalButtons |= BUTTON(11) << 2;
    ExecRecord((unsigned char *)&sPlayerInput[nLocalPlayer], sizeof(PlayerInput));
}

void GetModemInput(void) {
}

#ifdef RELEASE_SEPT
extern int kbhit(void);
extern int getch(void);

void SyncUp(void) {
    short ready[INPUT_PLAYERS];
    unsigned char data[512];
    int i;
    short type, node;
    NetMono("Syncing...\n");
    for (i = 0; i < nTotalPlayers; i++) {
        if (PlayerList[i].someNetVal == -4) {
            NetMonoValue("Sending NET_SYNC to node %d\n", i);
            /* As in the NAK and goodbye calls, the body byte is unspecified. */
            SendToNode(i, 64, data, 1);
            ready[i] = 0;
        } else {
            ready[i] = 1;
        }
    }
    i = nNetPlayerCount;
    NetMonoValue("Waiting for NET_SYNC signal from %d nodes...\n", i);
    while (i) {
        type = GetPacket(data, sizeof(data));
        node = type & 15;
        type &= 0xf0;
        if ((int)type == 64) {
            NetMonoValue("Received NET_SYNC from node %d\n", node);
            if (!ready[node]) {
                i--;
                ready[node] = 1;
            }
        } else if (kbhit() && getch() == 27) {
            break;
        }
    }
}
#endif

void BackupInput(void) {
    memcpy(&sLastInput, &sPlayerInput[nLocalPlayer], sizeof(sLastInput));
}

void SendInput(short nPlayer) {
    short state = PlayerList[nPlayer].someNetVal;
    PlayerInput *pInput = &sPlayerInput[nLocalPlayer];

    if (state == -4) {
        if (!nNetMoves) {
            sSync.level = levelnew;
            sSync.nettime = nNetTime / 1800;
            lStartupTime = time(0);
            sSync.startuptime = lStartupTime;
            SendToNode(nPlayer, 96, &sSync, sizeof(sSync));
        } else {
            SendToNode(nPlayer, 32, pInput, sizeof(PlayerInput));
        }
    }
}

void SendToUnAckd(void) {
    int i;

    for (i = 0; i < nTotalPlayers; i++) {
        if (PlayerList[i].someNetVal != -3 && !(int)(short)(bStatus[i] & 2)) {
            SendInput(i);
        }
    }
}

void LogoffPlayer(short nPlayer) {
#ifndef RELEASE_SEPT
    if (nPlayer == nLocalPlayer) {
        return;
    }
    if (PlayerList[nPlayer].someNetVal == -1) {
        return;
    }
#endif
    memset(&sPlayerInput[nPlayer], 0, sizeof(PlayerInput));
    sprite[PlayerList[nPlayer].nSprite].cstat =
        sprite[nPlayerFloorSprite[nPlayer]].cstat =
        sprite[nDoppleSprite[nPlayer]].cstat = (short)0x8000;
    PlayerList[nPlayer].someNetVal = -1;
    StatusMessage(150, "Player %d has left the game", nPlayer);
#ifndef RELEASE_SEPT
    ClearPlayerInput(&sPlayerInput[nPlayer]);
#endif
    nNetPlayerCount--;
}

#ifndef RELEASE_SEPT
void UpdateInputs(void) {
    nNetMoveFrames = moveframes;
    if (nNetPlayerCount) {
        if (bSerialPlay) {
            UpdateSerialInputs();
        } else {
            UpdateNetInputs();
        }
        nNetMoves++;
        if (!nNetMoves) {
            nNetMoves++;
        }
    }
}
#endif

void faketimerhandler(void) {
}

void ClearAllKeys(void) {
    KB_ClearKeysDown();
    KB_FlushKeyboardQueue();
}

int WaitNoKey(short nSecs, void (*pFunc)(void)) {
    int result = -1;
    long nTotalTime = (long)(nSecs * 120L + (unsigned long)totalclock);

    while (nTotalTime > totalclock) {
        if (pFunc) {
            pFunc();
        }
    }
    return result;
}

int WaitAnyKey(short nSecs) {
    int result = -1;
    long nTotalTime = (long)((unsigned long)totalclock + nSecs * 120L);

    while (nTotalTime > totalclock || nSecs == -1) {
        int i = 0;
        do {
            if (KB_KeyDown[i]) {
                KB_KeyDown[i] = 0;
                return i;
            }
            i++;
        } while (i < 106);
    }
    return result;
}
