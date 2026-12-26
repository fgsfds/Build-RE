/*
 * Adapted from NBlood/Redneck-Rampage-RE dpmi.c, helpers.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/dpmi.c
 */
#ifndef RDH_DPMIREG_H
#define RDH_DPMIREG_H

struct segments {
    unsigned short es, cs, ss, ds, fs, gs;
};

/* CLIB's segread needs only the layout. Extra file-scope typedefs
 * make WCC386 add a BSS segment to this member. */
#ifndef RDH_SEGMENTS_ONLY
union registers {
    struct {
        unsigned eax, ebx, ecx, edx, esi, edi, cflag;
    } x;

    struct {
        unsigned short ax, pad0, bx, pad1, cx, pad2, dx, pad3, si, pad4, di, pad5;
        unsigned cflag;
    } w;

    struct {
        unsigned char al, ah;
        unsigned short pad0;
        unsigned char bl, bh;
        unsigned short pad1;
        unsigned char cl, ch;
        unsigned short pad2;
        unsigned char dl, dh;
    } h;
};

struct real_request {
    unsigned edi, esi, ebp, reserved, ebx, edx, ecx, eax;
    unsigned short flags, es, ds, fs, gs, ip, cs, sp, ss;
};

typedef char request_size_check[sizeof(struct real_request) == 50 ? 1 : -1];
typedef char register_size_check[sizeof(union registers) == 28 ? 1 : -1];
typedef char segments_size_check[sizeof(struct segments) == 12 ? 1 : -1];

/* Watcom FP_SEG passes the flat offset in EAX and returns its selector in DX. */
unsigned short pointer_segment(const void __far *);
#pragma aux pointer_segment = parm caller [eax dx] value [dx];

#endif
#endif
