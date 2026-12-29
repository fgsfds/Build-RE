#ifndef PS_HMIREGS_H
#define PS_HMIREGS_H

/* DPMI real-mode call layout, also used by Lot7P-RE f10552e4 in
 * src/c/dosregs.h. Both drivers clear the alignment tail after SS. */
#pragma pack(4)
typedef struct {
    unsigned long EDI, ESI, EBP, reserved_by_system, EBX, EDX, ECX;
    union {
        unsigned long EAX;
        struct { unsigned char AL, AH; unsigned short high; };
    };
    unsigned short flags, ES, DS, FS, GS, IP, CS, SP, SS;
} HMIInterrupt;
#pragma pack()

typedef char HMIInterruptSize[sizeof(HMIInterrupt) == 52 ? 1 : -1];

#endif
