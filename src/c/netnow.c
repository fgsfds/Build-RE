#include "hminet.h"

extern int kbhit(void);
extern int cputs(const char *s);

/* Private driver storage in the order recorded by Watcom. */
#pragma pack(4)
static struct {
    NETNOWNode sNetworkAddr;
    int (__cdecl *pfnNETNOWUnInitSystem)(void);
    int (__cdecl *pfnNETNOWPostListen)(void);
    int (__cdecl *pfnNETNOWGetHeader)(void *, unsigned long, unsigned char **);
    void (__cdecl *pfnNETNOWSortNodes)(void);
    int (__cdecl *pfnNETNOWGetActiveNodes)(void);
    int (__cdecl *pfnNETNOWGetData)(void *, unsigned long, void *, unsigned long);
    int (__cdecl *pfnNETNOWSendData)(void *, unsigned long, void *, unsigned long, unsigned long);
    unsigned long wNETNOWType;
    int (__cdecl *pfnNETNOWAddNode)(NETNOWNode *);
    int (__cdecl *pfnNETNOWGetConsoleNode)(void);
    int (__cdecl *pfnNETNOWGetNetworkAddr)(NETNOWNode *);
} netnow;
#pragma pack()

int __cdecl hmiNETNOWGetNetworkAddr(NETNOWNode *sNode);
int __cdecl hmiNETNOWSendData(void *pHeader, unsigned long wHSize,
        void *pData, unsigned long wDSize, unsigned long wNode);
int __cdecl hmiNETNOWGetData(void *pHeader, unsigned long wHSize, void *pData, unsigned long wDSize);
int __cdecl hmiNETNOWAddNode(NETNOWNode *sNode);
void __cdecl hmiNETNOWSortNodes(void);
int __cdecl hmiNETNOWPostListen(void);

int __cdecl hmiNETNOWInitSystem(unsigned long wNodes) {
    unsigned long wError;

    wError = hmiIPXInitSystem(wNodes, 0x4545);
    switch (wError) {
    case 0:
        netnow.wNETNOWType = 4;
        netnow.pfnNETNOWSendData = hmiIPXSendData;
        netnow.pfnNETNOWGetData = hmiIPXGetData;
        netnow.pfnNETNOWGetConsoleNode = hmiIPXGetConsoleNode;
        netnow.pfnNETNOWGetActiveNodes = hmiIPXGetActiveNodes;
        netnow.pfnNETNOWUnInitSystem = hmiIPXUnInitSystem;
        netnow.pfnNETNOWPostListen = hmiIPXPostListen;
        netnow.pfnNETNOWSortNodes = hmiIPXSortNodes;
        netnow.pfnNETNOWAddNode = hmiIPXAddNode;
        netnow.pfnNETNOWGetNetworkAddr = hmiIPXGetNetworkAddr;
        netnow.pfnNETNOWGetHeader = hmiIPXGetHeader;
        hmiNETNOWGetNetworkAddr(&netnow.sNetworkAddr);
        return 0;
    case 2:
        break;
    case 1:
        return 3;
    case 3:
        return 2;
    }

    wError = hmiNETBIOSInitSystem(wNodes);
    switch (wError) {
    case 0:
        netnow.wNETNOWType = 5;
        netnow.pfnNETNOWSendData = hmiNETBIOSSendData;
        netnow.pfnNETNOWGetData = hmiNETBIOSGetData;
        netnow.pfnNETNOWGetConsoleNode = hmiNETBIOSGetConsoleNode;
        netnow.pfnNETNOWGetActiveNodes = hmiNETBIOSGetActiveNodes;
        netnow.pfnNETNOWUnInitSystem = hmiNETBIOSUnInitSystem;
        netnow.pfnNETNOWPostListen = hmiNETBIOSPostListen;
        netnow.pfnNETNOWSortNodes = hmiNETBIOSSortNodes;
        netnow.pfnNETNOWAddNode = hmiNETBIOSAddNode;
        netnow.pfnNETNOWGetNetworkAddr = hmiNETBIOSGetNetworkAddr;
        netnow.pfnNETNOWGetHeader = hmiNETBIOSGetHeader;
        hmiNETNOWGetNetworkAddr(&netnow.sNetworkAddr);
        return 0;
    case 1:
        return 3;
    case 3:
        return 2;
    }
    return 1;
}

int __cdecl hmiNETNOWUnInitSystem(void) {
    return netnow.pfnNETNOWUnInitSystem();
}

