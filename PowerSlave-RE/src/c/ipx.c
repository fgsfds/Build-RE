#include "hminet.h"
#include "hmiregs.h"

extern int __cdecl hmiIPXCloseSocket(unsigned int wSocket);

typedef struct {
    unsigned short wChecksum;
    unsigned short wLength;
    unsigned char bTransportControl;
    unsigned char bPacketType;
    unsigned char bDestNetworkNumber[4];
    unsigned char bDestNetworkNode[6];
    unsigned short wDestNetworkSocket;
    unsigned char bSourceNetworkNumber[4];
    unsigned char bSourceNetworkNode[6];
    unsigned short wSourceNetworkSocket;
} IPXHeader;

/* The two fragments describe the IPX header and payload. DPMI sees
 * an offset and segment in the same four bytes as the protected pointer. */
#pragma pack(1)
typedef union {
    struct { void *pData; unsigned short wLength; } sPacket;
    struct { short wOffset, wSegment; unsigned short wLength; } sRealPacket;
} IPXFragment;

typedef struct {
    void *pLinkAddress, *pESRRoutine;
    unsigned char bInUse, bCompletionCode;
    unsigned short wSocket, wConnectionID, wWorkSpace;
    unsigned char bDriverWorkSpace[12];
    unsigned char bImmediateAddress[6];
    unsigned short wPacketCount;
    IPXFragment sPacket[2];
} IPXECB;

typedef struct {
    unsigned short wFlags, wOffset;
    IPXHeader sHeader;
    IPXECB sECB;
    IPXECB *pECB;
    IPXHeader *pIPXHeader;
    unsigned char *pHeader;
    unsigned short wHSize;
} IPXListenElem;
#pragma pack()

typedef char IPXHeaderSize[sizeof(IPXHeader) == 30 ? 1 : -1];
typedef char IPXControlSize[sizeof(IPXFragment) == 6 && sizeof(IPXECB) == 48 ? 1 : -1];
typedef char IPXElementSize[sizeof(IPXListenElem) == 96 ? 1 : -1];

#define IPX_DATA_OFFSET (sizeof(IPXECB) + sizeof(IPXHeader))

/* Private driver storage in the order recorded by Watcom. */
#pragma pack(4)
static struct {
    IPXLocalTarget sNodes[18];
    IPXListenElem pListenElements[24];
    IPXListenElem pSendElements[24];
    NETNOWNode sNetNOWAddr;
    IPXLocalTarget sNetworkAddr;
    unsigned long wMaxNodes;
    unsigned long wActiveNodes;
    unsigned char *pListenPacket;
    unsigned char *pSendPacket;
    unsigned char *pListenPacketPtr;
    unsigned char *pSendPacketPtr;
    HMIInterrupt sRMIRegs;
    unsigned long wSendSequence;
    unsigned long wConsoleNode;
    unsigned long wListenSegment;
    unsigned long wSendSegment;
    unsigned short wIPXSocket;
    unsigned short wECBOffset;
} ipx;
#pragma pack()

extern int __cdecl hmiIPXInstalled(void);
extern int __cdecl hmiIPXOpenSocket(unsigned int wSocket);
extern void __cdecl hmiIPXListenForPacket(IPXECB *sECB, IPXECB **pPacket);
extern void __cdecl hmiIPXSendPacket(IPXECB *sECB, IPXECB **pPacket,
                                       void *pHeader, unsigned long wSize);
extern void __cdecl hmiIPXGetInternetworkAddr(void *sInterworkAddr);
extern void __cdecl hmiIPXGetLocalTarget(void *sNetworkAddr);

