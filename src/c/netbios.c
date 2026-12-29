#include "hminet.h"
#include "hmiregs.h"

extern char *strcpy(char *dst, const char *src);
extern char *strcat(char *dst, const char *src);
extern unsigned int strlen(const char *s);
extern char *_itoa(int value, char *buffer, int radix);
extern int __cdecl hmiNETBIOSCancelAll(void);
extern int __cdecl hmiNETBIOSAddName(char *szName);
extern int __cdecl hmiNETBIOSDeleteName(char *szName);

typedef struct {
    unsigned char bCardID[6], bReleaseLevel, bReserved1;
    unsigned char bTypeOfAdapter, bOldOrNewParameters;
    unsigned short wReportingPeriodMinutes;
    unsigned short wFrameRejectReceivedCount, wFrameRejectSentCount;
    unsigned short wReceivedDataFrameErrors, wUnsuccessfulTransmissions;
    unsigned long dwGoodTransmissions, dwGoodReceptions;
    unsigned short wRetransmissions, wExhaustedResourceCount;
    unsigned short wT1TimerExpiredCount, wTITimerExpiredCount;
    unsigned char bReserved2[4];
    unsigned short wAvailableNCBS, wMaxNCBSConfigured, wMaxNCBSPossible;
    unsigned short wBufferOrStationBusyCount, wMaxDatagramSize;
    unsigned short wPendingSessions, wMaxSessionsConfigured, wMaxSessionsPossible;
    unsigned short wMaxFrameSize, wNameCount;
    struct {
        unsigned char bName[16], bNameNumber, bNameStatus;
    } sNameTable[20];
} NETBIOSAdapterStatus;

typedef char AdapterStatusSize[sizeof(NETBIOSAdapterStatus) == 420 ? 1 : -1];

#pragma pack(1)
typedef struct {
    unsigned char bCommand, bReturnCode, bLocalSession, bNetworkNameNumber;
    union {
        struct { unsigned char *pData; } sPointer;
        struct { short wOffset, wSegment; } sRealPtr;
    } sPtr;
    unsigned short wLength;
    unsigned char bCallName[16], bName[16];
    unsigned char bReceiveTimeOut, bSendTimeOut;
    unsigned char *pPostFunction;
    unsigned char bAdapter, bCompletionCode;
    unsigned char bReserve[14];
} NETBIOSNCB;

typedef struct {
    unsigned short wFlags, wOffset;
    NETBIOSNCB sNCB;
    NETBIOSNCB *pNCB;
    unsigned char *pHeader;
    unsigned short wHSize;
} NETBIOSListenElem;
#pragma pack()

typedef char NCBSize[sizeof(NETBIOSNCB) == 64 ? 1 : -1];
typedef char ListenElemSize[sizeof(NETBIOSListenElem) == 78 ? 1 : -1];

extern void __cdecl hmiNETBIOSListenForPacket(NETBIOSNCB *sNCB, NETBIOSNCB **pPacket);
/* Private driver storage in the order recorded by Watcom. */
#pragma pack(4)
static struct {
    NETBIOSLocalTarget sNodes[18];
    NETBIOSListenElem pListenElements[24];
    NETBIOSListenElem pSendElements[24];
    NETBIOSNCB sNCBAddName;
    NETNOWNode sNetNOWAddr;
    NETBIOSLocalTarget sNetworkAddr;
    unsigned long wMaxNodes;
    unsigned long wActiveNodes;
    unsigned char *pListenPacket;
    unsigned char *pSendPacket;
    NETBIOSAdapterStatus sAdapterStatus;
    unsigned char *pListenPacketPtr;
    unsigned char *pSendPacketPtr;
    HMIInterrupt sRMIRegs;
    unsigned long wSendSequence;
    unsigned long wConsoleNode;
    unsigned long wListenSegment;
    unsigned long wSendSegment;
    unsigned short wNCBOffset;
} netbios;
#pragma pack()

extern int __cdecl hmiNETBIOSInstalled(void);
extern void __cdecl hmiNETBIOSSendPacket(NETBIOSNCB *sNCB, NETBIOSNCB **pPacket,
                                          void *pHeader, unsigned long wSize);
extern int __cdecl hmiNETBIOSGetAdapterStatus(void);

