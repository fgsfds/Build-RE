#ifndef LOT7P_DOSREGS_H
#define LOT7P_DOSREGS_H

struct lot7p_segments {
    unsigned short es, cs, ss, ds, fs, gs;
};
union registers {
    struct { unsigned eax, ebx, ecx, edx, esi, edi, carry; } x;
    /* Low words at the DPMI register stride, and the two bytes of BX. */
    struct { unsigned short ax, axh, bx, bxh, cx, cxh; } w;
    struct { unsigned char al, ah, a2, a3, bl, bh; } h;
};
typedef char lot7p_segment_size[sizeof(struct lot7p_segments) == 12 ? 1 : -1];
typedef char lot7p_register_size[sizeof(union registers) == 28 ? 1 : -1];

#endif
