extern void *memcpy(void *dst, const void *src, unsigned int n);
extern int __cdecl hmiIPXCloseSocket(unsigned int socket);

extern unsigned short wIPXSocket;
extern int wActiveNodes;
extern int wConsoleNode;
extern unsigned char sNetworkAddr[16];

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
