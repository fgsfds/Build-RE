#include <dos.h>

typedef long time_t;
struct tm {
    int tm_sec;
    int tm_min;
    int tm_hour;
    int tm_mday;
    int tm_mon;
    int tm_year;
    int tm_wday;
    int tm_yday;
    int tm_isdst;
};

extern void *memcpy(void *dst, const void *src, unsigned int n);
extern void *memset(void *dst, int c, unsigned int n);
extern int kbhit(void);
extern int cputs(const char *s);
extern time_t time(time_t *timer);
extern struct tm *_gmtime(const time_t *timer, struct tm *tmbuf);

extern int __cdecl hmiIPXInitSystem(unsigned long wNodes, unsigned long wSocket);
extern int __cdecl hmiIPXUnInitSystem(void);
extern int __cdecl hmiIPXGetActiveNodes(void);
extern int __cdecl hmiIPXGetConsoleNode(void);
extern void __cdecl hmiIPXSortNodes(void);
extern int __cdecl hmiIPXGetNetworkAddr(void *addr);
extern int __cdecl hmiIPXAddNode(void *pNode);
extern int __cdecl hmiIPXGetData(void *pHeader, unsigned long wSize, void *pData, unsigned long wDataSize);
extern int __cdecl hmiIPXGetHeader(void *pHeader, unsigned long wSize, unsigned char **pData);
extern int __cdecl hmiIPXSendData(void *pHeader, unsigned long wHeaderSize, void *pData, unsigned long wDataSize, unsigned long wNode);
extern int __cdecl hmiIPXPostListen(void);

extern int __cdecl hmiNETBIOSInitSystem(unsigned long wNodes);
extern int __cdecl hmiNETBIOSUnInitSystem(void);
extern int __cdecl hmiNETBIOSGetActiveNodes(void);
extern int __cdecl hmiNETBIOSGetConsoleNode(void);
extern void __cdecl hmiNETBIOSSortNodes(void);
extern int __cdecl hmiNETBIOSGetNetworkAddr(void *addr);
extern int __cdecl hmiNETBIOSAddNode(void *pNode);
extern int __cdecl hmiNETBIOSGetData(void *pHeader, unsigned long wSize, void *pData, unsigned long wDataSize);
extern int __cdecl hmiNETBIOSGetHeader(void *pHeader, unsigned long wSize, unsigned char **pData);
extern int __cdecl hmiNETBIOSSendData(void *pHeader, unsigned long wHeaderSize, void *pData, unsigned long wDataSize, unsigned long wNode);
extern int __cdecl hmiNETBIOSPostListen(void);

extern int __cdecl hmiINT386x(int inter, union REGS *inregs, union REGS *outregs, struct SREGS *segregs);

extern unsigned long wNETNOWType;
extern unsigned char sNetworkAddr[16];
extern int (__cdecl *pfnNETNOWSendData)(void *, unsigned long, void *, unsigned long, unsigned long);
extern int (__cdecl *pfnNETNOWGetData)(void *, unsigned long, void *, unsigned long);
extern int (__cdecl *pfnNETNOWGetConsoleNode)(void);
extern int (__cdecl *pfnNETNOWGetActiveNodes)(void);
extern int (__cdecl *pfnNETNOWUnInitSystem)(void);
extern int (__cdecl *pfnNETNOWPostListen)(void);
extern void (__cdecl *pfnNETNOWSortNodes)(void);
extern int (__cdecl *pfnNETNOWAddNode)(void *);
extern int (__cdecl *pfnNETNOWGetNetworkAddr)(void *);
extern int (__cdecl *pfnNETNOWGetHeader)(void *, unsigned long, unsigned char **);

int __cdecl hmiNETNOWGetNetworkAddr(void *addr);
int __cdecl hmiNETNOWSendData(void *pHeader, unsigned long wHeaderSize, void *pData, unsigned long wDataSize, unsigned long wNode);
int __cdecl hmiNETNOWGetData(void *pHeader, unsigned long wSize, void *pData, unsigned long wDataSize);
int __cdecl hmiNETNOWAddNode(void *pNode);
void __cdecl hmiNETNOWSortNodes(void);
int __cdecl hmiNETNOWPostListen(void);

