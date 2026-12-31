/*
 * Adapted from NBlood/Redneck-Rampage-RE ANIMLIB.C, helpers.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See ../audio/COPYING for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/ANIMLIB.C
 */

#ifndef EPB_ANIMLIB_H
#define EPB_ANIMLIB_H

/* The game allocates the primary copy's packed state immediately before
 * the file buffer. The secondary copy allocates its own aligned state. */
#ifdef ANIM_SECONDARY
#pragma pack(push, 4)
#else
#pragma pack(push, 1)
#endif
typedef unsigned char byte;
typedef unsigned short uint16;
struct file_header {
    unsigned id;
    uint16 maxLps, nLps;
    unsigned nRecords;
    char remainder[116];
};
struct page_descriptor {
    uint16 baseRecord, nRecords, nBytes;
};
struct anim_state {
    uint16 framecount;
    struct file_header lpheader;
    struct page_descriptor LpArray[256];
    uint16 curlpnum;
    struct page_descriptor curlp;
    uint16 thepage[0x8000];
    byte imagebuffer[0x10000];
    byte *buffer;
    byte pal[768];
    int currentframe;
};
#pragma pack(pop)

#ifdef ANIM_SECONDARY
typedef char state_size[sizeof(struct anim_state) == 0x20994 ? 1 : -1];
#else
typedef char state_size[sizeof(struct anim_state) == 0x20992 ? 1 : -1];
#endif
typedef char header_size[sizeof(struct file_header) == 128 ? 1 : -1];
typedef char descriptor_size[sizeof(struct page_descriptor) == 6 ? 1 : -1];

#ifndef ANIM_SECONDARY
extern struct anim_state *anim;
void anim_load(char *);
void anim_free(void);
int anim_num_frames(void);
byte *anim_get_palette(void);
byte *anim_draw_frame(int);
#endif

#endif