int __cdecl hmiNETNOWSendData(void *pHeader, unsigned long wHSize,
        void *pData, unsigned long wDSize, unsigned long wNode) {
    return netnow.pfnNETNOWSendData(pHeader, wHSize, pData, wDSize, wNode);
}

int __cdecl hmiNETNOWGetData(void *pHeader, unsigned long wHSize, void *pData, unsigned long wDSize) {
    return netnow.pfnNETNOWGetData(pHeader, wHSize, pData, wDSize);
}

int __cdecl hmiNETNOWGetConsoleNode(void) {
    return netnow.pfnNETNOWGetConsoleNode();
}

int __cdecl hmiNETNOWGetActiveNodes(void) {
    return netnow.pfnNETNOWGetActiveNodes();
}

int __cdecl hmiNETNOWFindNodes(unsigned long wNodes) {
    unsigned long wExtraSeconds;
    time_t sTimeOfDay;
    unsigned long wNodesFound;
    unsigned long wLastSecond;
    NETNOWNode sNodeAddr;
    TransferBlockHeader sBlockHeaderOut;
    TransferBlockHeader sBlockHeaderIn;
    struct tm sTime;

    while (hmiNETNOWPostListen()) {
    }
    wExtraSeconds = 2;
    wNodesFound = 1;
    wLastSecond = 0xffffffff;
    sBlockHeaderOut.wType = 2;
    while (!kbhit() && wNodesFound < wNodes) {
        sTimeOfDay = time(0);
        _gmtime(&sTimeOfDay, &sTime);
        if ((unsigned long)sTime.tm_sec != wLastSecond) {
            cputs(".");
            wLastSecond = sTime.tm_sec;
            hmiNETNOWSendData(&sBlockHeaderOut, sizeof(sBlockHeaderOut),
                              &netnow.sNetworkAddr, sizeof(netnow.sNetworkAddr), 0x11);
        }
        while (hmiNETNOWGetData(&sBlockHeaderIn, sizeof(sBlockHeaderIn), &sNodeAddr, sizeof(sNodeAddr))) {
            if (sBlockHeaderIn.wType == 2) {
                if (hmiNETNOWAddNode(&sNodeAddr) == 0) {
                    wNodesFound++;
                }
            }
        }
    }
    if (wNodesFound == wNodes) {
        do {
            sTimeOfDay = time(0);
            _gmtime(&sTimeOfDay, &sTime);
            if ((unsigned long)sTime.tm_sec != wLastSecond) {
                cputs(".");
                wLastSecond = sTime.tm_sec;
                hmiNETNOWSendData(&sBlockHeaderOut, sizeof(sBlockHeaderOut),
                                  &netnow.sNetworkAddr, sizeof(netnow.sNetworkAddr), 0x11);
                wExtraSeconds--;
            }
        } while (wExtraSeconds != 0);
    }
    hmiNETNOWSortNodes();
    if (wNodesFound == wNodes) {
        return 1;
    }
    return 0;
}

int __cdecl hmiNETNOWAddNode(NETNOWNode *sNode) {
    return netnow.pfnNETNOWAddNode(sNode);
}

void __cdecl hmiNETNOWSortNodes(void) {
    netnow.pfnNETNOWSortNodes();
}

int __cdecl hmiNETNOWPostListen(void) {
    return netnow.pfnNETNOWPostListen();
}

int __cdecl hmiNETNOWGetNetworkAddr(NETNOWNode *sNode) {
    return netnow.pfnNETNOWGetNetworkAddr(sNode);
}

int __cdecl hmiNETNOWAllocateRealMem(unsigned long wSize, unsigned char **pPtr, unsigned long *wSegment) {
    unsigned long wAddress;
    unsigned long wHandle;
    struct SREGS sregs;
    union REGS regs;

    memset(&sregs, 0, sizeof(sregs));
    regs.w.ax = 0x100;
    regs.w.bx = (wSize >> 4) + 1;
    hmiINT386x(0x31, &regs, &regs, &sregs);
    *wSegment = regs.w.ax;
    *pPtr = (unsigned char *)((unsigned long)regs.w.ax << 4);
    return 1;
}

int __cdecl hmiNETNOWGetNetworkType(void) {
    return netnow.wNETNOWType;
}

void __cdecl hmiNETNOWGetBlock(void *pPacket, void *pData, unsigned long wDSize) {
    memcpy(pData, pPacket, wDSize);
    hmiNETNOWPostListen();
}

int __cdecl hmiNETNOWGetHeader(void *pHeader, unsigned long wHSize, unsigned char **pPacket) {
    return netnow.pfnNETNOWGetHeader(pHeader, wHSize, pPacket);
}