int __cdecl hmiNETNOWInitSystem(unsigned long wNodes) {
    int wStatus;

    wStatus = hmiIPXInitSystem(wNodes, 0x4545);
    switch (wStatus) {
    case 0:
        wNETNOWType = 4;
        pfnNETNOWSendData = hmiIPXSendData;
        pfnNETNOWGetData = hmiIPXGetData;
        pfnNETNOWGetConsoleNode = hmiIPXGetConsoleNode;
        pfnNETNOWGetActiveNodes = hmiIPXGetActiveNodes;
        pfnNETNOWUnInitSystem = hmiIPXUnInitSystem;
        pfnNETNOWPostListen = hmiIPXPostListen;
        pfnNETNOWSortNodes = hmiIPXSortNodes;
        pfnNETNOWAddNode = hmiIPXAddNode;
        pfnNETNOWGetNetworkAddr = hmiIPXGetNetworkAddr;
        pfnNETNOWGetHeader = hmiIPXGetHeader;
        hmiNETNOWGetNetworkAddr(sNetworkAddr);
        return 0;
    case 2:
        break;
    case 1:
        return 3;
    case 3:
        return 2;
    }

    wStatus = hmiNETBIOSInitSystem(wNodes);
    switch (wStatus) {
    case 0:
        wNETNOWType = 5;
        pfnNETNOWSendData = hmiNETBIOSSendData;
        pfnNETNOWGetData = hmiNETBIOSGetData;
        pfnNETNOWGetConsoleNode = hmiNETBIOSGetConsoleNode;
        pfnNETNOWGetActiveNodes = hmiNETBIOSGetActiveNodes;
        pfnNETNOWUnInitSystem = hmiNETBIOSUnInitSystem;
        pfnNETNOWPostListen = hmiNETBIOSPostListen;
        pfnNETNOWSortNodes = hmiNETBIOSSortNodes;
        pfnNETNOWAddNode = hmiNETBIOSAddNode;
        pfnNETNOWGetNetworkAddr = hmiNETBIOSGetNetworkAddr;
        pfnNETNOWGetHeader = hmiNETBIOSGetHeader;
        hmiNETNOWGetNetworkAddr(sNetworkAddr);
        return 0;
    case 1:
        return 3;
    case 3:
        return 2;
    }
    return 1;
}

int __cdecl hmiNETNOWUnInitSystem(void) {
    return pfnNETNOWUnInitSystem();
}

int __cdecl hmiNETNOWSendData(void *pHeader, unsigned long wHeaderSize, void *pData, unsigned long wDataSize, unsigned long wNode) {
    return pfnNETNOWSendData(pHeader, wHeaderSize, pData, wDataSize, wNode);
}

int __cdecl hmiNETNOWGetData(void *pHeader, unsigned long wSize, void *pData, unsigned long wDataSize) {
    return pfnNETNOWGetData(pHeader, wSize, pData, wDataSize);
}

int __cdecl hmiNETNOWGetConsoleNode(void) {
    return pfnNETNOWGetConsoleNode();
}

int __cdecl hmiNETNOWGetActiveNodes(void) {
    return pfnNETNOWGetActiveNodes();
}

int __cdecl hmiNETNOWFindNodes(unsigned long wNodes) {
    unsigned long wCount;
    time_t sTime;
    unsigned long wFound;
    unsigned long wLastSec;
    unsigned char sNode[16];
    unsigned char sSendHdr[24];
    unsigned char sRecvHdr[24];
    struct tm sTM;

    while (hmiNETNOWPostListen()) {
    }
    wCount = 2;
    wFound = 1;
    wLastSec = 0xffffffff;
    *(unsigned long *)(sSendHdr + 4) = 2;
    while (!kbhit() && wFound < wNodes) {
        sTime = time(0);
        _gmtime(&sTime, &sTM);
        if ((unsigned long)sTM.tm_sec != wLastSec) {
            cputs(".");
            wLastSec = sTM.tm_sec;
            hmiNETNOWSendData(sSendHdr, 0x18, sNetworkAddr, 0x10, 0x11);
        }
        while (hmiNETNOWGetData(sRecvHdr, 0x18, sNode, 0x10)) {
            if (*(unsigned long *)(sRecvHdr + 4) == 2) {
                if (hmiNETNOWAddNode(sNode) == 0) {
                    wFound++;
                }
            }
        }
    }
    if (wFound == wNodes) {
        do {
            sTime = time(0);
            _gmtime(&sTime, &sTM);
            if ((unsigned long)sTM.tm_sec != wLastSec) {
                cputs(".");
                wLastSec = sTM.tm_sec;
                hmiNETNOWSendData(sSendHdr, 0x18, sNetworkAddr, 0x10, 0x11);
                wCount--;
            }
        } while (wCount != 0);
    }
    hmiNETNOWSortNodes();
    if (wFound == wNodes) {
        return 1;
    }
    return 0;
}

int __cdecl hmiNETNOWAddNode(void *pNode) {
    return pfnNETNOWAddNode(pNode);
}

void __cdecl hmiNETNOWSortNodes(void) {
    pfnNETNOWSortNodes();
}

int __cdecl hmiNETNOWPostListen(void) {
    return pfnNETNOWPostListen();
}

int __cdecl hmiNETNOWGetNetworkAddr(void *addr) {
    return pfnNETNOWGetNetworkAddr(addr);
}

int __cdecl hmiNETNOWAllocateRealMem(unsigned long wSize, unsigned long *ppPtr, unsigned long *pwSeg) {
    unsigned long wPad1;
    unsigned long wPad2;
    struct SREGS sSegs;
    union REGS sRegs;

    memset(&sSegs, 0, sizeof(sSegs));
    sRegs.w.ax = 0x100;
    sRegs.w.bx = (wSize >> 4) + 1;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
    *pwSeg = sRegs.w.ax;
    *ppPtr = (unsigned long)sRegs.w.ax << 4;
    return 1;
}

int __cdecl hmiNETNOWGetNetworkType(void) {
    return wNETNOWType;
}

void __cdecl hmiNETNOWGetBlock(void *src, void *dst, unsigned long size) {
    memcpy(dst, src, size);
    hmiNETNOWPostListen();
}

int __cdecl hmiNETNOWGetHeader(void *pHeader, unsigned long wSize, unsigned char **pData) {
    return pfnNETNOWGetHeader(pHeader, wSize, pData);
}
