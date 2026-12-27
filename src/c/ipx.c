#include <dos.h>
#include "hmiregs.h"

extern void *memcpy(void *dst, const void *src, unsigned int n);
extern void *memset(void *dst, int c, unsigned int n);
extern int memcmp(const void *s1, const void *s2, unsigned int n);
extern int __cdecl hmiIPXCloseSocket(unsigned int socket);
extern int __cdecl hmiIPXPostListen(void);
extern int __cdecl hmiNETNOWAllocateRealMem(unsigned long wSize, void **ppPtr, unsigned short *pwSeg);
extern unsigned short __cdecl hmiGetDS(void);
extern int __cdecl hmiINT386x(int inter, union REGS *inregs, union REGS *outregs, struct SREGS *segregs);

typedef struct {
    unsigned short wChecksum;
    unsigned short wLength;
    unsigned char bTransportControl;
    unsigned char bPacketType;
    unsigned char sDestNet[4];
    unsigned char sDestNode[6];
    unsigned short wDestSocket;
    unsigned char sSrcNet[4];
    unsigned char sSrcNode[6];
    unsigned short wSrcSocket;
} IPXHeader;

typedef struct {
    unsigned char link[4];
    unsigned char esr[4];
    unsigned char bInUse;
    unsigned char bCompletion;
    unsigned short wSocket;
    unsigned char sIPXWorkspace[4];
    unsigned char sDriverWorkspace[12];
    unsigned char sImmediateAddr[6];
    unsigned short wFragments;
    unsigned short wHeaderOff;
    unsigned short wHeaderSeg;
    unsigned short wHeaderSize;
    unsigned short wDataOff;
    unsigned short wDataSeg;
    unsigned short wDataSize;
} IPXECB_RM;

typedef struct {
    unsigned char link[4];
    unsigned char esr[4];
    unsigned char bInUse;
    unsigned char bCompletion;
    unsigned short wSocket;
    unsigned char sIPXWorkspace[4];
    unsigned char sDriverWorkspace[12];
    unsigned char sImmediateAddr[6];
    unsigned short wFragments;
    void *pHeader;
    unsigned short wHeaderSize;
    void *pData;
    unsigned short wDataSize;
} IPXECB;

typedef struct {
    unsigned short wFlags;
    unsigned short wOffset;
    IPXHeader sHeader;
    IPXECB sECB;
    unsigned char *pPacket;
    unsigned char *pPacketHeader;
    unsigned char pad2[6];
} IPXListenElem;

typedef char IPXHeaderSize[sizeof(IPXHeader) == 30 ? 1 : -1];
typedef char IPXControlSize[sizeof(IPXECB) == 48 && sizeof(IPXECB_RM) == 48 ? 1 : -1];
typedef char IPXElementSize[sizeof(IPXListenElem) == 96 ? 1 : -1];

extern unsigned short wIPXSocket;
extern unsigned long wActiveNodes;
extern unsigned long wMaxNodes;
extern unsigned long wConsoleNode;
extern unsigned long wSendSequence;
extern unsigned char sNetworkAddr[16];
extern unsigned char sNetNOWAddr[16];
extern unsigned char sNodes[18][16];
extern IPXListenElem pSendElements[24];
extern IPXListenElem pListenElements[24];
extern HMIInterrupt sRMIRegs;
extern unsigned char *pSendPacketPtr;
extern unsigned char *pSendPacket;
extern unsigned char *pListenPacketPtr;
extern unsigned char *pListenPacket;
extern unsigned short wSendSegment;
extern unsigned short wListenSegment;
extern unsigned short wECBOffset;

extern int __cdecl hmiIPXAddNode(void *pNode);
extern int __cdecl hmiIPXInstalled(void);
extern int __cdecl hmiIPXOpenSocket(unsigned int socket);
extern void __cdecl hmiIPXListenForPacket(IPXECB *pECBIn, unsigned char **ppPacket);
extern void __cdecl hmiIPXSendPacket(IPXECB *pECBIn, unsigned char **ppPacket, void *pHeader, unsigned long wHeaderSize);
extern void __cdecl hmiIPXGetInternetworkAddr(void *addr);
extern void __cdecl hmiIPXGetLocalTarget(void *addr);