int __cdecl hmiIPXInitSystem(unsigned long wNodes, unsigned long wSocket) {
    unsigned short wSOffset;
    unsigned short wLOffset;
    unsigned wMIndex;
    unsigned wNIndex;
    unsigned wIndex;

    if (!hmiIPXInstalled()) {
        return 2;
    }
    ipx.wActiveNodes = 0;
    ipx.wIPXSocket = ((unsigned short)(wSocket << 8)) | (wSocket >> 8);
    if (hmiIPXOpenSocket(ipx.wIPXSocket) != 0) {
        return 3;
    }
    hmiIPXGetInternetworkAddr(&ipx.sNetworkAddr);
    hmiIPXGetLocalTarget(&ipx.sNetworkAddr);
    memcpy(&ipx.sNetNOWAddr, &ipx.sNetworkAddr, 0x10);
    hmiIPXAddNode(&ipx.sNetNOWAddr);
    if (!hmiNETNOWAllocateRealMem(0x3750, &ipx.pSendPacketPtr, &ipx.wSendSegment)) {
        return 1;
    }
    if (!hmiNETNOWAllocateRealMem(0x3750, &ipx.pListenPacketPtr, &ipx.wListenSegment)) {
        return 1;
    }
    ipx.wSendSequence = 0;
    ipx.wMaxNodes = wNodes;
    ipx.pSendPacket = ipx.pSendPacketPtr;
    ipx.pListenPacket = ipx.pListenPacketPtr;
    wSOffset = 0;
    wLOffset = 0;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        ipx.pSendElements[wIndex].wFlags = 0;
        ipx.pSendElements[wIndex].wOffset = wSOffset;
        ipx.pSendElements[wIndex].pECB = 0;
        wSOffset += 0x24e;
    }
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        ipx.pListenElements[wIndex].wFlags = 0;
        ipx.pListenElements[wIndex].wOffset = wLOffset;
        ipx.pListenElements[wIndex].pECB = 0;
        wLOffset += 0x24e;
    }
    memset(ipx.sNodes[17].bImmediate, 0xff, 6);
    memset(ipx.sNodes[17].sInternetAddr.bNode, 0xff, 6);
    memset(ipx.sNodes[17].sInternetAddr.bNetwork, 0, 4);
    return 0;
}

int __cdecl hmiIPXUnInitSystem(void) {
    hmiIPXCloseSocket(ipx.wIPXSocket);
    return 1;
}

int __cdecl hmiIPXGetActiveNodes(void) {
    return ipx.wActiveNodes;
}

int __cdecl hmiIPXGetConsoleNode(void) {
    return ipx.wConsoleNode;
}

void __cdecl hmiIPXSortNodes(void) {
    IPXLocalTarget sTemp;
    unsigned wIndex;
    int wSwapFlag;

    do {
        wSwapFlag = 0;
        for (wIndex = 0; wIndex < ipx.wActiveNodes - 1; wIndex++) {
            if (memcmp(&ipx.sNodes[wIndex], &ipx.sNodes[wIndex + 1], 16) < 0) {
                wSwapFlag = 1;
                memcpy(&sTemp, &ipx.sNodes[wIndex], 16);
                memcpy(&ipx.sNodes[wIndex], &ipx.sNodes[wIndex + 1], 16);
                memcpy(&ipx.sNodes[wIndex + 1], &sTemp, 16);
            }
        }
    } while (wSwapFlag);

    for (wIndex = 0; wIndex < ipx.wActiveNodes; wIndex++) {
        if (memcmp(&ipx.sNodes[wIndex], &ipx.sNetworkAddr, 16) == 0) {
            ipx.wConsoleNode = wIndex;
        }
    }
}

int __cdecl hmiIPXGetNetworkAddr(NETNOWNode *sNode) {
    memcpy(sNode, &ipx.sNetworkAddr, 0x10);
    return 1;
}

int __cdecl hmiIPXAddNode(NETNOWNode *sNewNetwork) {
    unsigned wIndex;
    if (ipx.wActiveNodes == 0) {
        memcpy(&ipx.sNodes[0], sNewNetwork, 16);
        ipx.wActiveNodes++;
        return 0;
    }
    if (ipx.wActiveNodes == ipx.wMaxNodes) {
        return 2;
    }
    for (wIndex = 0; wIndex < ipx.wActiveNodes; wIndex++) {
        if (memcmp(&ipx.sNodes[wIndex], sNewNetwork, 16) == 0) {
            return 1;
        }
    }
    memcpy(&ipx.sNodes[ipx.wActiveNodes], sNewNetwork, 16);
    ipx.wActiveNodes++;
    return 0;
}

