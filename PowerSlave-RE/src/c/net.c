#include "build95.h"
#include "input.h"
#include "keyboard.h"
#include "net.h"
#include "status.h"

extern void *memcpy(void *dest, const void *src, unsigned size);
#pragma intrinsic(memcpy)
extern void *memset(void *dst, int c, unsigned int n);
extern int Query(int a, int b, ...);
extern int sprintf(char *buf, const char *fmt, ...);
extern int printf(const char *fmt, ...);
extern void RefreshBackground(void);

extern int __cdecl hmiNETNOWInitSystem(unsigned long nodes);
extern int __cdecl hmiNETNOWUnInitSystem(void);
extern int __cdecl hmiNETNOWGetNetworkType(void);
extern int __cdecl hmiNETNOWFindNodes(unsigned long nodes);
extern int __cdecl hmiNETNOWGetConsoleNode(void);
extern int __cdecl hmiNETNOWSendData(void *hdr, unsigned long headerSize,
                                    void *data, unsigned long size, unsigned long node);
extern int __cdecl hmiNETNOWGetHeader(void *hdr, unsigned long len, unsigned char **node);
extern void __cdecl hmiNETNOWGetBlock(void *hdr, void *buf, unsigned long len);
extern int __cdecl hmiNETNOWPostListen(void);

extern short nTotalPlayers, bSerialPlay, bModemPlay;
extern int nLocalPlayer, nNetPlayerCount;
extern unsigned int nNetMoves;
extern volatile long totalclock;
extern short bDone, nNodes, bNetInitted, wConsoleNode;
extern short nLastType, nLastSize;
extern unsigned char cLastData[512], RecData[512];

#ifdef RELEASE_SEPT
extern int Serial_Read(void);
extern int CharsInBuffer(void);
/* This caller promotes signed bytes. The serial routine consumes AL. */
extern void NetSerialByte(int ch);
#pragma aux NetSerialByte "CharToBuff_";
extern void SendBuff(void);
extern void Close_Serial(void);
extern void NetStatus(short, const char *);
#pragma aux NetStatus "StatusMessage_";
/* The word immediately after nLastNode is private in the September map. */
extern struct { short node, misses; } nLastNode;
#else
extern void HangUp(void);
extern short bSendBye, bFirstNetMove, levelnew, nHostNode, nPacketProbs, nLastNode;
extern long lCommStartTime;
#endif

typedef struct {
    unsigned char transport[4];  /* Reserved for the transport, not initialized here. */
    unsigned char type, copy;
    unsigned short size, check;
} PacketHeader;

typedef char PacketHeaderSize[sizeof(PacketHeader) == 10 ? 1 : -1];

void DumpRecData(void) {
    int x, y;
    unsigned char *p = RecData;
    for (y = 0; y < 8; y++) {
        for (x = 0; x < 64; x++, p++) {
            if ((int)*p == '0') bDone = 1;
            if ((int)*p == 255) NetMonoValue(".", *p);
            else NetMonoValue("%c", *p);
        }
        NetMono("\n");
    }
}

void DumpHexData(unsigned char *data, short len) {
    int col = 0;
    while (len--) {
        DebugOut("%02x", (int)*data++ & 255);
        if (++col == 32) {
            DebugOut("\n");
            col = 0;
        }
    }
    DebugOut("\n");
}

#ifdef RELEASE_SEPT
void SendACK(short node, int val) {
    int buf[25];
    buf[0] = (short)val;
    SendToNode(node, 0x80, buf, 4);
}
#else
void SendACK(short node, int val) {
    int buf[25];
    buf[0] = val;
    SendToNode(node, 0x80, buf, 4);
}
#endif

#ifdef RELEASE_SEPT
/* The early control packets leave their unused body byte unspecified. */
void SendNAK(short node) {
    unsigned char buf[100];
    SendToNode(node, 0x50, buf, 1);
}

void SendGoodbye(short node) {
    unsigned char buf[100];
    if ((int)PlayerList[node].someNetVal == -4)
        SendToNode(node, 0x30, buf, 1);
}
#else
void SendGoodbye(void) {
    bSendBye = 1;
    UpdateInputs();
}
#endif