int __cdecl hmiNETBIOSInitSystem(unsigned long wNodes) {
    unsigned short wSOffset;
    unsigned short wLOffset;
    unsigned wMIndex;
    unsigned wNIndex;
    unsigned wIndex;
    time_t sTimeOfDay;
    char szTempName[18];
    struct tm sTime;

    netbios.wActiveNodes = 0;
    if (!hmiNETNOWAllocateRealMem(0x3600, &netbios.pSendPacketPtr, &netbios.wSendSegment)) {
        return 1;
    }
    if (!hmiNETNOWAllocateRealMem(0x3600, &netbios.pListenPacketPtr, &netbios.wListenSegment)) {
        return 1;
    }
    netbios.wSendSequence = 0;
    netbios.wMaxNodes = wNodes;
    netbios.pSendPacket = netbios.pSendPacketPtr;
    netbios.pListenPacket = netbios.pListenPacketPtr;
    if (!hmiNETBIOSInstalled()) {
        return 2;
    }
    sTimeOfDay = time(0);
    _gmtime(&sTimeOfDay, &sTime);
    wIndex = 0;
    _itoa(sTime.tm_hour, szTempName, 16);
    wIndex += strlen(szTempName);
    _itoa(sTime.tm_min, &szTempName[wIndex], 16);
    /* The DOS binary passes the unsigned character itself as a low-memory
     * address here. The first strlen above takes the string's address. */
    wIndex += strlen((char *)(unsigned long)(unsigned char)szTempName[wIndex]);
    _itoa(sTime.tm_sec, &szTempName[wIndex], 16);
    if (!hmiNETBIOSAddName(szTempName)) {
        return 3;
    }
    hmiNETBIOSGetAdapterStatus();
    if (!hmiNETBIOSDeleteName(szTempName)) {
        return 3;
    }
    memcpy(&netbios.sNetNOWAddr, &netbios.sNetworkAddr, 0x10);
    hmiNETBIOSAddNode(&netbios.sNetNOWAddr);
    wSOffset = 0;
    wLOffset = 0;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        netbios.pSendElements[wIndex].wFlags = 0;
        netbios.pSendElements[wIndex].wOffset = wSOffset;
        netbios.pSendElements[wIndex].pNCB = 0;
        wSOffset += 0x240;
    }
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        netbios.pListenElements[wIndex].wFlags = 0;
        netbios.pListenElements[wIndex].wOffset = wLOffset;
        netbios.pListenElements[wIndex].pNCB = 0;
        if (wIndex < 0xc) {
            netbios.pListenElements[wIndex].sNCB.bCommand = 0xa1;
        } else {
            netbios.pListenElements[wIndex].sNCB.bCommand = 0xa3;
        }
        wLOffset += 0x240;
    }
    memset(&netbios.sNodes[17], 0xff, 6);
    return 0;
}

int __cdecl hmiNETBIOSUnInitSystem(void) {
    hmiNETBIOSCancelAll();
    netbios.pListenPacket = netbios.pListenPacketPtr;
    netbios.wNCBOffset = 0;
    if (!hmiNETBIOSDeleteName((char *)netbios.sNetworkAddr.bNode)) {
        return 3;
    }
    return 1;
}

int __cdecl hmiNETBIOSGetActiveNodes(void) {
    return netbios.wActiveNodes;
}

int __cdecl hmiNETBIOSGetConsoleNode(void) {
    return netbios.wConsoleNode;
}

void __cdecl hmiNETBIOSSortNodes(void) {
    NETBIOSLocalTarget sTemp;
    unsigned wIndex;
    int wSwapFlag;

    do {
        wSwapFlag = 0;
        for (wIndex = 0; wIndex < netbios.wActiveNodes - 1; wIndex++) {
            if (memcmp(&netbios.sNodes[wIndex], &netbios.sNodes[wIndex + 1], 16) < 0) {
                wSwapFlag = 1;
                memcpy(&sTemp, &netbios.sNodes[wIndex], 16);
                memcpy(&netbios.sNodes[wIndex], &netbios.sNodes[wIndex + 1], 16);
                memcpy(&netbios.sNodes[wIndex + 1], &sTemp, 16);
            }
        }
    } while (wSwapFlag);

    for (wIndex = 0; wIndex < netbios.wActiveNodes; wIndex++) {
        if (memcmp(&netbios.sNodes[wIndex], &netbios.sNetworkAddr, 16) == 0) {
            netbios.wConsoleNode = wIndex;
        }
    }
}

