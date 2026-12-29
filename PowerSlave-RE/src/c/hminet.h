#ifndef PS_HMINET_H
#define PS_HMINET_H

#include <dos.h>

typedef struct {
    struct {
        unsigned char bNetwork[4], bNode[6];
    } sInternetAddr;
    unsigned char bImmediate[6];
} IPXLocalTarget;

typedef struct {
    unsigned char bNode[16];
} NETBIOSLocalTarget;

typedef union {
    IPXLocalTarget sIPX;
    NETBIOSLocalTarget sNETBIOS;
} NETNOWNode;

typedef struct {
    unsigned long wSequence, wType, wID, wLength, wNode, wUser1;
} TransferBlockHeader;

typedef char NodeSize[sizeof(NETNOWNode) == 16 ? 1 : -1];
typedef char BlockHeaderSize[sizeof(TransferBlockHeader) == 24 ? 1 : -1];

typedef unsigned long time_t;
struct tm {
    int tm_sec, tm_min, tm_hour, tm_mday, tm_mon, tm_year;
    int tm_wday, tm_yday, tm_isdst;
};

extern time_t time(time_t *timer);
extern struct tm *_gmtime(const time_t *timer, struct tm *tmbuf);
extern void *memcpy(void *dst, const void *src, unsigned int n);
extern void *memset(void *dst, int c, unsigned int n);
extern int memcmp(const void *s1, const void *s2, unsigned int n);
extern unsigned short __cdecl hmiGetDS(void);
extern int __cdecl hmiINT386x(int inter, union REGS *inregs, union REGS *outregs, struct SREGS *segregs);
int __cdecl hmiNETNOWAllocateRealMem(unsigned long wSize, unsigned char **pPtr, unsigned long *wSegment);

int __cdecl hmiIPXInitSystem(unsigned long wNodes, unsigned long wSocket);
int __cdecl hmiIPXUnInitSystem(void);
int __cdecl hmiIPXGetActiveNodes(void);
int __cdecl hmiIPXGetConsoleNode(void);
void __cdecl hmiIPXSortNodes(void);
int __cdecl hmiIPXGetNetworkAddr(NETNOWNode *sNode);
int __cdecl hmiIPXAddNode(NETNOWNode *sNewNetwork);
int __cdecl hmiIPXGetData(void *pHeader, unsigned long wHSize, void *pData, unsigned long wDSize);
int __cdecl hmiIPXGetHeader(void *pHeader, unsigned long wHSize, unsigned char **pPacket);
int __cdecl hmiIPXSendData(void *pHeader, unsigned long wHSize,
        void *pData, unsigned long wDSize, unsigned long wNode);
int __cdecl hmiIPXPostListen(void);

int __cdecl hmiNETBIOSInitSystem(unsigned long wNodes);
int __cdecl hmiNETBIOSUnInitSystem(void);
int __cdecl hmiNETBIOSGetActiveNodes(void);
int __cdecl hmiNETBIOSGetConsoleNode(void);
void __cdecl hmiNETBIOSSortNodes(void);
int __cdecl hmiNETBIOSGetNetworkAddr(NETNOWNode *sNode);
int __cdecl hmiNETBIOSAddNode(NETNOWNode *sNewNetwork);
int __cdecl hmiNETBIOSGetData(void *pHeader, unsigned long wHSize, void *pData, unsigned long wDSize);
int __cdecl hmiNETBIOSGetHeader(void *pHeader, unsigned long wHSize, unsigned char **pPacket);
int __cdecl hmiNETBIOSSendData(void *pHeader, unsigned long wHSize,
        void *pData, unsigned long wDSize, unsigned long wNode);
int __cdecl hmiNETBIOSPostListen(void);

#endif