short GetChecksum(unsigned char *p, short len) {
    short sum = 0;
    while (len--) {
#ifdef RELEASE_SEPT
        sum ^= *p++ << (len & 7);
#else
        int value = *p++;
        value |= 1;
        sum ^= value << (len & 7);
#endif
    }
    return sum;
}

#ifdef RELEASE_SEPT
void AbortNetworkPlay(void) {
    int i;
    for (i = 0; i < nTotalPlayers; i++) {
        if (PlayerList[i].someNetVal == -4) {
            LogoffPlayer((short)i);
            PlayerList[i].someNetVal = -1;
        }
    }
    nNetPlayerCount = 0;
    NetStatus(500, "Aborting network play");
    if (bSerialPlay) {
        Close_Serial();
        bSerialPlay = bModemPlay = 0;
        nTotalPlayers = 1;
    }
}
#else
void AbortNetworkPlay(void) {
    int i;
    for (i = 0; i < nTotalPlayers; i++) {
        if (i != nLocalPlayer && PlayerList[i].someNetVal == -4) {
            LogoffPlayer((short)i);
            PlayerList[i].someNetVal = -1;
        }
    }
    nNetPlayerCount = 0;
    StatusMessage(500, "Aborting network play");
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
#endif

#ifndef RELEASE_SEPT
void ClearPlayerInput(PlayerInput *input) {
    memset(input, 0, sizeof(*input));
    input->nItem = -1;
    input->nTarget = -1;
}

void ResetCommTimeout(void) {
    lCommStartTime = totalclock;
    nPacketProbs = 0;
}

int DoHostTimeoutQuery(void) {
    char buf[100];
    int seconds = 1800;
    if (nNetMoves <= 0) seconds = 3600;
    seconds = (seconds - (totalclock - lCommStartTime)) / 120;
    sprintf(buf, "Waiting for player... %d sec left", seconds);
    Query(2, 0, buf, "Press ESC to abort multiplayer");
    RefreshBackground();
    return seconds > 0;
}

int DoTimeoutQuery(void) {
    char buf[100];
    int seconds = 2400;
    if (nNetMoves <= 0) seconds = 4800;
    seconds = (seconds - (totalclock - lCommStartTime)) / 120;
    sprintf(buf, "Waiting for response... %d sec left", seconds);
    Query(2, 0, buf, "Press ESC to abort multiplayer");
    RefreshBackground();
    return seconds > 0;
}

int IncrementPacketProbs(void) {
    if ((int)++nPacketProbs >= 10) {
        if (nHostNode == nLocalPlayer) return DoHostTimeoutQuery();
        return DoTimeoutQuery();
    }
    return 1;
}
#endif

/* The original transport assumes valid player counts and payload sizes.
 * Keep early, partially filled packets isolated from real transports. */
int SendToNode(short node, short cmd, void *data, short len) {
    short tries = 0;
    short ok;
    PacketHeader hdr;
#ifdef RELEASE_SEPT
    int i;
    unsigned j;
    signed char *p;
    /* September always passes a 32-byte block to HMI. Only len bytes are set. */
    unsigned char buf[32];
#else
    unsigned char buf[512];
#endif
    hdr.type = cmd + wConsoleNode;
    hdr.copy = hdr.type;
    hdr.size = len;
    hdr.check = GetChecksum(data, len);
#ifdef RELEASE_SEPT
    if (!bSerialPlay) {
#endif
        memcpy(buf, data, len);
        do {
#ifdef RELEASE_SEPT
            DebugOut("SendToNode(): sending block data type %d of size %d\n", hdr.type, len);
            ok = hmiNETNOWSendData(&hdr, sizeof(hdr), buf, sizeof(buf), (unsigned short)node);
#else
            ok = hmiNETNOWSendData(&hdr, sizeof(hdr), buf, (unsigned short)len, (unsigned short)node);
#endif
            if ((int)++tries > 1000) {
                AbortNetworkPlay();
                return 0;
            }
        } while (!ok);
#ifdef RELEASE_SEPT
    } else {
        p = (signed char *)&hdr;
        for (j = 0; j < sizeof(hdr); j++) NetSerialByte(*p++);
        SendBuff();
        p = (signed char *)data;
        for (i = 0; i < len; i++) NetSerialByte(*p++);
        SendBuff();
    }
    nLastNode.node = node;
#else
    nLastNode = node;
#endif
    nLastType = cmd;
    nLastSize = len;
#ifndef RELEASE_SEPT
    if ((int)cmd == 0x20)
#endif
        memcpy(cLastData, data, len);
    return 1;
}

#ifdef RELEASE_SEPT
short GetHeader(unsigned char *hdr, short len, unsigned char **node) {
    short result;
    if (!bSerialPlay) {
        result = hmiNETNOWGetHeader(hdr, (unsigned short)len, node);
    } else if (CharsInBuffer() >= len) {
        while (len--) {
            result = Serial_Read();
            *hdr++ = (unsigned char)result;
        }
        result = 1;
    } else {
        result = 0;
    }
    return result;
}

void ClearBlock(void) {
    while (Serial_Read()) { }
}

short GetBlock(void *hdr, unsigned char *buf, short len) {
    short result;
    if (!bSerialPlay) {
        hmiNETNOWGetBlock(hdr, buf, (unsigned short)len);
        result = 1;
    } else if (CharsInBuffer() >= len) {
        while (len--) {
            result = Serial_Read();
            *buf++ = (unsigned char)result;
        }
        result = 1;
    } else {
        result = 0;
    }
    return result;
}

void DoTimeoutQuery(void) {
    Query(2, 0, "Waiting for player...", "Press ESC to abort multiplayer");
    RefreshBackground();
}

short GetPacket(void *data, short capacity) {
    PacketHeader hdr;
    unsigned char *handle;
    short cmd, node, sum, problems;
    long deadline;

    if ((int)nTotalPlayers <= 1) return -2;
    problems = 0;
    for (;;) {
        if ((int)problems > 50) {
            AbortNetworkPlay();
            return -2;
        }
        deadline = totalclock + 120;
        while (!GetHeader((unsigned char *)&hdr, sizeof(hdr), &handle)) {
            if (KB_KeyDown[1] && (int)nLastNode.misses >= 5) {
                KB_KeyDown[1] = 0;
                AbortNetworkPlay();
                return -2;
            }
            if (deadline < totalclock) {
                if ((int)++nLastNode.misses == 5) DoTimeoutQuery();
                return -1;
            }
        }
        nLastNode.misses = 0;
        cmd = hdr.type;
        if (hdr.copy != cmd) {
            if (bSerialPlay) ClearBlock();
            else hmiNETNOWPostListen();
            continue;
        }
        node = cmd & 15;
        if (node >= nTotalPlayers) {
            problems++;
            continue;
        }
        cmd &= 0xf0;
        deadline = totalclock + 120;
        while (!GetBlock(handle, data, (short)hdr.size)) {
            if (deadline < totalclock) SendNAK(node);
        }
        sum = GetChecksum(data, (short)hdr.size);
        if (sum != hdr.check || (int)hdr.size > 500) {
            SendNAK(node);
            problems++;
            continue;
        }
        if (!cmd && (int)hdr.type != 2) {
            problems++;
            continue;
        }
        if ((int)cmd == 0x50) {
            if (!(short)SendToNode(nLastNode.node, nLastType, cLastData, nLastSize)) return -2;
            problems++;
            continue;
        }
        if ((int)cmd == 0x80 && *(unsigned int *)data < nNetMoves) continue;
        return cmd | node;
    }
}
#else
int GetHeader(void *hdr, unsigned short len, unsigned char **node) {
    return hmiNETNOWGetHeader(hdr, len, node);
}

int GetBlock(void *hdr, void *buf, short len) {
    hmiNETNOWGetBlock(hdr, buf, (unsigned short)len);
    return 1;
}

short MyGetPacket(void *data, short capacity) {
    PacketHeader hdr;
    unsigned char *handle;
    short cmd, node, sum;
    long deadline;

    if ((int)nTotalPlayers <= 1) return -2;
    for (;;) {
        deadline = totalclock + 30;
        if (KB_KeyDown[1] && (int)nPacketProbs >= 10) {
            KB_KeyDown[1] = 0;
            AbortNetworkPlay();
            return -2;
        }
        while (!(short)GetHeader(&hdr, sizeof(hdr), &handle)) {
            if (KB_KeyDown[1] && (int)nPacketProbs >= 10) {
                KB_KeyDown[1] = 0;
                AbortNetworkPlay();
                return -2;
            }
            if (deadline < totalclock) {
                if (!IncrementPacketProbs()) AbortNetworkPlay();
                return -1;
            }
        }
        if (hdr.size > capacity) {
            hmiNETNOWPostListen();
            IncrementPacketProbs();
            return -1;
        }
        cmd = hdr.type;
        if (cmd != hdr.copy) {
            hmiNETNOWPostListen();
            IncrementPacketProbs();
            return -1;
        }
        node = cmd & 15;
        if (node >= nTotalPlayers) {
            IncrementPacketProbs();
            return -1;
        }
        cmd &= 0xf0;
        deadline = totalclock + 120;
        while (!(short)GetBlock(handle, data, (short)hdr.size)) {
            if (deadline < totalclock) {
                IncrementPacketProbs();
                goto retry;
            }
        }
        sum = GetChecksum(data, (short)hdr.size);
        if (sum != hdr.check || (int)hdr.size > 500) {
            IncrementPacketProbs();
            return -1;
        }
        if (!cmd) {
            if (nNetMoves > 1 || (int)hdr.type != 2) IncrementPacketProbs();
        } else if ((int)cmd == 0x80 && *(unsigned int *)data < nNetMoves) {
            IncrementPacketProbs();
        } else {
            return cmd | node;
        }
retry:
        continue;
    }
}

void GetExtraPackets(void) {
    unsigned char hdr[12];
    unsigned char *node;
    while ((short)GetHeader(hdr, 10, &node) != 0) {
        hmiNETNOWPostListen();
    }
}
#endif

#ifdef RELEASE_SEPT
void UnInitNet(void) {
    int i;
    if (bNetInitted) {
        for (i = 0; i < nTotalPlayers; i++) SendGoodbye(i);
        hmiNETNOWUnInitSystem();
        bNetInitted = 0;
    }
}
#else
void UnInitNet(void) {
    if (bNetInitted != 0) {
        hmiNETNOWUnInitSystem();
        bNetInitted = 0;
    }
}
#endif

short InitNet(int unused, short nodes) {
    int result;
    nNodes = nodes;
#ifdef RELEASE_EU
    if ((int)nodes == 1) goto ready;
#endif
    result = hmiNETNOWInitSystem((unsigned short)nodes);
    if (result)
        bail2dos("ERROR: NetNOW! could not locate IPX or NetBIOS! (error=%d)\n", result);
    DebugOut("\nNetNOW! system initialized!\n\n");
    switch ((unsigned short)hmiNETNOWGetNetworkType()) {
    case 4:
        NetMono("Network is using a IPX based protocol.\n");
        break;
    case 5:
        NetMono("Network is using a NetBIOS based protocol.\n");
        break;
    }
#ifdef RELEASE_SEPT
    NetMonoValue("\nAttempting to Locate %d Nodes.\n", nNodes);
#else
    printf("Attempting to locate %d other nodes...\n", nNodes - 1);
#endif
    if (hmiNETNOWFindNodes((unsigned short)nNodes)) {
        DebugOut("\n\nLocated all requested nodes!\n");
    } else {
        AbortNetworkPlay();
        hmiNETNOWUnInitSystem();
        DebugOut("\n\nERROR: could not locate the requested nodes.\n");
        return 0;
    }
    NetMono("\n\n");
    wConsoleNode = hmiNETNOWGetConsoleNode();
    nLocalPlayer = wConsoleNode;
#ifdef RELEASE_EU
ready:
#endif
    bNetInitted = 1;
#ifndef RELEASE_SEPT
    nHostNode = 0;
    bFirstNetMove = 1;
#endif
    return 1;
}