int __cdecl hmiNETBIOSGetNetworkAddr(NETNOWNode *sNode) {
    memcpy(sNode, &netbios.sNetworkAddr, 0x10);
    return 1;
}

int __cdecl hmiNETBIOSAddNode(NETNOWNode *sNewNetwork) {
    unsigned wIndex;
    if (netbios.wActiveNodes == 0) {
        memcpy(&netbios.sNodes[0], sNewNetwork, 16);
        netbios.wActiveNodes++;
        return 0;
    }
    if (netbios.wActiveNodes == netbios.wMaxNodes) {
        return 2;
    }
    for (wIndex = 0; wIndex < netbios.wActiveNodes; wIndex++) {
        if (memcmp(&netbios.sNodes[wIndex], sNewNetwork, 16) == 0) {
            return 1;
        }
    }
    memcpy(&netbios.sNodes[netbios.wActiveNodes], sNewNetwork, 16);
    netbios.wActiveNodes++;
    return 0;
}

int __cdecl hmiNETBIOSInstalled(void) {
    NETBIOSNCB sNCB;
    union REGS regs;
    struct SREGS sregs;
    NETBIOSNCB *pNCB;

    memset(&netbios.sRMIRegs, 0, sizeof(netbios.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));
    memset(&sNCB, 0, sizeof(sNCB));

    sNCB.bCommand = 0x7f;
    sNCB.bCompletionCode = 0xff;
    memcpy(netbios.pListenPacket, &sNCB, sizeof(sNCB));
    pNCB = (NETBIOSNCB *)netbios.pListenPacket;

    netbios.sRMIRegs.ES = netbios.wListenSegment;
    netbios.sRMIRegs.EBX = 0;
    netbios.sRMIRegs.EAX = 0x100;

    regs.w.ax = 0x300;
    regs.w.bx = 0x5c;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&netbios.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);

    if (pNCB->bCompletionCode == 3) {
        return 1;
    }
    return 0;
}

int __cdecl hmiNETBIOSGetData(void *pHeader, unsigned long wHSize, void *pData, unsigned long wDSize) {
    unsigned wIndex;
    unsigned long wLowest;
    unsigned long wPacket;
    NETBIOSNCB *pNCB;

    wLowest = 0xffffffff;
    wPacket = 0xffffffff;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pNCB = netbios.pListenElements[wIndex].pNCB;
        if (pNCB->bCompletionCode != 0xff) {
            if (*(unsigned long *)((unsigned char *)(pNCB + 1)) < wLowest) {
                wLowest = *(unsigned long *)((unsigned char *)(pNCB + 1));
                wPacket = wIndex;
            }
        }
    }
    if ((int)wPacket == -1) {
        return 0;
    }
    pNCB = netbios.pListenElements[wPacket].pNCB;
    memcpy(pHeader, (unsigned char *)(pNCB + 1), wHSize);
    if (wDSize > 0) {
        memcpy(pData, (unsigned char *)(pNCB + 1) + wHSize, wDSize);
    }
    netbios.pListenElements[wPacket].wFlags = 0;
    hmiNETBIOSPostListen();
    return 1;
}

int __cdecl hmiNETBIOSGetHeader(void *pHeader, unsigned long wHSize, unsigned char **pPacket) {
    unsigned wIndex;
    unsigned long wLowest;
    unsigned long wPacket;
    NETBIOSNCB *pNCB;

    wLowest = 0xffffffff;
    wPacket = 0xffffffff;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pNCB = netbios.pListenElements[wIndex].pNCB;
        if (pNCB->bCompletionCode != 0xff) {
            if (*(unsigned long *)((unsigned char *)(pNCB + 1)) < wLowest) {
                wLowest = *(unsigned long *)((unsigned char *)(pNCB + 1));
                wPacket = wIndex;
            }
        }
    }
    if ((int)wPacket == -1) {
        return 0;
    }
    pNCB = netbios.pListenElements[wPacket].pNCB;
    memcpy(pHeader, (unsigned char *)(pNCB + 1), wHSize);
    *pPacket = (unsigned char *)(pNCB + 1) + wHSize;
    netbios.pListenElements[wPacket].wFlags = 0;
    return 1;
}

