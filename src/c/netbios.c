#include <dos.h>
#include "hmiregs.h"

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

extern time_t time(time_t *timer);
extern struct tm *_gmtime(const time_t *timer, struct tm *tmbuf);

extern void *memcpy(void *dst, const void *src, unsigned int n);
extern void *memset(void *dst, int c, unsigned int n);
extern int memcmp(const void *s1, const void *s2, unsigned int n);
extern char *strcpy(char *dst, const char *src);
extern char *strcat(char *dst, const char *src);
extern unsigned int strlen(const char *s);
extern char *_itoa(int value, char *buffer, int radix);
extern int __cdecl hmiNETBIOSCancelAll(void);
extern int __cdecl hmiNETBIOSAddName(char *szNameIn);
extern int __cdecl hmiNETBIOSDeleteName(char *name);
extern int __cdecl hmiNETBIOSAddNode(void *pNode);
extern int __cdecl hmiNETBIOSPostListen(void);
extern void __cdecl hmiNETBIOSListenForPacket(void *pNCBIn, unsigned char **ppPacket);
extern int __cdecl hmiNETNOWAllocateRealMem(unsigned long wSize, void **ppPtr, unsigned short *pwSeg);
extern unsigned short __cdecl hmiGetDS(void);
extern int __cdecl hmiINT386x(int inter, union REGS *inregs, union REGS *outregs, struct SREGS *segregs);

typedef struct {
    unsigned char bCommand;
    unsigned char bRetCode;
    unsigned char bLSN;
    unsigned char bNum;
    union {
        struct { unsigned short wBufOff, wBufSeg; };
        void *pBuffer;
    };
    unsigned short wLength;
    unsigned char sCallName[16];
    unsigned char sName[16];
    unsigned char bRTO;
    unsigned char bSTO;
    void *pPost;
    unsigned char bLanaNum;
    unsigned char bCmdComplete;
    unsigned char sReserve[14];
} NETBIOSNCB;
typedef char NCBSize[sizeof(NETBIOSNCB) == 64 ? 1 : -1];

typedef struct {
    unsigned short wFlags;
    unsigned short wOffset;
    NETBIOSNCB ncb;
    unsigned char *pPacket;
    unsigned char pad2[6];
} NETBIOSListenElem;
typedef char ListenElemSize[sizeof(NETBIOSListenElem) == 78 ? 1 : -1];

extern unsigned char *pSendPacketPtr;
extern unsigned char *pSendPacket;
extern unsigned char *pListenPacketPtr;
extern unsigned char *pListenPacket;
extern unsigned short wNCBOffset;
extern unsigned char sNetworkAddr[16];
extern unsigned char sNetNOWAddr[16];
extern unsigned char sNodes[18][16];
extern NETBIOSListenElem pSendElements[24];
extern NETBIOSListenElem pListenElements[24];
extern unsigned long wActiveNodes;
extern unsigned long wMaxNodes;
extern unsigned long wConsoleNode;
extern unsigned long wSendSequence;
extern HMIInterrupt sRMIRegs;
extern unsigned short wSendSegment;
extern unsigned short wListenSegment;
extern NETBIOSNCB sNCBAddName;
extern unsigned char sAdapterStatus[0x1a4];

extern int __cdecl hmiNETBIOSInstalled(void);
extern void __cdecl hmiNETBIOSSendPacket(NETBIOSNCB *pNCBIn, unsigned char **ppPacket,
                                          void *pHeader, unsigned long wHeaderSize);
extern int __cdecl hmiNETBIOSGetAdapterStatus(void);

