#include <string.h>

typedef struct {
    short nHealth;
    short field_02;
    short field_04;
    short nSprite;
    short field_08;
    short someNetVal;
    char pad[52];
} Player;

typedef struct {
    short cstat_pad[6];
    short cstat;
    char pad[29];
} SpriteCstat;

typedef struct {
    char pad0[10];
    unsigned char buttons;
    char pad1[21];
} PlayerInput;

typedef struct {
    short level;
    short nettime;
    int startuptime;
} SyncData;

extern short bStackNode[];
extern short nInputStack;
extern short nTypeStack[];
extern char sInputStack[];
extern void *pStackPtr;
extern PlayerInput sPlayerInput[];
extern PlayerInput sLastInput;
extern Player PlayerList[];
extern int nLocalPlayer;
extern int CONTROL_ButtonState1;
extern int CONTROL_ButtonState2;
extern int lLocalButtons;
extern int nNetMoves;
extern short levelnew;
extern int nNetTime;
extern SyncData sSync;
extern int lStartupTime;
extern short nTotalPlayers;
extern short bStatus[];
extern short nDoppleSprite[];
extern short nPlayerFloorSprite[];
extern SpriteCstat sprite[];
extern int nNetPlayerCount;
extern short moveframes;
extern short nNetMoveFrames;
extern short bSerialPlay;
extern volatile int totalclock;
extern unsigned char KB_KeyDown[];

extern void CONTROL_ClearButton(int which);
extern void ExecRecord(void *buf, int len);
extern int time(void *t);
extern void SendToNode(int node, int a, int b, void *data);
extern int StatusMessage(int duration, const char *fmt, ...);
extern void ClearPlayerInput(void *buf);
extern void UpdateSerialInputs(void);
extern void UpdateNetInputs(void);
extern void KB_ClearKeysDown(void);
extern void KB_FlushKeyboardQueue(void);

#define BUTTON(x) (((x) > 31 ? (CONTROL_ButtonState2 >> ((x) - 32)) : (CONTROL_ButtonState1 >> (x))) & 1)

void PushInput(void *pInput, short nPlayer) {
    if (!bStackNode[nPlayer]) {
        int off = nInputStack * 32 - 11;
        memcpy(sInputStack + off, pInput, 21);
        nTypeStack[nInputStack] = nPlayer | 0x20;
        bStackNode[nPlayer] = 1;
        nInputStack++;
    }
}

short PopInput(void *pInput) {
    short nType;
    int off;
    if (!nInputStack) {
        return -1;
    }
    nInputStack--;
    off = nInputStack * 32 - 11;
    memcpy(pInput, sInputStack + off, 21);
    nType = nTypeStack[nInputStack];
    nTypeStack[nInputStack] = 0;
    bStackNode[nType & 0xf] = 0;
    return nType;
}

void InitInput(void) {
    memset(nTypeStack, 0, 16);
    nInputStack = 0;
    memset(bStackNode, 0, 16);
    pStackPtr = sInputStack;
}

void ClearSpaceBar(short nPlayer) {
    sPlayerInput[nPlayer].buttons &= 0xfb;
    CONTROL_ClearButton(11);
}

void GetLocalInput(void) {
    int i;
    for (i = 6; i >= 0; i--) {
        if (BUTTON(18 + i)) {
            break;
        }
    }
    i++;

    if (PlayerList[nLocalPlayer].nHealth) {
        lLocalButtons = (BUTTON(9) << 4) | (BUTTON(10) << 3) | (BUTTON(8) << 0) | (i << 13);
    } else {
        lLocalButtons = 0;
    }

    lLocalButtons |= BUTTON(11) << 2;
    ExecRecord(&sPlayerInput[nLocalPlayer], 32);
}

void GetModemInput(void) {
}

void BackupInput(void) {
    memcpy(&sLastInput, &sPlayerInput[nLocalPlayer], 32);
}

void SendInput(short nPlayer) {
    void *pInput = &sPlayerInput[nLocalPlayer];
    if (PlayerList[nPlayer].someNetVal == -4) {
        if (!nNetMoves) {
            sSync.level = levelnew;
            sSync.nettime = nNetTime / 1800;
            lStartupTime = time(0);
            sSync.startuptime = lStartupTime;
            SendToNode(nPlayer, 96, 8, &sSync);
        } else {
            SendToNode(nPlayer, 32, 32, pInput);
        }
    }
}

void SendToUnAckd(void) {
    short i;
    for (i = 0; i < nTotalPlayers; i++) {
        if (PlayerList[i].someNetVal != -3 && !(bStatus[i] & 2)) {
            SendInput(i);
        }
    }
}

void LogoffPlayer(short nPlayer) {
    if (nPlayer == nLocalPlayer) {
        return;
    }
    if (PlayerList[nPlayer].someNetVal == -1) {
        return;
    }

    memset(&sPlayerInput[nPlayer], 0, 32);
    sprite[nDoppleSprite[nPlayer]].cstat = (short)0x8000;
    sprite[nPlayerFloorSprite[nPlayer]].cstat = (short)0x8000;
    sprite[PlayerList[nPlayer].nSprite].cstat = (short)0x8000;
    PlayerList[nPlayer].someNetVal = -1;
    StatusMessage(150, "Player %d has left the game", nPlayer);
    ClearPlayerInput(&sPlayerInput[nPlayer]);
    nNetPlayerCount--;
}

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

void faketimerhandler(void) {
}

void ClearAllKeys(void) {
    KB_ClearKeysDown();
    KB_FlushKeyboardQueue();
}

int WaitNoKey(short nSecs, void (*pFunc)(void)) {
    int nTotalTime = nSecs * 120 + totalclock;
    while (nTotalTime > totalclock) {
        if (pFunc) {
            pFunc();
        }
    }
    return -1;
}

int WaitAnyKey(short nSecs) {
    int nTotalTime = totalclock + nSecs * 120;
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
    return -1;
}