/* At the address calculation Watcom scales the element index in EDX,
 * then adds it to the base in EAX. This ABI hint emits no code and
 * keeps the original eight stack slots in the unoptimized driver. */
extern NETBIOSListenElem *sendSlot(NETBIOSListenElem *);
#pragma aux sendSlot = "" parm nomemory [eax] value [eax] modify exact [];

int __cdecl hmiNETBIOSSendData(void *pHeader, unsigned long wHSize,
        void *pData, unsigned long wDSize, unsigned long wNode) {
    unsigned wIndex;
    NETBIOSListenElem *sElement;
    unsigned long *pSequence;

    if (wNode >= netbios.wActiveNodes && wNode != 0x11) {
        return 0;
    }
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        if (!(netbios.pSendElements[wIndex].wFlags & 0x8000)) {
            break;
        }
    }
    if (wIndex == 0x18) {
        for (wIndex = 0; wIndex < 0x18; wIndex++) {
            if (netbios.pSendElements[wIndex].pNCB->bCompletionCode != 0xff) {
                break;
            }
        }
        if (wIndex == 0x18) {
            return 0;
        }
    }
    sElement = sendSlot((NETBIOSListenElem *)(wIndex * sizeof(*sElement) +
            (unsigned long)netbios.pSendElements));
    sElement->wFlags = 0x9000;
    netbios.pSendPacket = netbios.pSendPacketPtr + sElement->wOffset;
    netbios.wNCBOffset = sElement->wOffset;
    memset(&sElement->sNCB, 0, sizeof(sElement->sNCB));
    if (wNode == 0x11) {
        sElement->sNCB.bCommand = 0xa2;
    } else {
        sElement->sNCB.bCommand = 0xa0;
    }
    sElement->sNCB.bNetworkNameNumber = netbios.sNCBAddName.bNetworkNameNumber;
    sElement->sNCB.wLength = wDSize;
    sElement->sNCB.sPtr.sPointer.pData = pData;
    sElement->sNCB.bCompletionCode = 0xff;
    if (wNode != 0x11) {
        memcpy(sElement->sNCB.bCallName, &netbios.sNodes[wNode], 0x10);
    }
    pSequence = (unsigned long *)pHeader;
    *pSequence = netbios.wSendSequence++;
    hmiNETBIOSSendPacket(&sElement->sNCB, &sElement->pNCB, pHeader, wHSize);
    return 1;
}

int __cdecl hmiNETBIOSPostListen(void) {
    unsigned char bLastCommand;
    unsigned wIndex;
    NETBIOSListenElem *sElement;

    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        if (!(netbios.pListenElements[wIndex].wFlags & 0x8000)) {
            break;
        }
    }
    if (wIndex == 0x18) {
        return 0;
    }
    sElement = &netbios.pListenElements[wIndex];
    sElement->wFlags = 0xa000;
    netbios.pListenPacket = netbios.pListenPacketPtr + (sElement->wOffset & 0xffff);
    netbios.wNCBOffset = sElement->wOffset;
    bLastCommand = sElement->sNCB.bCommand;
    memset(&sElement->sNCB, 0, sizeof(sElement->sNCB));
    sElement->sNCB.bCommand = bLastCommand;
    sElement->sNCB.bNetworkNameNumber = 0xff;
    sElement->sNCB.wLength = 0x200;
    sElement->sNCB.sPtr.sPointer.pData = 0;
    sElement->sNCB.bCompletionCode = 0xff;
    hmiNETBIOSListenForPacket(&sElement->sNCB, &sElement->pNCB);
    return 1;
}