int __cdecl hmiIPXInitSystem(unsigned long wNodes, unsigned long wSocket) {
    unsigned long wSendOff;
    unsigned long wListenOff;
    /* Both unoptimized InitSystem frames reserve two separate dwords
     * between the packet offsets and the loop index. */
    unsigned long wPad1;
    unsigned long wPad2;
    unsigned long wIndex;

    if (!hmiIPXInstalled()) {
        return 2;
    }
    wActiveNodes = 0;
    wIPXSocket = ((unsigned short)(wSocket << 8)) | (wSocket >> 8);
    if (hmiIPXOpenSocket(wIPXSocket) != 0) {
        return 3;
    }
    hmiIPXGetInternetworkAddr(sNetworkAddr);
    hmiIPXGetLocalTarget(sNetworkAddr);
    memcpy(sNetNOWAddr, sNetworkAddr, 0x10);
    hmiIPXAddNode(sNetNOWAddr);
    if (!hmiNETNOWAllocateRealMem(0x3750, (void **)&pSendPacketPtr, &wSendSegment)) {
        return 1;
    }
    if (!hmiNETNOWAllocateRealMem(0x3750, (void **)&pListenPacketPtr, &wListenSegment)) {
        return 1;
    }
    wSendSequence = 0;
    wMaxNodes = wNodes;
    pSendPacket = pSendPacketPtr;
    pListenPacket = pListenPacketPtr;
    wSendOff = 0;
    wListenOff = 0;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pSendElements[wIndex].wFlags = 0;
        pSendElements[wIndex].wOffset = wSendOff;
        pSendElements[wIndex].pPacket = 0;
        wSendOff += 0x24e;
    }
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pListenElements[wIndex].wFlags = 0;
        pListenElements[wIndex].wOffset = wListenOff;
        pListenElements[wIndex].pPacket = 0;
        wListenOff += 0x24e;
    }
    memset(sNodes[17] + 10, 0xff, 6);
    memset(sNodes[17] + 4, 0xff, 6);
    memset(sNodes[17], 0, 4);
    return 0;
}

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

int __cdecl hmiIPXGetNetworkAddr(void *addr) {
    memcpy(addr, sNetworkAddr, 0x10);
    return 1;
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

int __cdecl hmiIPXSendData(void *pHeader, unsigned long wHeaderSize, void *pData, unsigned long wDataSize, unsigned long wNode) {
    unsigned long wIndex;
    IPXListenElem *pElem;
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
            if (pSendElements[wIndex].pPacket[8] == 0) {
                break;
            }
        }
        if (wIndex == 0x18) {
            return 0;
        }
    }
    pElem = &pSendElements[wIndex];
    pElem->wFlags = 0x9000;
    pSendPacket = pSendPacketPtr + pElem->wOffset;
    wECBOffset = pElem->wOffset;
    memset(&pElem->sHeader, 0, 0x1e);
    memset(&pElem->sECB, 0, sizeof(pElem->sECB));
    pElem->sHeader.wChecksum = 0xffff;
    pElem->sHeader.bPacketType = 4;
    pElem->sHeader.wDestSocket = wIPXSocket;
    pElem->sHeader.wSrcSocket = wIPXSocket;
    memcpy(pElem->sHeader.sDestNet, sNetworkAddr, 4);
    memcpy(pElem->sHeader.sSrcNet, sNetworkAddr, 4);
    memcpy(pElem->sHeader.sDestNode, sNodes[wNode] + 4, 6);
    memcpy(pElem->sHeader.sSrcNode, sNetworkAddr + 4, 6);
    pElem->sECB.wSocket = wIPXSocket;
    pElem->sECB.wFragments = 2;
    pElem->sECB.bInUse = 0x1d;
    pElem->sECB.pHeader = &pElem->sHeader;
    pElem->sECB.wHeaderSize = sizeof(IPXHeader);
    pElem->sECB.pData = pData;
    pElem->sECB.wDataSize = wDataSize;
    memcpy(pElem->sECB.sImmediateAddr, sNodes[wNode] + 4, 6);
    pSeq = (unsigned long *)pHeader;
    *pSeq = wSendSequence++;
    hmiIPXSendPacket(&pElem->sECB, &pElem->pPacket, pHeader, wHeaderSize);
    pElem->pPacketHeader = pElem->pPacket + 0x30;
    return 1;
}