int __cdecl hmiNETBIOSInitSystem(unsigned long wNodes) {
    unsigned long wSendOff;
    unsigned long wListenOff;
    /* Both unoptimized InitSystem frames reserve two separate dwords
     * between the packet offsets and the loop index. */
    unsigned long wPad1;
    unsigned long wPad2;
    unsigned long wIndex;
    time_t sTime;
    char szName[20];
    struct tm sTM;

    wActiveNodes = 0;
    if (!hmiNETNOWAllocateRealMem(0x3600, (void **)&pSendPacketPtr, &wSendSegment)) {
        return 1;
    }
    if (!hmiNETNOWAllocateRealMem(0x3600, (void **)&pListenPacketPtr, &wListenSegment)) {
        return 1;
    }
    wSendSequence = 0;
    wMaxNodes = wNodes;
    pSendPacket = pSendPacketPtr;
    pListenPacket = pListenPacketPtr;
    if (!hmiNETBIOSInstalled()) {
        return 2;
    }
    sTime = time(0);
    _gmtime(&sTime, &sTM);
    wIndex = 0;
    _itoa(sTM.tm_hour, szName, 16);
    wIndex += strlen(szName);
    _itoa(sTM.tm_min, &szName[wIndex], 16);
    /* The DOS binary passes the unsigned character itself as a low-memory
     * address here. The first strlen above takes the string's address. */
    wIndex += strlen((char *)(unsigned long)(unsigned char)szName[wIndex]);
    _itoa(sTM.tm_sec, &szName[wIndex], 16);
    if (!hmiNETBIOSAddName(szName)) {
        return 3;
    }
    hmiNETBIOSGetAdapterStatus();
    if (!hmiNETBIOSDeleteName(szName)) {
        return 3;
    }
    memcpy(sNetNOWAddr, sNetworkAddr, 0x10);
    hmiNETBIOSAddNode(sNetNOWAddr);
    wSendOff = 0;
    wListenOff = 0;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pSendElements[wIndex].wFlags = 0;
        pSendElements[wIndex].wOffset = wSendOff;
        pSendElements[wIndex].pPacket = 0;
        wSendOff += 0x240;
    }
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pListenElements[wIndex].wFlags = 0;
        pListenElements[wIndex].wOffset = wListenOff;
        pListenElements[wIndex].pPacket = 0;
        if (wIndex < 0xc) {
            pListenElements[wIndex].ncb.bCommand = 0xa1;
        } else {
            pListenElements[wIndex].ncb.bCommand = 0xa3;
        }
        wListenOff += 0x240;
    }
    memset(sNodes[17], 0xff, 6);
    return 0;
}

int __cdecl hmiNETBIOSUnInitSystem(void) {
    hmiNETBIOSCancelAll();
    pListenPacket = pListenPacketPtr;
    wNCBOffset = 0;
    if (!hmiNETBIOSDeleteName(sNetworkAddr)) {
        return 3;
    }
    return 1;
}

int __cdecl hmiNETBIOSGetActiveNodes(void) {
    return wActiveNodes;
}

int __cdecl hmiNETBIOSGetConsoleNode(void) {
    return wConsoleNode;
}

void __cdecl hmiNETBIOSSortNodes(void) {
    unsigned char sTemp[16];
    unsigned long wIndex;
    int wSwapped;

    do {
        wSwapped = 0;
        for (wIndex = 0; wIndex < wActiveNodes - 1; wIndex++) {
            if (memcmp(sNodes[wIndex], sNodes[wIndex + 1], 16) < 0) {
                wSwapped = 1;
                memcpy(sTemp, sNodes[wIndex], 16);
                memcpy(sNodes[wIndex], sNodes[wIndex + 1], 16);
                memcpy(sNodes[wIndex + 1], sTemp, 16);
            }
        }
    } while (wSwapped);

    for (wIndex = 0; wIndex < wActiveNodes; wIndex++) {
        if (memcmp(sNodes[wIndex], sNetworkAddr, 16) == 0) {
            wConsoleNode = wIndex;
        }
    }
}

int __cdecl hmiNETBIOSGetNetworkAddr(void *addr) {
    memcpy(addr, sNetworkAddr, 0x10);
    return 1;
}

int __cdecl hmiNETBIOSAddNode(void *pNode) {
    unsigned long wIndex;
    if (wActiveNodes == 0) {
        memcpy(sNodes[0], pNode, 16);
        wActiveNodes++;
        return 0;
    }
    if (wActiveNodes == wMaxNodes) {
        return 2;
    }
    for (wIndex = 0; wIndex < wActiveNodes; wIndex++) {
        if (memcmp(sNodes[wIndex], pNode, 16) == 0) {
            return 1;
        }
    }
    memcpy(sNodes[wActiveNodes], pNode, 16);
    wActiveNodes++;
    return 0;
}