void __cdecl hmiNETBIOSSendPacket(NETBIOSNCB *sNCB, NETBIOSNCB **pPacket,
                                   void *pHeader, unsigned long wSize) {
    NETBIOSNCB *sNETBIOSNCB;
    unsigned char *pNETBIOSData;
    struct SREGS sregs;
    union REGS regs;

    sNETBIOSNCB = (NETBIOSNCB *)netbios.pSendPacket;
    pNETBIOSData = netbios.pSendPacket + sizeof(*sNETBIOSNCB);
    *pPacket = sNETBIOSNCB;
    memcpy(sNETBIOSNCB, sNCB, sizeof(*sNETBIOSNCB));
    if (pHeader) {
        memcpy(pNETBIOSData, pHeader, wSize);
        if (sNCB->wLength > 0) {
            memcpy(pNETBIOSData + wSize, sNCB->sPtr.sPointer.pData, sNCB->wLength);
        }
        sNETBIOSNCB->wLength += wSize;
    } else {
        if (sNCB->wLength > 0) {
            memcpy(pNETBIOSData, sNCB->sPtr.sPointer.pData, sNCB->wLength);
        }
    }
    /* The buffer follows its NCB in the same real-mode segment. */
    sNETBIOSNCB->sPtr.sRealPtr.wOffset = (netbios.wNCBOffset + sizeof(NETBIOSNCB)) & 0xffff;
    sNETBIOSNCB->sPtr.sRealPtr.wSegment = netbios.wSendSegment;

    memset(&netbios.sRMIRegs, 0, sizeof(netbios.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));

    netbios.sRMIRegs.ES = netbios.wSendSegment;
    netbios.sRMIRegs.EBX = netbios.wNCBOffset;
    netbios.sRMIRegs.EAX = 0x100;

    regs.w.ax = 0x300;
    regs.w.bx = 0x5c;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&netbios.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);
}

void __cdecl hmiNETBIOSListenForPacket(NETBIOSNCB *sNCB, NETBIOSNCB **pPacket) {
    NETBIOSNCB *sNETBIOSNCB;
    unsigned char *pNETBIOSData;
    struct SREGS sregs;
    union REGS regs;

    sNETBIOSNCB = (NETBIOSNCB *)netbios.pListenPacket;
    pNETBIOSData = netbios.pListenPacket + sizeof(*sNETBIOSNCB);
    *pPacket = sNETBIOSNCB;
    memcpy(sNETBIOSNCB, sNCB, sizeof(*sNETBIOSNCB));
    sNETBIOSNCB->sPtr.sRealPtr.wOffset = (netbios.wNCBOffset + sizeof(NETBIOSNCB)) & 0xffff;
    sNETBIOSNCB->sPtr.sRealPtr.wSegment = netbios.wListenSegment;

    memset(&netbios.sRMIRegs, 0, sizeof(netbios.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));

    netbios.sRMIRegs.ES = netbios.wListenSegment;
    netbios.sRMIRegs.EBX = netbios.wNCBOffset;
    netbios.sRMIRegs.EAX = 0x100;

    regs.w.ax = 0x300;
    regs.w.bx = 0x5c;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&netbios.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);
}

int __cdecl hmiNETBIOSAddName(char *szName) {
    NETBIOSNCB *pNCB;
    struct SREGS sregs;
    char bName[16];
    union REGS regs;
    NETBIOSNCB sNCB;

    strcpy(bName, szName);
    while (strlen(bName) < 15) {
        strcat(bName, " ");
    }
    memset(&netbios.sRMIRegs, 0, sizeof(netbios.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));
    memset(&sNCB, 0, sizeof(sNCB));

    sNCB.bCommand = 0xb0;
    sNCB.bCompletionCode = 0xff;
    strcpy((char *)sNCB.bName, bName);
    memcpy(netbios.pListenPacket, &sNCB, sizeof(sNCB));
    pNCB = (NETBIOSNCB *)netbios.pListenPacket;

    netbios.sRMIRegs.ES = netbios.wListenSegment;
    netbios.sRMIRegs.EBX = 0;
    netbios.sRMIRegs.EAX = 0x100;

    regs.w.ax = 0x300;
    regs.w.bx = 0x5c;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&netbios.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);

    while ((int)pNCB->bCompletionCode == 0xff) {
    }
    memcpy(&netbios.sNCBAddName, netbios.pListenPacket, sizeof(netbios.sNCBAddName));
    if (netbios.sNCBAddName.bCompletionCode != 0) {
        return 0;
    }
    return 1;
}

