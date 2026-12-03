#include <dos.h>

extern void *memcpy(void *dst, const void *src, unsigned int n);
extern void *memset(void *dst, int c, unsigned int n);
extern int __cdecl hmiIPXCloseSocket(unsigned int socket);
extern unsigned short __cdecl hmiGetDS(void);
extern int __cdecl hmiINT386x(int inter, union REGS *inregs, union REGS *outregs, struct SREGS *segregs);

extern unsigned short wIPXSocket;
extern unsigned long wActiveNodes;
extern unsigned long wConsoleNode;
extern unsigned char sNetworkAddr[16];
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