int __cdecl hmiNETBIOSInstalled(void) {
    NETBIOSNCB sNCB;
    union REGS sRegs;
    struct SREGS sSegs;
    unsigned char *pNCB;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));
    memset(&sNCB, 0, sizeof(sNCB));

    sNCB.bCommand = 0x7f;
    sNCB.bCmdComplete = 0xff;
    memcpy(pListenPacket, &sNCB, sizeof(sNCB));
    pNCB = (unsigned char *)pListenPacket;

    sRMIRegs.regs.es = wListenSegment;
    sRMIRegs.regs.ebx = 0;
    sRMIRegs.regs.eax = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    if (pNCB[0x31] == 3) {
        return 1;
    }
    return 0;
}

int __cdecl hmiNETBIOSGetData(void *pHeader, unsigned long wSize, void *pData, unsigned long wDataSize) {
    unsigned long wIndex;
    unsigned long wLowestSeq;
    unsigned long wLowestIndex;
    unsigned char *pPacket;

    wLowestSeq = 0xffffffff;
    wLowestIndex = 0xffffffff;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pPacket = pListenElements[wIndex].pPacket;
        if (pPacket[0x31] != 0xff) {
            if (*(unsigned long *)(pPacket + 0x40) < wLowestSeq) {
                wLowestSeq = *(unsigned long *)(pPacket + 0x40);
                wLowestIndex = wIndex;
            }
        }
    }
    if ((int)wLowestIndex == -1) {
        return 0;
    }
    pPacket = pListenElements[wLowestIndex].pPacket;
    memcpy(pHeader, pPacket + 0x40, wSize);
    if (wDataSize > 0) {
        memcpy(pData, pPacket + 0x40 + wSize, wDataSize);
    }
    pListenElements[wLowestIndex].wFlags = 0;
    hmiNETBIOSPostListen();
    return 1;
}

int __cdecl hmiNETBIOSGetHeader(void *pHeader, unsigned long wSize, unsigned char **pData) {
    unsigned long wIndex;
    unsigned long wLowestSeq;
    unsigned long wLowestIndex;
    unsigned char *pPacket;

    wLowestSeq = 0xffffffff;
    wLowestIndex = 0xffffffff;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pPacket = pListenElements[wIndex].pPacket;
        if (pPacket[0x31] != 0xff) {
            if (*(unsigned long *)(pPacket + 0x40) < wLowestSeq) {
                wLowestSeq = *(unsigned long *)(pPacket + 0x40);
                wLowestIndex = wIndex;
            }
        }
    }
    if ((int)wLowestIndex == -1) {
        return 0;
    }
    pPacket = pListenElements[wLowestIndex].pPacket;
    memcpy(pHeader, pPacket + 0x40, wSize);
    *pData = pPacket + 0x40 + wSize;
    pListenElements[wLowestIndex].wFlags = 0;
    return 1;
}

int __cdecl hmiNETBIOSSendData(void *pHeader, unsigned long wHeaderSize, void *pData, unsigned long wDataSize, unsigned long wNode) {
    unsigned long wIndex;
    NETBIOSListenElem *pElem;
    unsigned long *pSeq;

    if (wNode >= wActiveNodes && wNode != 0x11) {
        return 0;
    }
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        if (!(pSendElements[wIndex].wFlags & 0x8000)) {
            break;
        }
    }
    if (wIndex == 0x18) {
        for (wIndex = 0; wIndex < 0x18; wIndex++) {
            if (pSendElements[wIndex].pPacket[0x31] != 0xff) {
                break;
            }
        }
        if (wIndex == 0x18) {
            return 0;
        }
    }
    pElem = &pSendElements[wIndex];
    pElem->wFlags = 0x9000;
    pSendPacket = pSendPacketPtr + (pElem->wOffset & 0xffff);
    wNCBOffset = pElem->wOffset;
    memset(&pElem->ncb, 0, sizeof(pElem->ncb));
    if (wNode == 0x11) {
        pElem->ncb.bCommand = 0xa2;
    } else {
        pElem->ncb.bCommand = 0xa0;
    }
    pElem->ncb.bNum = sNCBAddName.bNum;
    pElem->ncb.wLength = wDataSize;
    pElem->ncb.pBuffer = pData;
    pElem->ncb.bCmdComplete = 0xff;
    if (wNode != 0x11) {
        memcpy(pElem->ncb.sCallName, sNodes[wNode], 0x10);
    }
    pSeq = (unsigned long *)pHeader;
    *pSeq = wSendSequence++;
    hmiNETBIOSSendPacket(&pElem->ncb, &pElem->pPacket, pHeader, wHeaderSize);
    return 1;
}

