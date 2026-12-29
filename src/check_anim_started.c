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
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/ANIMLIB.C
 */
/* Combined for Deer using the packed loads from EPB-RE, revision
 * 013d060742af3aeb8e4a4005a58d3c8727b99659. The caller supplies anim. */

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

typedef char header_size[sizeof(struct file_header) == 128 ? 1 : -1];
typedef char state_size[sizeof(struct anim_state) == 0x20992 ? 1 : -1];
typedef char descriptor_size[sizeof(struct page_descriptor) == 6 ? 1 : -1];

struct anim_state *anim = 0;
int anim_started = 0;

/* Register effects of the common helpers and MACT's varargs error path. */
void check_anim_started(const char *);
#pragma aux check_anim_started modify exact [eax]
uint16 find_page(uint16);
#pragma aux find_page modify exact [eax]
void load_page(uint16, uint16 *);
#pragma aux load_page modify exact [eax edx]
void play_run_skip_dump(char *, char *);
#pragma aux play_run_skip_dump modify exact [eax edx]
void render_frame(uint16, uint16 *);
#pragma aux render_frame modify exact [eax edx]
void draw_frame(uint16);
#pragma aux draw_frame modify exact [eax]
void Error(char *format, ...);
#pragma aux Error modify exact [eax]
void *mc_checked_copy(void *, const void *, unsigned, const char *, unsigned, unsigned);
#pragma aux mc_checked_copy parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]

void check_anim_started(const char *funcname)
{
    if (!anim_started)
        Error("ANIMLIB_%s: Anim has not been initialized\n", funcname);
}

uint16 find_page(uint16 framenumber)
{
    uint16 i;
    check_anim_started("findpage");
    for (i = 0; i < anim->lpheader.nLps; i++)
        if (anim->LpArray[i].baseRecord <= framenumber &&
            anim->LpArray[i].baseRecord + anim->LpArray[i].nRecords > framenumber)
            return i;
    return i;
}

void load_page(uint16 pagenumber, uint16 *pagepointer)
{
    int size;
    byte *buffer;
    check_anim_started("loadpage");
    buffer = anim->buffer;
    /* The MemCheck diagnostics retain the original source line numbers. */
    if (anim->curlpnum != pagenumber) {
        anim->curlpnum = pagenumber;
        buffer += 0xb00u + ((unsigned)pagenumber * 0x10000u);
        size = sizeof(struct page_descriptor);
        mc_checked_copy(&anim->curlp, buffer, size, "animlib.c", 88, 4);
        buffer += size + sizeof(uint16);
        mc_checked_copy(pagepointer, buffer, anim->curlp.nBytes + anim->curlp.nRecords * 2,
                        "animlib.c", 90, 4);
    }
}

#include "SKIPDUMP.C"

#define EXTRA_BYTES(p) (((const struct packed_word *)((p) + 2))->value)

void render_frame(uint16 framenumber, uint16 *pagepointer)
{
    uint16 offset = 0;
    uint16 i, destframe;
    byte *ppointer;
    check_anim_started("renderframe");
    destframe = framenumber - anim->curlp.baseRecord;
    for (i = 0; i < destframe; i++)
        offset += pagepointer[i];
    ppointer = (byte *)pagepointer;
    ppointer += anim->curlp.nRecords * 2 + offset;
    /* The optional record has an even padded length. Watcom reads its
     * size twice, once for the length and once for the low bit. */
    if (ppointer[1])
        ppointer += 4 + (EXTRA_BYTES(ppointer) + (EXTRA_BYTES(ppointer) & 1));
    else
        ppointer += 4;
    play_run_skip_dump((char *)ppointer, (char *)anim->imagebuffer);
}

void draw_frame(uint16 framenumber)
{
    check_anim_started("drawframe");
    load_page(find_page(framenumber), anim->thepage);
    render_frame(framenumber, anim->thepage);
}

void anim_load(char *buffer)
{
    uint16 i;
    int size;
    if (!anim_started)
        anim_started = 1;

    anim->buffer = (byte *)buffer;
    anim->curlpnum = 0xffff;
    anim->currentframe = -1;
    size = sizeof(struct file_header);
    mc_checked_copy(&anim->lpheader, buffer, size, "animlib.c", 244, 4);
    buffer += size + 128;
    /* File palette entries contain B, G, R and one unused byte. */
    for (i = 0; i < 768; i += 3) {
        anim->pal[i + 2] = *buffer++;
        anim->pal[i + 1] = *buffer++;
        anim->pal[i] = *buffer++;
        buffer++;
    }
    size = sizeof(anim->LpArray);
    mc_checked_copy(anim->LpArray, buffer, size, "animlib.c", 256, 4);
}

void anim_free(void)
{
    if (anim_started)
        anim_started = 0;
}

int anim_num_frames(void)
{
    check_anim_started("NumFrames");
    return anim->lpheader.nRecords;
}

byte *anim_draw_frame(int framenumber)
{
    int cnt;
    check_anim_started("DrawFrame");
    /* A backward seek replays the delta stream from its beginning. */
    if (anim->currentframe != -1 && anim->currentframe <= framenumber) {
        for (cnt = anim->currentframe; cnt < framenumber; cnt++)
            draw_frame((uint16)cnt);
    } else {
        for (cnt = 0; cnt < framenumber; cnt++)
            draw_frame((uint16)cnt);
    }
    anim->currentframe = framenumber;
    return anim->imagebuffer;
}

byte *anim_get_palette(void)
{
    check_anim_started("GetPalette");
    return anim->pal;
}
