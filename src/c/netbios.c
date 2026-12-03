#include <dos.h>

extern void *memcpy(void *dst, const void *src, unsigned int n);
extern void *memset(void *dst, int c, unsigned int n);
extern int __cdecl hmiNETBIOSCancelAll(void);
extern int __cdecl hmiNETBIOSDeleteName(void *name);
extern unsigned short __cdecl hmiGetDS(void);
extern int __cdecl hmiINT386x(int inter, union REGS *inregs, union REGS *outregs, struct SREGS *segregs);

extern void *pListenPacketPtr;
extern void *pListenPacket;
extern unsigned short wNCBOffset;
extern unsigned char sNetworkAddr[16];
extern unsigned long wActiveNodes;
extern unsigned long wConsoleNode;
extern unsigned char sRMIRegs[52];
extern unsigned short wListenSegment;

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