int __cdecl hmiNETBIOSPostListen(void) {
    unsigned char bCmd;
    unsigned long wIndex;
    NETBIOSListenElem *pElem;

    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        if (!(pListenElements[wIndex].wFlags & 0x8000)) {
            break;
        }
    }
    if (wIndex == 0x18) {
        return 0;
    }
    pElem = &pListenElements[wIndex];
    pElem->wFlags = 0xa000;
    pListenPacket = pListenPacketPtr + (pElem->wOffset & 0xffff);
    wNCBOffset = pElem->wOffset;
    bCmd = pElem->ncb.bCommand;
    memset(&pElem->ncb, 0, sizeof(pElem->ncb));
    pElem->ncb.bCommand = bCmd;
    pElem->ncb.bNum = 0xff;
    pElem->ncb.wLength = 0x200;
    pElem->ncb.pBuffer = 0;
    pElem->ncb.bCmdComplete = 0xff;
    hmiNETBIOSListenForPacket(&pElem->ncb, &pElem->pPacket);
    return 1;
}

void __cdecl hmiNETBIOSSendPacket(NETBIOSNCB *pNCBIn, unsigned char **ppPacket,
                                   void *pHeader, unsigned long wHeaderSize) {
    NETBIOSNCB *pNCB;
    unsigned char *pData;
    struct SREGS sSegs;
    union REGS sRegs;

    pNCB = (NETBIOSNCB *)pSendPacket;
    pData = pSendPacket + sizeof(*pNCB);
    *ppPacket = (unsigned char *)pNCB;
    memcpy(pNCB, pNCBIn, sizeof(*pNCB));
    if (pHeader) {
        memcpy(pData, pHeader, wHeaderSize);
        if (pNCBIn->wLength > 0) {
            memcpy(pData + wHeaderSize, pNCBIn->pBuffer, pNCBIn->wLength);
        }
        pNCB->wLength += wHeaderSize;
    } else {
        if (pNCBIn->wLength > 0) {
            memcpy(pData, pNCBIn->pBuffer, pNCBIn->wLength);
        }
    }
    /* The buffer follows its NCB in the same real-mode segment. */
    pNCB->wBufOff = (wNCBOffset + sizeof(NETBIOSNCB)) & 0xffff;
    pNCB->wBufSeg = wSendSegment;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    sRMIRegs.regs.es = wSendSegment;
    sRMIRegs.regs.ebx = wNCBOffset;
    sRMIRegs.regs.eax = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
}

void __cdecl hmiNETBIOSListenForPacket(void *pNCBIn, unsigned char **ppPacket) {
    NETBIOSNCB *pNCB;
    unsigned char *pData;
    struct SREGS sSegs;
    union REGS sRegs;

    pNCB = (NETBIOSNCB *)pListenPacket;
    pData = pListenPacket + sizeof(*pNCB);
    *ppPacket = (unsigned char *)pNCB;
    memcpy(pNCB, pNCBIn, sizeof(*pNCB));
    pNCB->wBufOff = (wNCBOffset + sizeof(NETBIOSNCB)) & 0xffff;
    pNCB->wBufSeg = wListenSegment;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    sRMIRegs.regs.es = wListenSegment;
    sRMIRegs.regs.ebx = wNCBOffset;
    sRMIRegs.regs.eax = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
}

int __cdecl hmiNETBIOSAddName(char *szNameIn) {
    unsigned char *pNCB;
    struct SREGS sSegs;
    char szName[16];
    union REGS sRegs;
    NETBIOSNCB sNCB;

    strcpy(szName, szNameIn);
    while (strlen(szName) < 15) {
        strcat(szName, " ");
    }
    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));
    memset(&sNCB, 0, sizeof(sNCB));

    sNCB.bCommand = 0xb0;
    sNCB.bCmdComplete = 0xff;
    strcpy((char *)sNCB.sName, szName);
    memcpy(pListenPacket, &sNCB, sizeof(sNCB));
    pNCB = pListenPacket;

    sRMIRegs.regs.es = wListenSegment;
    sRMIRegs.regs.ebx = 0;
    sRMIRegs.regs.eax = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    while ((int)pNCB[0x31] == 0xff) {
    }
    memcpy(&sNCBAddName, pListenPacket, sizeof(sNCBAddName));
    if (sNCBAddName.bCmdComplete != 0) {
        return 0;
    }
    return 1;
}