int __cdecl hmiIPXGetData(void *pHeader, unsigned long wHSize, void *pData, unsigned long wDSize) {
    unsigned wIndex;
    unsigned long wLowest;
    unsigned long wPacket;
    IPXECB *pECB;

    wLowest = 0xffffffff;
    wPacket = 0xffffffff;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pECB = ipx.pListenElements[wIndex].pECB;
        if (pECB->bInUse == 0) {
            if (*(unsigned long *)((unsigned char *)pECB + IPX_DATA_OFFSET) < wLowest) {
                wLowest = *(unsigned long *)((unsigned char *)pECB + IPX_DATA_OFFSET);
                wPacket = wIndex;
            }
        }
    }
    if ((int)wPacket == -1) {
        return 0;
    }
    pECB = ipx.pListenElements[wPacket].pECB;
    memcpy(pHeader, (unsigned char *)pECB + IPX_DATA_OFFSET, wHSize);
    if (wDSize > 0) {
        memcpy(pData, (unsigned char *)pECB + IPX_DATA_OFFSET + wHSize, wDSize);
    }
    ipx.pListenElements[wPacket].wFlags = 0;
    hmiIPXPostListen();
    return 1;
}

int __cdecl hmiIPXGetHeader(void *pHeader, unsigned long wHSize, unsigned char **pPacket) {
    unsigned wIndex;
    unsigned long wLowest;
    unsigned long wPacket;
    IPXECB *pECB;

    wLowest = 0xffffffff;
    wPacket = 0xffffffff;
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        pECB = ipx.pListenElements[wIndex].pECB;
        if (pECB->bInUse == 0) {
            if (*(unsigned long *)((unsigned char *)pECB + IPX_DATA_OFFSET) < wLowest) {
                wLowest = *(unsigned long *)((unsigned char *)pECB + IPX_DATA_OFFSET);
                wPacket = wIndex;
            }
        }
    }
    if ((int)wPacket == -1) {
        return 0;
    }
    pECB = ipx.pListenElements[wPacket].pECB;
    memcpy(pHeader, (unsigned char *)pECB + IPX_DATA_OFFSET, wHSize);
    *pPacket = (unsigned char *)pECB + IPX_DATA_OFFSET + wHSize;
    ipx.pListenElements[wPacket].wFlags = 0;
    return 1;
}

int __cdecl hmiIPXSendData(void *pHeader, unsigned long wHSize,
        void *pData, unsigned long wDSize, unsigned long wNode) {
    unsigned wIndex;
    IPXListenElem *sElement;
    unsigned long *pSequence;

    if (wNode >= ipx.wActiveNodes && wNode != 0x11) {
        return 0;
    }
    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        if (!(ipx.pSendElements[wIndex].wFlags & 0x8000)) {
            break;
        }
    }
    if (wIndex == 0x18) {
        for (wIndex = 0; wIndex < 0x18; wIndex++) {
            if (ipx.pSendElements[wIndex].pECB->bInUse == 0) {
                break;
            }
        }
        if (wIndex == 0x18) {
            return 0;
        }
    }
    sElement = &ipx.pSendElements[wIndex];
    sElement->wFlags = 0x9000;
    ipx.pSendPacket = ipx.pSendPacketPtr + sElement->wOffset;
    ipx.wECBOffset = sElement->wOffset;
    memset(&sElement->sHeader, 0, sizeof(sElement->sHeader));
    memset(&sElement->sECB, 0, sizeof(sElement->sECB));
    sElement->sHeader.wChecksum = 0xffff;
    sElement->sHeader.bPacketType = 4;
    sElement->sHeader.wDestNetworkSocket = ipx.wIPXSocket;
    sElement->sHeader.wSourceNetworkSocket = ipx.wIPXSocket;
    memcpy(sElement->sHeader.bDestNetworkNumber, ipx.sNetworkAddr.sInternetAddr.bNetwork, 4);
    memcpy(sElement->sHeader.bSourceNetworkNumber, ipx.sNetworkAddr.sInternetAddr.bNetwork, 4);
    memcpy(sElement->sHeader.bDestNetworkNode, ipx.sNodes[wNode].sInternetAddr.bNode, 6);
    memcpy(sElement->sHeader.bSourceNetworkNode, ipx.sNetworkAddr.sInternetAddr.bNode, 6);
    sElement->sECB.wSocket = ipx.wIPXSocket;
    sElement->sECB.wPacketCount = 2;
    sElement->sECB.bInUse = 0x1d;
    sElement->sECB.sPacket[0].sPacket.pData = &sElement->sHeader;
    sElement->sECB.sPacket[0].sPacket.wLength = sizeof(IPXHeader);
    sElement->sECB.sPacket[1].sPacket.pData = pData;
    sElement->sECB.sPacket[1].sPacket.wLength = wDSize;
    memcpy(sElement->sECB.bImmediateAddress, ipx.sNodes[wNode].sInternetAddr.bNode, 6);
    pSequence = (unsigned long *)pHeader;
    *pSequence = ipx.wSendSequence++;
    hmiIPXSendPacket(&sElement->sECB, &sElement->pECB, pHeader, wHSize);
    sElement->pIPXHeader = (IPXHeader *)(sElement->pECB + 1);
    return 1;
}