int __cdecl hmiIPXPostListen(void) {
    unsigned long wIndex;
    IPXListenElem *pElem;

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
    pListenPacket = pListenPacketPtr + pElem->wOffset;
    wECBOffset = pElem->wOffset;
    memset(&pElem->sHeader, 0, 0x1e);
    memset(&pElem->sECB, 0, sizeof(pElem->sECB));
    pElem->sHeader.wChecksum = 0xffff;
    pElem->sHeader.bPacketType = 4;
    pElem->sHeader.wDestSocket = wIPXSocket;
    pElem->sHeader.wSrcSocket = wIPXSocket;
    memcpy(pElem->sHeader.sDestNet, sNetworkAddr, 4);
    memcpy(pElem->sHeader.sSrcNet, sNetworkAddr, 4);
    memset(pElem->sHeader.sDestNode, 0xff, 6);
    memcpy(pElem->sHeader.sSrcNode, sNetworkAddr + 4, 6);
    pElem->sECB.wSocket = wIPXSocket;
    pElem->sECB.wFragments = 2;
    pElem->sECB.bInUse = 0x1d;
    pElem->sECB.pHeader = &pElem->sHeader;
    pElem->sECB.wHeaderSize = sizeof(IPXHeader);
    pElem->sECB.pData = 0;
    pElem->sECB.wDataSize = 0x200;
    memset(pElem->sECB.sImmediateAddr, 0xff, 6);
    hmiIPXListenForPacket(&pElem->sECB, &pElem->pPacket);
    pElem->pPacketHeader = pElem->pPacket + 0x30;
    return 1;
}

int __cdecl hmiIPXInstalled(void) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));
    memset(&sRegs, 0, sizeof(sRegs));

    sRMIRegs.regs.eax = 0x7a00;
    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x2f;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    if (sRMIRegs.regs.al != 0xff) {
        return 0;
    }
    return 1;
}

int __cdecl hmiIPXOpenSocket(unsigned int socket) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    sRMIRegs.regs.eax = 0xff;
    sRMIRegs.regs.ebx = 0;
    sRMIRegs.regs.edx = socket;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    return (sRMIRegs.regs.al & 0xff);
}

int __cdecl hmiIPXCloseSocket(unsigned int socket) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    sRMIRegs.regs.ebx = 1;
    sRMIRegs.regs.edx = socket;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    return 1;
}

void __cdecl hmiIPXRelinquishControl(void) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    sRMIRegs.regs.ebx = 0xa;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
}

void __cdecl hmiIPXListenForPacket(IPXECB *pECBIn, unsigned char **ppPacket) {
    unsigned char *pHeader;
    IPXECB_RM *pECB;
    struct SREGS sSegs;
    union REGS sRegs;

    pECB = (IPXECB_RM *)pListenPacket;
    pHeader = pListenPacket + sizeof(IPXECB_RM);
    *ppPacket = (unsigned char *)pECB;
    memcpy(pECB, pECBIn, sizeof(*pECB));
    memset(pHeader, 0, sizeof(IPXHeader));
    /* DOS stores each fragment offset as a word within its real-mode segment. */
    pECB->wHeaderOff = (wECBOffset + sizeof(IPXECB_RM)) & 0xffff;
    pECB->wHeaderSeg = wListenSegment;
    pECB->wDataOff = (wECBOffset + sizeof(IPXECB_RM) + sizeof(IPXHeader)) & 0xffff;
    pECB->wDataSeg = wListenSegment;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    sRMIRegs.regs.ebx = 4;
    sRMIRegs.regs.esi = wECBOffset;
    sRMIRegs.regs.es = wListenSegment;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
}

