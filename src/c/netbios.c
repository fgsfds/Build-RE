#include <dos.h>

extern void *memcpy(void *dst, const void *src, unsigned int n);
extern void *memset(void *dst, int c, unsigned int n);
extern int memcmp(const void *s1, const void *s2, unsigned int n);
extern char *strcpy(char *dst, const char *src);
extern char *strcat(char *dst, const char *src);
extern unsigned int strlen(const char *s);
extern int __cdecl hmiNETBIOSCancelAll(void);
extern int __cdecl hmiNETBIOSDeleteName(void *name);
extern int __cdecl hmiNETBIOSPostListen(void);
extern void __cdecl hmiNETBIOSListenForPacket(void *pNCBIn, unsigned char **ppPacket);
extern unsigned short __cdecl hmiGetDS(void);
extern int __cdecl hmiINT386x(int inter, union REGS *inregs, union REGS *outregs, struct SREGS *segregs);

typedef struct {
    unsigned short wFlags;
    unsigned short wOffset;
    unsigned char sNCB[64];
    unsigned char *pPacket;
    unsigned char pad2[6];
} NETBIOSListenElem;

extern unsigned char *pSendPacketPtr;
extern unsigned char *pListenPacketPtr;
extern unsigned char *pListenPacket;
extern unsigned short wNCBOffset;
extern unsigned char sNetworkAddr[16];
extern unsigned char sNodes[16][16];
extern NETBIOSListenElem pListenElements[24];
extern unsigned long wActiveNodes;
extern unsigned long wMaxNodes;
extern unsigned long wConsoleNode;
extern unsigned char sRMIRegs[52];
extern unsigned short wSendSegment;
extern unsigned short wListenSegment;
extern unsigned char sNCBAddName[64];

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

int __cdecl hmiNETBIOSGetNetworkAddr(void *addr) {
    memcpy(addr, sNetworkAddr, 0x10);
    return 1;
}

int __cdecl hmiNETBIOSInstalled(void) {
    unsigned char sNCB[64];
    union REGS sRegs;
    struct SREGS sSegs;
    unsigned char *pNCB;

    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));
    memset(sNCB, 0, sizeof(sNCB));

    sNCB[0] = 0x7f;
    sNCB[0x31] = 0xff;
    memcpy(pListenPacket, sNCB, sizeof(sNCB));
    pNCB = (unsigned char *)pListenPacket;

    *(unsigned short *)&sRMIRegs[34] = wListenSegment;
    *(unsigned long *)&sRMIRegs[16] = 0;
    *(unsigned long *)&sRMIRegs[28] = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    if (pNCB[0x31] == 3) {
        return 1;
    }
    return 0;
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

void __cdecl hmiNETBIOSListenForPacket(void *pNCBIn, unsigned char **ppPacket) {
    unsigned char *pNCB;
    unsigned char *pData;
    struct SREGS sSegs;
    union REGS sRegs;

    pNCB = (unsigned char *)pListenPacket;
    pData = (unsigned char *)pListenPacket + 0x40;
    *ppPacket = pNCB;
    memcpy(pNCB, pNCBIn, 0x40);
    *(unsigned short *)(pNCB + 4) = wNCBOffset + 0x40;
    *(unsigned short *)(pNCB + 6) = wListenSegment;

    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    *(unsigned short *)&sRMIRegs[34] = wListenSegment;
    *(unsigned long *)&sRMIRegs[16] = wNCBOffset;
    *(unsigned long *)&sRMIRegs[28] = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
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
    bCmd = pElem->sNCB[0];
    memset(pElem->sNCB, 0, 0x40);
    pElem->sNCB[0] = bCmd;
    pElem->sNCB[3] = 0xff;
    *(unsigned short *)&pElem->sNCB[8] = 0x200;
    *(unsigned long *)&pElem->sNCB[4] = 0;
    pElem->sNCB[0x31] = 0xff;
    hmiNETBIOSListenForPacket(pElem->sNCB, &pElem->pPacket);
    return 1;
}

int __cdecl hmiNETBIOSAddName(char *szNameIn) {
    unsigned char *pNCB;
    struct SREGS sSegs;
    char szName[16];
    union REGS sRegs;
    unsigned char sNCB[64];

    strcpy(szName, szNameIn);
    while (strlen(szName) < 15) {
        strcat(szName, " ");
    }
    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));
    memset(sNCB, 0, sizeof(sNCB));

    sNCB[0] = 0xb0;
    sNCB[0x31] = 0xff;
    strcpy((char *)&sNCB[0x1a], szName);
    memcpy(pListenPacket, sNCB, sizeof(sNCB));
    pNCB = pListenPacket;

    *(unsigned short *)&sRMIRegs[34] = wListenSegment;
    *(unsigned long *)&sRMIRegs[16] = 0;
    *(unsigned long *)&sRMIRegs[28] = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    while ((int)pNCB[0x31] == 0xff) {
    }
    memcpy(sNCBAddName, pListenPacket, 0x40);
    if (sNCBAddName[49] != 0) {
        return 0;
    }
    return 1;
}

int __cdecl hmiNETBIOSDeleteName(char *szNameIn) {
    unsigned char *pNCB;
    struct SREGS sSegs;
    char szName[16];
    union REGS sRegs;
    unsigned char sNCB[64];

    strcpy(szName, szNameIn);
    while (strlen(szName) < 15) {
        strcat(szName, " ");
    }
    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));
    memset(sNCB, 0, sizeof(sNCB));

    sNCB[0] = 0xb1;
    sNCB[0x31] = 0xff;
    strcpy((char *)&sNCB[0x1a], szName);
    memcpy(pListenPacket, sNCB, sizeof(sNCB));
    pNCB = pListenPacket;

    *(unsigned short *)&sRMIRegs[34] = wListenSegment;
    *(unsigned long *)&sRMIRegs[16] = 0;
    *(unsigned long *)&sRMIRegs[28] = 0x100;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x5c;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    while ((int)pNCB[0x31] == 0xff) {
    }
    if (pNCB[0x31] != 0) {
        return 0;
    }
    return 1;
}

int __cdecl hmiNETBIOSCancelAll(void) {
    unsigned long wIndex;
    unsigned long wPad;
    struct SREGS sSegs;
    union REGS sRegs;
    unsigned char sNCB[64];

    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        if (pListenElements[wIndex].pPacket != 0 && pListenElements[wIndex].pPacket[0x31] == 0xff) {
            memset(sRMIRegs, 0, sizeof(sRMIRegs));
            memset(&sSegs, 0, sizeof(sSegs));
            memset(sNCB, 0, sizeof(sNCB));

            sNCB[0] = 0x35;
            sNCB[0x31] = 0xff;
            *(unsigned short *)&sNCB[6] = wListenSegment;
            *(unsigned short *)&sNCB[4] = pListenElements[wIndex].wOffset;
            memcpy(pSendPacketPtr, sNCB, sizeof(sNCB));

            *(unsigned short *)&sRMIRegs[34] = wSendSegment;
            *(unsigned long *)&sRMIRegs[16] = 0;
            *(unsigned long *)&sRMIRegs[28] = 0x100;

            sRegs.w.ax = 0x300;
            sRegs.w.bx = 0x5c;
            sRegs.w.cx = 0;
            sSegs.es = hmiGetDS();
            sRegs.x.edi = (unsigned long)sRMIRegs;
            hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
        }
    }
    return 1;
}