int __cdecl hmiIPXPostListen(void) {
    unsigned wIndex;
    IPXListenElem *sElement;

    for (wIndex = 0; wIndex < 0x18; wIndex++) {
        if (!(ipx.pListenElements[wIndex].wFlags & 0x8000)) {
            break;
        }
    }
    if (wIndex == 0x18) {
        return 0;
    }
    sElement = &ipx.pListenElements[wIndex];
    sElement->wFlags = 0xa000;
    ipx.pListenPacket = ipx.pListenPacketPtr + sElement->wOffset;
    ipx.wECBOffset = sElement->wOffset;
    memset(&sElement->sHeader, 0, sizeof(sElement->sHeader));
    memset(&sElement->sECB, 0, sizeof(sElement->sECB));
    sElement->sHeader.wChecksum = 0xffff;
    sElement->sHeader.bPacketType = 4;
    sElement->sHeader.wDestNetworkSocket = ipx.wIPXSocket;
    sElement->sHeader.wSourceNetworkSocket = ipx.wIPXSocket;
    memcpy(sElement->sHeader.bDestNetworkNumber, ipx.sNetworkAddr.sInternetAddr.bNetwork, 4);
    memcpy(sElement->sHeader.bSourceNetworkNumber, ipx.sNetworkAddr.sInternetAddr.bNetwork, 4);
    memset(sElement->sHeader.bDestNetworkNode, 0xff, 6);
    memcpy(sElement->sHeader.bSourceNetworkNode, ipx.sNetworkAddr.sInternetAddr.bNode, 6);
    sElement->sECB.wSocket = ipx.wIPXSocket;
    sElement->sECB.wPacketCount = 2;
    sElement->sECB.bInUse = 0x1d;
    sElement->sECB.sPacket[0].sPacket.pData = &sElement->sHeader;
    sElement->sECB.sPacket[0].sPacket.wLength = sizeof(IPXHeader);
    sElement->sECB.sPacket[1].sPacket.pData = 0;
    sElement->sECB.sPacket[1].sPacket.wLength = 0x200;
    memset(sElement->sECB.bImmediateAddress, 0xff, 6);
    hmiIPXListenForPacket(&sElement->sECB, &sElement->pECB);
    sElement->pIPXHeader = (IPXHeader *)(sElement->pECB + 1);
    return 1;
}

int __cdecl hmiIPXInstalled(void) {
    union REGS regs;
    struct SREGS sregs;

    memset(&ipx.sRMIRegs, 0, sizeof(ipx.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));
    memset(&regs, 0, sizeof(regs));

    ipx.sRMIRegs.EAX = 0x7a00;
    regs.w.ax = 0x300;
    regs.w.bx = 0x2f;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&ipx.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);

    if (ipx.sRMIRegs.AL != 0xff) {
        return 0;
    }
    return 1;
}