int __cdecl hmiNETBIOSDeleteName(char *szName) {
    NETBIOSNCB *pNCB;
    struct SREGS sregs;
    char bName[16];
    union REGS regs;
    NETBIOSNCB sNCB;

    strcpy(bName, szName);
    while (strlen(bName) < 15) {
        strcat(bName, " ");
    }
    memset(&netbios.sRMIRegs, 0, sizeof(netbios.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));
    memset(&sNCB, 0, sizeof(sNCB));

    sNCB.bCommand = 0xb1;
    sNCB.bCompletionCode = 0xff;
    strcpy((char *)sNCB.bName, bName);
    memcpy(netbios.pListenPacket, &sNCB, sizeof(sNCB));
    pNCB = (NETBIOSNCB *)netbios.pListenPacket;

    netbios.sRMIRegs.ES = netbios.wListenSegment;
    netbios.sRMIRegs.EBX = 0;
    netbios.sRMIRegs.EAX = 0x100;

    regs.w.ax = 0x300;
    regs.w.bx = 0x5c;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&netbios.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);

    while ((int)pNCB->bCompletionCode == 0xff) {
    }
    if (pNCB->bCompletionCode != 0) {
        return 0;
    }
    return 1;
}

int __cdecl hmiNETBIOSGetAdapterStatus(void) {
    NETBIOSNCB *pNCB;
    unsigned wIndex;
    struct SREGS sregs;
    union REGS regs;
    NETBIOSNCB sNCB;

    memset(&netbios.sRMIRegs, 0, sizeof(netbios.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));
    memset(&sNCB, 0, sizeof(sNCB));

    sNCB.bCommand = 0xb3;
    sNCB.bCompletionCode = 0xff;
    sNCB.wLength = 0x1a4;
    sNCB.sPtr.sRealPtr.wSegment = netbios.wListenSegment;
    sNCB.sPtr.sRealPtr.wOffset = 0x40;
    strcpy((char *)sNCB.bCallName, (char *)netbios.sNCBAddName.bName);
    memcpy(netbios.pListenPacket, &sNCB, sizeof(sNCB));
    pNCB = (NETBIOSNCB *)netbios.pListenPacket;

    netbios.sRMIRegs.ES = netbios.wListenSegment;
    netbios.sRMIRegs.EBX = 0;
    netbios.sRMIRegs.EAX = 0x100;

    regs.w.ax = 0x300;
    regs.w.bx = 0x5c;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&netbios.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);

    while ((int)pNCB->bCompletionCode == 0xff) {
    }
    memcpy(&netbios.sAdapterStatus, netbios.pListenPacket + sizeof(NETBIOSNCB),
           sizeof(netbios.sAdapterStatus));
    memcpy(netbios.sNetworkAddr.bNode, netbios.sAdapterStatus.bCardID, sizeof(netbios.sAdapterStatus.bCardID));
    for (wIndex = 0; wIndex < 6; wIndex++) {
        if (netbios.sNetworkAddr.bNode[wIndex] == 0) {
            netbios.sNetworkAddr.bNode[wIndex] = 1;
        }
    }
    for (wIndex = 6; wIndex < 0x10; wIndex++) {
        netbios.sNetworkAddr.bNode[wIndex] = 0x20;
    }
    if (hmiNETBIOSAddName((char *)netbios.sNetworkAddr.bNode)) {
        return 1;
    }
    return 0;
}

int __cdecl hmiNETBIOSCancelAll(void) {
    unsigned wIndex;
    NETBIOSNCB *pNCB;
    struct SREGS sregs;
    union REGS regs;
    NETBIOSNCB sNCB;

    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        if (netbios.pListenElements[wIndex].pNCB != 0 &&
                netbios.pListenElements[wIndex].pNCB->bCompletionCode == 0xff) {
            memset(&netbios.sRMIRegs, 0, sizeof(netbios.sRMIRegs));
            memset(&sregs, 0, sizeof(sregs));
            memset(&sNCB, 0, sizeof(sNCB));

            sNCB.bCommand = 0x35;
            sNCB.bCompletionCode = 0xff;
            sNCB.sPtr.sRealPtr.wSegment = netbios.wListenSegment;
            sNCB.sPtr.sRealPtr.wOffset = netbios.pListenElements[wIndex].wOffset;
            memcpy(netbios.pSendPacketPtr, &sNCB, sizeof(sNCB));

            netbios.sRMIRegs.ES = netbios.wSendSegment;
            netbios.sRMIRegs.EBX = 0;
            netbios.sRMIRegs.EAX = 0x100;

            regs.w.ax = 0x300;
            regs.w.bx = 0x5c;
            regs.w.cx = 0;
            sregs.es = hmiGetDS();
            regs.x.edi = (unsigned long)&netbios.sRMIRegs;
            hmiINT386x(0x31, &regs, &regs, &sregs);
        }
    }
    return 1;
}
