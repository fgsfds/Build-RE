extern void *memcpy(void *dst, const void *src, unsigned int n);
extern int __cdecl hmiNETBIOSCancelAll(void);
extern int __cdecl hmiNETBIOSDeleteName(void *name);

extern void *pListenPacketPtr;
extern void *pListenPacket;
extern unsigned short wNCBOffset;
extern unsigned char sNetworkAddr[16];
extern int wActiveNodes;
extern int wConsoleNode;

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