int __cdecl hmiIPXOpenSocket(unsigned int wSocket) {
    union REGS regs;
    struct SREGS sregs;

    memset(&ipx.sRMIRegs, 0, sizeof(ipx.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));

    ipx.sRMIRegs.EAX = 0xff;
    ipx.sRMIRegs.EBX = 0;
    ipx.sRMIRegs.EDX = wSocket;

    regs.w.ax = 0x300;
    regs.w.bx = 0x7a;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&ipx.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);

    return (ipx.sRMIRegs.AL & 0xff);
}

int __cdecl hmiIPXCloseSocket(unsigned int wSocket) {
    union REGS regs;
    struct SREGS sregs;

    memset(&ipx.sRMIRegs, 0, sizeof(ipx.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));

    ipx.sRMIRegs.EBX = 1;
    ipx.sRMIRegs.EDX = wSocket;

    regs.w.ax = 0x300;
    regs.w.bx = 0x7a;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&ipx.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);

    return 1;
}

void __cdecl hmiIPXRelinquishControl(void) {
    union REGS regs;
    struct SREGS sregs;

    memset(&ipx.sRMIRegs, 0, sizeof(ipx.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));

    ipx.sRMIRegs.EBX = 0xa;

    regs.w.ax = 0x300;
    regs.w.bx = 0x7a;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&ipx.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);
}

void __cdecl hmiIPXListenForPacket(IPXECB *sECB, IPXECB **pPacket) {
    IPXHeader *sIPXHeader;
    IPXECB *sIPXECB;
    struct SREGS sregs;
    union REGS regs;

    sIPXECB = (IPXECB *)ipx.pListenPacket;
    sIPXHeader = (IPXHeader *)(ipx.pListenPacket + sizeof(IPXECB));
    *pPacket = sIPXECB;
    memcpy(sIPXECB, sECB, sizeof(*sIPXECB));
    memset(sIPXHeader, 0, sizeof(IPXHeader));
    /* DOS stores each fragment offset as a word within its real-mode segment. */
    sIPXECB->sPacket[0].sRealPacket.wOffset = (ipx.wECBOffset + sizeof(IPXECB)) & 0xffff;
    sIPXECB->sPacket[0].sRealPacket.wSegment = ipx.wListenSegment;
    sIPXECB->sPacket[1].sRealPacket.wOffset = (ipx.wECBOffset + IPX_DATA_OFFSET) & 0xffff;
    sIPXECB->sPacket[1].sRealPacket.wSegment = ipx.wListenSegment;

    memset(&ipx.sRMIRegs, 0, sizeof(ipx.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));

    ipx.sRMIRegs.EBX = 4;
    ipx.sRMIRegs.ESI = ipx.wECBOffset;
    ipx.sRMIRegs.ES = ipx.wListenSegment;

    regs.w.ax = 0x300;
    regs.w.bx = 0x7a;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&ipx.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);
}

void __cdecl hmiIPXGetListenData(IPXECB *sECB, void *pHeader, unsigned long wSize) {
    IPXHeader *pIPXHeader;
    pIPXHeader = (IPXHeader *)(ipx.pListenPacket + ipx.wECBOffset + sizeof(IPXECB));
    if (pHeader) {
        memcpy(pHeader, ipx.pListenPacket + ipx.wECBOffset + IPX_DATA_OFFSET, wSize);
        if (sECB->sPacket[1].sPacket.wLength > 0) {
            memcpy(sECB->sPacket[1].sPacket.pData, ipx.pListenPacket + wSize + ipx.wECBOffset + IPX_DATA_OFFSET,
                   sECB->sPacket[1].sPacket.wLength - wSize);
        }
    } else {
        if (sECB->sPacket[1].sPacket.wLength > 0) {
            memcpy(sECB->sPacket[1].sPacket.pData, ipx.pListenPacket + ipx.wECBOffset + IPX_DATA_OFFSET,
                   sECB->sPacket[1].sPacket.wLength);
        }
    }
}

