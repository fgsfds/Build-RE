#ifndef PS_HMIREGS_H
#define PS_HMIREGS_H

/* The real-mode register block follows Lot7P-RE f10552e4, src/c/dosregs.h.
 * Both HMI drivers clear a complete 52-byte slot for the 50-byte image. */
#pragma pack(1)
typedef struct {
    unsigned edi, esi, ebp, reserved, ebx, edx, ecx;
    union {
        unsigned eax;
        struct { unsigned char al, ah; unsigned short high; };
    };
    unsigned short flags, es, ds, fs, gs, ip, cs, sp, ss;
} HMIRegisters;
#pragma pack()

typedef union {
    HMIRegisters regs;
    unsigned char bytes[52];
} HMIInterrupt;

typedef char HMIRegisterSize[sizeof(HMIRegisters) == 50 ? 1 : -1];
typedef char HMIInterruptSize[sizeof(HMIInterrupt) == 52 ? 1 : -1];

#endif
