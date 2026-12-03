#include <dos.h>

extern void *memcpy(void *dst, const void *src, unsigned int n);
extern void *memset(void *dst, int c, unsigned int n);
extern int memcmp(const void *s1, const void *s2, unsigned int n);
extern int __cdecl hmiIPXCloseSocket(unsigned int socket);
extern int __cdecl hmiIPXPostListen(void);
extern unsigned short __cdecl hmiGetDS(void);
extern int __cdecl hmiINT386x(int inter, union REGS *inregs, union REGS *outregs, struct SREGS *segregs);

typedef struct {
    unsigned short wFlags;
    unsigned char pad[80];
    unsigned char *pPacket;
    unsigned char pad2[10];
} IPXListenElem;

extern unsigned short wIPXSocket;
extern unsigned long wActiveNodes;
extern unsigned long wMaxNodes;
extern unsigned long wConsoleNode;
extern unsigned char sNetworkAddr[16];
extern unsigned char sNodes[16][16];
extern IPXListenElem pListenElements[24];
extern unsigned char sRMIRegs[52];
extern unsigned char *pListenPacket;
extern unsigned short wListenSegment;

int __cdecl hmiIPXUnInitSystem(void) {
    hmiIPXCloseSocket(wIPXSocket);
    return 1;
}

int __cdecl hmiIPXGetActiveNodes(void) {
    return wActiveNodes;
}

int __cdecl hmiIPXGetConsoleNode(void) {
    return wConsoleNode;
}

int __cdecl hmiIPXGetNetworkAddr(void *addr) {
    memcpy(addr, sNetworkAddr, 0x10);
    return 1;
}

int __cdecl hmiIPXInstalled(void) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));
    memset(&sRegs, 0, sizeof(sRegs));

    *(unsigned long *)&sRMIRegs[28] = 0x7a00;
    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x2f;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    if (sRMIRegs[28] != 0xff) {
        return 0;
    }
    return 1;
}

int __cdecl hmiIPXCloseSocket(unsigned int socket) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    *(unsigned long *)&sRMIRegs[16] = 1;
    *(unsigned long *)&sRMIRegs[20] = socket;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    return 1;
}

void __cdecl hmiIPXRelinquishControl(void) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    *(unsigned long *)&sRMIRegs[16] = 0xa;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
}

void __cdecl hmiIPXGetInternetworkAddr(void *addr) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    *(unsigned short *)&sRMIRegs[34] = wListenSegment;
    *(unsigned long *)&sRMIRegs[4] = 0;
    *(unsigned long *)&sRMIRegs[16] = 9;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    memcpy(addr, pListenPacket, 10);
}

void __cdecl hmiIPXGetLocalTarget(void *addr) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    memcpy(pListenPacket, addr, 16);

    *(unsigned short *)&sRMIRegs[34] = wListenSegment;
    *(unsigned long *)&sRMIRegs[4] = 0;
    *(unsigned long *)&sRMIRegs[0] = 10;
    *(unsigned long *)&sRMIRegs[16] = 2;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    memcpy(addr, pListenPacket, 16);
}

int __cdecl hmiIPXOpenSocket(unsigned int socket) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    *(unsigned long *)&sRMIRegs[28] = 0xff;
    *(unsigned long *)&sRMIRegs[16] = 0;
    *(unsigned long *)&sRMIRegs[20] = socket;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    return (sRMIRegs[28] & 0xff);
}

int __cdecl hmiIPXAddNode(void *pNode) {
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

int __cdecl hmiIPXGetData(void *pHeader, unsigned long wSize, void *pData, unsigned long wDataSize) {
    unsigned long wIndex;
    unsigned long wLowestSeq;
    unsigned long wLowestIndex;
    unsigned char *pPacket;

    wLowestSeq = 0xffffffff;
    wLowestIndex = 0xffffffff;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pPacket = pListenElements[wIndex].pPacket;
        if (pPacket[8] == 0) {
            if (*(unsigned long *)(pPacket + 0x4e) < wLowestSeq) {
                wLowestSeq = *(unsigned long *)(pPacket + 0x4e);
                wLowestIndex = wIndex;
            }
        }
    }
    if ((int)wLowestIndex == -1) {
        return 0;
    }
    pPacket = pListenElements[wLowestIndex].pPacket;
    memcpy(pHeader, pPacket + 0x4e, wSize);
    if (wDataSize > 0) {
        memcpy(pData, pPacket + 0x4e + wSize, wDataSize);
    }
    pListenElements[wLowestIndex].wFlags = 0;
    hmiIPXPostListen();
    return 1;
}

int __cdecl hmiIPXGetHeader(void *pHeader, unsigned long wSize, unsigned char **pData) {
    unsigned long wIndex;
    unsigned long wLowestSeq;
    unsigned long wLowestIndex;
    unsigned char *pPacket;

    wLowestSeq = 0xffffffff;
    wLowestIndex = 0xffffffff;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pPacket = pListenElements[wIndex].pPacket;
        if (pPacket[8] == 0) {
            if (*(unsigned long *)(pPacket + 0x4e) < wLowestSeq) {
                wLowestSeq = *(unsigned long *)(pPacket + 0x4e);
                wLowestIndex = wIndex;
            }
        }
    }
    if ((int)wLowestIndex == -1) {
        return 0;
    }
    pPacket = pListenElements[wLowestIndex].pPacket;
    memcpy(pHeader, pPacket + 0x4e, wSize);
    *pData = pPacket + 0x4e + wSize;
    pListenElements[wLowestIndex].wFlags = 0;
    return 1;
}

void __cdecl hmiIPXSortNodes(void) {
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