void __cdecl hmiIPXSendPacket(IPXECB *sECB, IPXECB **pPacket, void *pHeader, unsigned long wSize) {
    IPXHeader *sIPXHeader;
    IPXECB *sIPXECB;
    unsigned char *pIPXData;
    struct SREGS sregs;
    union REGS regs;

    sIPXECB = (IPXECB *)ipx.pSendPacket;
    sIPXHeader = (IPXHeader *)(ipx.pSendPacket + sizeof(IPXECB));
    pIPXData = ipx.pSendPacket + IPX_DATA_OFFSET;
    *pPacket = sIPXECB;
    memcpy(sIPXECB, sECB, sizeof(*sIPXECB));
    memcpy(sIPXHeader, sECB->sPacket[0].sPacket.pData, sECB->sPacket[0].sPacket.wLength);
    if (pHeader) {
        memcpy(pIPXData, pHeader, wSize);
        if (sECB->sPacket[1].sPacket.wLength > 0) {
            memcpy(pIPXData + wSize, sECB->sPacket[1].sPacket.pData, sECB->sPacket[1].sPacket.wLength);
        }
        sIPXECB->sPacket[1].sPacket.wLength += wSize;
    } else {
        if (sECB->sPacket[1].sPacket.wLength > 0) {
            memcpy(pIPXData, sECB->sPacket[1].sPacket.pData, sECB->sPacket[1].sPacket.wLength);
        }
    }
    sIPXECB->sPacket[0].sRealPacket.wOffset = (ipx.wECBOffset + sizeof(IPXECB)) & 0xffff;
    sIPXECB->sPacket[0].sRealPacket.wSegment = ipx.wSendSegment;
    sIPXECB->sPacket[1].sRealPacket.wOffset = (ipx.wECBOffset + IPX_DATA_OFFSET) & 0xffff;
    sIPXECB->sPacket[1].sRealPacket.wSegment = ipx.wSendSegment;

    memset(&ipx.sRMIRegs, 0, sizeof(ipx.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));

    ipx.sRMIRegs.EBX = 3;
    ipx.sRMIRegs.ESI = ipx.wECBOffset;
    ipx.sRMIRegs.ES = ipx.wSendSegment;

    regs.w.ax = 0x300;
    regs.w.bx = 0x7a;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&ipx.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);
}

void __cdecl hmiIPXGetInternetworkAddr(void *sInterworkAddr) {
    union REGS regs;
    struct SREGS sregs;

    memset(&ipx.sRMIRegs, 0, sizeof(ipx.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));

    ipx.sRMIRegs.ES = ipx.wListenSegment;
    ipx.sRMIRegs.ESI = 0;
    ipx.sRMIRegs.EBX = 9;

    regs.w.ax = 0x300;
    regs.w.bx = 0x7a;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&ipx.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);

    memcpy(sInterworkAddr, ipx.pListenPacket, 10);
}

void __cdecl hmiIPXGetLocalTarget(void *sNetworkAddr) {
    union REGS regs;
    struct SREGS sregs;

    memset(&ipx.sRMIRegs, 0, sizeof(ipx.sRMIRegs));
    memset(&sregs, 0, sizeof(sregs));

    memcpy(ipx.pListenPacket, sNetworkAddr, 16);

    ipx.sRMIRegs.ES = ipx.wListenSegment;
    ipx.sRMIRegs.ESI = 0;
    ipx.sRMIRegs.EDI = 10;
    ipx.sRMIRegs.EBX = 2;

    regs.w.ax = 0x300;
    regs.w.bx = 0x7a;
    regs.w.cx = 0;
    sregs.es = hmiGetDS();
    regs.x.edi = (unsigned long)&ipx.sRMIRegs;
    hmiINT386x(0x31, &regs, &regs, &sregs);

    memcpy(sNetworkAddr, ipx.pListenPacket, 16);
}