int __cdecl hmiNETBIOSDeleteName(char *szNameIn) {
    unsigned char *pNCB;
    struct SREGS sSegs;
    char szName[16];
    union REGS sRegs;
    NETBIOSNCB sNCB;

    strcpy(szName, szNameIn);
    while (strlen(szName) < 15) {
        strcat(szName, " ");
    }
    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));
    memset(&sNCB, 0, sizeof(sNCB));

    sNCB.bCommand = 0xb1;
    sNCB.bCmdComplete = 0xff;
    strcpy((char *)sNCB.sName, szName);
    memcpy(pListenPacket, &sNCB, sizeof(sNCB));
    pNCB = pListenPacket;

    sRMIRegs.regs.es = wListenSegment;
    sRMIRegs.regs.ebx = 0;
    sRMIRegs.regs.eax = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    while ((int)pNCB[0x31] == 0xff) {
    }
    if (pNCB[0x31] != 0) {
        return 0;
    }
    return 1;
}

int __cdecl hmiNETBIOSGetAdapterStatus(void) {
    unsigned char *pNCB;
    unsigned long wIndex;
    struct SREGS sSegs;
    union REGS sRegs;
    NETBIOSNCB sNCB;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));
    memset(&sNCB, 0, sizeof(sNCB));

    sNCB.bCommand = 0xb3;
    sNCB.bCmdComplete = 0xff;
    sNCB.wLength = 0x1a4;
    sNCB.wBufSeg = wListenSegment;
    sNCB.wBufOff = 0x40;
    strcpy((char *)sNCB.sCallName, (char *)sNCBAddName.sName);
    memcpy(pListenPacket, &sNCB, sizeof(sNCB));
    pNCB = pListenPacket;

    sRMIRegs.regs.es = wListenSegment;
    sRMIRegs.regs.ebx = 0;
    sRMIRegs.regs.eax = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    while ((int)pNCB[0x31] == 0xff) {
    }
    memcpy(sAdapterStatus, pListenPacket + 0x40, 0x1a4);
    memcpy(sNetworkAddr, sAdapterStatus, 6);
    for (wIndex = 0; wIndex < 6; wIndex++) {
        if (sNetworkAddr[wIndex] == 0) {
            sNetworkAddr[wIndex] = 1;
        }
    }
    for (wIndex = 6; wIndex < 0x10; wIndex++) {
        sNetworkAddr[wIndex] = 0x20;
    }
    if (hmiNETBIOSAddName((char *)sNetworkAddr)) {
        return 1;
    }
    return 0;
}

int __cdecl hmiNETBIOSCancelAll(void) {
    unsigned long wIndex;
    unsigned long wPad;
    struct SREGS sSegs;
    union REGS sRegs;
    NETBIOSNCB sNCB;

    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        if (pListenElements[wIndex].pPacket != 0 && pListenElements[wIndex].pPacket[0x31] == 0xff) {
            memset(&sRMIRegs, 0, sizeof(sRMIRegs));
            memset(&sSegs, 0, sizeof(sSegs));
            memset(&sNCB, 0, sizeof(sNCB));

            sNCB.bCommand = 0x35;
            sNCB.bCmdComplete = 0xff;
            sNCB.wBufSeg = wListenSegment;
            sNCB.wBufOff = pListenElements[wIndex].wOffset;
            memcpy(pSendPacketPtr, &sNCB, sizeof(sNCB));

            sRMIRegs.regs.es = wSendSegment;
            sRMIRegs.regs.ebx = 0;
            sRMIRegs.regs.eax = 0x100;

            sRegs.w.ax = 0x300;
            sRegs.w.bx = 0x5c;
            sRegs.w.cx = 0;
            sSegs.es = hmiGetDS();
            sRegs.x.edi = (unsigned long)&sRMIRegs;
            hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
        }
    }
    return 1;
}