void __cdecl hmiIPXGetListenData(IPXECB *pECB, void *pHeader, unsigned long wHeaderSize) {
    unsigned char *pHdr;
    pHdr = pListenPacket + wECBOffset + 0x30;
    if (pHeader) {
        memcpy(pHeader, pListenPacket + wECBOffset + 0x4e, wHeaderSize);
        if (pECB->wDataSize > 0) {
            memcpy(pECB->pData, pListenPacket + wHeaderSize + wECBOffset + 0x4e, pECB->wDataSize - wHeaderSize);
        }
    } else {
        if (pECB->wDataSize > 0) {
            memcpy(pECB->pData, pListenPacket + wECBOffset + 0x4e, pECB->wDataSize);
        }
    }
}

void __cdecl hmiIPXSendPacket(IPXECB *pECBIn, unsigned char **ppPacket, void *pHeader, unsigned long wHeaderSize) {
    unsigned char *pHeaderPtr;
    IPXECB_RM *pECB;
    unsigned char *pData;
    struct SREGS sSegs;
    union REGS sRegs;

    pECB = (IPXECB_RM *)pSendPacket;
    pHeaderPtr = pSendPacket + sizeof(IPXECB_RM);
    pData = pSendPacket + sizeof(IPXECB_RM) + sizeof(IPXHeader);
    *ppPacket = (unsigned char *)pECB;
    memcpy(pECB, pECBIn, sizeof(*pECB));
    memcpy(pHeaderPtr, pECBIn->pHeader, pECBIn->wHeaderSize);
    if (pHeader) {
        memcpy(pData, pHeader, wHeaderSize);
        if (pECBIn->wDataSize > 0) {
            memcpy(pData + wHeaderSize, pECBIn->pData, pECBIn->wDataSize);
        }
        pECB->wDataSize += wHeaderSize;
    } else {
        if (pECBIn->wDataSize > 0) {
            memcpy(pData, pECBIn->pData, pECBIn->wDataSize);
        }
    }
    pECB->wHeaderOff = (wECBOffset + sizeof(IPXECB_RM)) & 0xffff;
    pECB->wHeaderSeg = wSendSegment;
    pECB->wDataOff = (wECBOffset + sizeof(IPXECB_RM) + sizeof(IPXHeader)) & 0xffff;
    pECB->wDataSeg = wSendSegment;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    sRMIRegs.regs.ebx = 3;
    sRMIRegs.regs.esi = wECBOffset;
    sRMIRegs.regs.es = wSendSegment;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);
}

void __cdecl hmiIPXGetInternetworkAddr(void *addr) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    sRMIRegs.regs.es = wListenSegment;
    sRMIRegs.regs.esi = 0;
    sRMIRegs.regs.ebx = 9;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    memcpy(addr, pListenPacket, 10);
}

void __cdecl hmiIPXGetLocalTarget(void *addr) {
    union REGS sRegs;
    struct SREGS sSegs;

    memset(&sRMIRegs, 0, sizeof(sRMIRegs));
    memset(&sSegs, 0, sizeof(sSegs));

    memcpy(pListenPacket, addr, 16);

    sRMIRegs.regs.es = wListenSegment;
    sRMIRegs.regs.esi = 0;
    sRMIRegs.regs.edi = 10;
    sRMIRegs.regs.ebx = 2;

    sRegs.w.ax = 0x300;
    sRegs.w.bx = 0x7a;
    sRegs.w.cx = 0;
    sSegs.es = hmiGetDS();
    sRegs.x.edi = (unsigned long)&sRMIRegs;
    hmiINT386x(0x31, &sRegs, &sRegs, &sSegs);

    memcpy(addr, pListenPacket, 16);
}
