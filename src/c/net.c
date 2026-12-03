extern void *memset(void *dst, int c, unsigned int n);
extern void SendToNode(int node, int cmd, void *data, int len);
extern void UpdateInputs(void);
extern void LogoffPlayer(int nPlayer);
extern void StatusMessage(int time, const char *fmt, ...);
extern void HangUp(void);

extern int __cdecl hmiNETNOWGetHeader(void *hdr, unsigned short len, void *node);
extern int __cdecl hmiNETNOWGetBlock(void *hdr, void *buf, unsigned short len);
extern int __cdecl hmiNETNOWPostListen(void);
extern int __cdecl hmiNETNOWUnInitSystem(void);

typedef struct {
    unsigned char raw[64];
} Player64;

extern short bSendBye;
extern int nLocalPlayer;
extern Player64 PlayerList[];
extern short nTotalPlayers;
extern int nNetPlayerCount;
extern short bSerialPlay;
extern short bModemPlay;
extern short bFirstNetMove;
extern short levelnew;
extern long totalclock;
extern long lCommStartTime;
extern short nPacketProbs;
extern short bNetInitted;

void SendACK(short node, int val) {
    int buf[25];
    buf[0] = val;
    SendToNode(node, 0x80, buf, 4);
}

void SendGoodbye(void) {
    bSendBye = 1;
    UpdateInputs();
}

void AbortNetworkPlay(void) {
    int i;
    for (i = 0; i < nTotalPlayers; i++) {
        if (i != nLocalPlayer && *(short *)&PlayerList[i].raw[10] == -4) {
            LogoffPlayer((short)i);
            *(short *)&PlayerList[i].raw[10] = -1;
        }
    }
    nNetPlayerCount = 0;
    StatusMessage(500, "NETWORK PLAY ABORTED!");
    if (bSerialPlay) {
        if (bModemPlay) {
            HangUp();
        }
        nTotalPlayers = 1;
    }
    if (bFirstNetMove) {
        levelnew = 1;
        bFirstNetMove = 0;
    }
}

void ClearPlayerInput(unsigned char *inp) {
    memset(inp, 0, 0x20);
    inp[0xf] = 0xff;
    *(short *)(inp + 0xc) = -1;
}

void ResetCommTimeout(void) {
    lCommStartTime = totalclock;
    nPacketProbs = 0;
}

int GetHeader(void *hdr, unsigned short len, void *node) {
    return hmiNETNOWGetHeader(hdr, len, node);
}

int GetBlock(void *hdr, void *buf, unsigned short len) {
    hmiNETNOWGetBlock(hdr, buf, len);
    return 1;
}

void GetExtraPackets(void) {
    unsigned char hdr[12];
    int node;
    while ((short)GetHeader(hdr, 10, &node) != 0) {
        hmiNETNOWPostListen();
    }
}

void UnInitNet(void) {
    if (bNetInitted != 0) {
        hmiNETNOWUnInitSystem();
        bNetInitted = 0;
    }
}
