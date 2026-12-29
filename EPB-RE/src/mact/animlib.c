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
/* Combined and adapted for EPB on 2026-12-29. See ANIMLIB.md. */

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

/* Both copies call the primary entry points. Only the definitions and
 * their own data symbols use the second namespace. */
#ifdef ANIM_SECONDARY
#define ENTRY(name) secondary_##name
#define anim secondary_anim
#define anim_started secondary_anim_started
#define anim_error_format secondary_anim_error_format
#define find_page_name secondary_find_page_name
#define load_page_name secondary_load_page_name
#define render_frame_name secondary_render_frame_name
#define draw_frame_name secondary_draw_frame_name
#define num_frames_name secondary_num_frames_name
#define draw_anim_name secondary_draw_anim_name
#define get_palette_name secondary_get_palette_name
typedef char state_size[sizeof(struct anim_state) == 0x20994 ? 1 : -1];
#else
#define ENTRY(name) name
typedef char state_size[sizeof(struct anim_state) == 0x20992 ? 1 : -1];
#endif
typedef char header_size[sizeof(struct file_header) == 128 ? 1 : -1];
typedef char descriptor_size[sizeof(struct page_descriptor) == 6 ? 1 : -1];

extern struct anim_state *anim;
extern int anim_started;
extern char anim_error_format[];
extern const char find_page_name[], load_page_name[], render_frame_name[], draw_frame_name[],
    num_frames_name[], draw_anim_name[], get_palette_name[];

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
void Error(char *, ...);
#pragma aux Error modify exact [eax]
extern void *memcpy(void *, const void *, unsigned);
#ifdef ANIM_SECONDARY
#pragma intrinsic(memcpy)
void *SafeMalloc(unsigned long);
#pragma aux SafeMalloc modify exact [eax]
void SafeFree(void *);
#pragma aux SafeFree modify exact [eax]
#else
#pragma aux memcpy modify exact [eax ebx edx]
#endif

void ENTRY(check_anim_started)(const char *funcname)
{
    if (!anim_started)
        Error(anim_error_format, funcname);
}

uint16 ENTRY(find_page)(uint16 framenumber)
{
    uint16 i;
    check_anim_started(find_page_name);
    for (i = 0; i < anim->lpheader.nLps; i++)
        if (anim->LpArray[i].baseRecord <= framenumber &&
            anim->LpArray[i].baseRecord + anim->LpArray[i].nRecords > framenumber)
            return i;
    return i;
}

void ENTRY(load_page)(uint16 pagenumber, uint16 *pagepointer)
{
    int size;
    byte *buffer;
    check_anim_started(load_page_name);
    buffer = anim->buffer;
    if (anim->curlpnum != pagenumber) {
        anim->curlpnum = pagenumber;
        buffer += 0xb00u + ((unsigned)pagenumber * 0x10000u);
        size = sizeof(struct page_descriptor);
        memcpy(&anim->curlp, buffer, size);
        buffer += size + sizeof(uint16);
        memcpy(pagepointer, buffer, anim->curlp.nBytes + anim->curlp.nRecords * 2);
    }
}

/* The page stream uses an escape byte followed by a little-endian
 * word at a possibly odd address. Both variants read that word directly. */
#pragma pack(push, 1)
struct packed_word {
    uint16 value;
};
#pragma pack(pop)
#define EXTRA_BYTES(p) (((const struct packed_word *)((p) + 2))->value)

void ENTRY(play_run_skip_dump)(char *srcP, char *dstP)
{
    signed char cnt;
    unsigned short wordCnt;
    unsigned char pixel;

    /* Positive counts copy literals. Negative codes skip pixels or escape. */
nextOp:
    cnt = (signed char)*srcP++;
    if (cnt > 0)
        goto dump;
    if (cnt == 0)
        goto run;
    cnt = (signed char)((byte)cnt - 0x80);
    if (cnt == 0)
        goto longOp;
    dstP += cnt;
    goto nextOp;

dump:
    do {
        *dstP++ = *srcP++;
    } while (--cnt);
    goto nextOp;

run:
    wordCnt = (unsigned char)*srcP++;
    pixel = *srcP++;
    do {
        *dstP++ = pixel;
    } while (--wordCnt);
    goto nextOp;

longOp:
    wordCnt = ((const struct packed_word *)srcP)->value;
    srcP += sizeof(unsigned short);
    if ((short)wordCnt <= 0)
        goto notLongSkip;
    dstP += wordCnt;
    goto nextOp;

notLongSkip:
    if (wordCnt == 0)
        return;
    wordCnt -= 0x8000;
    if (wordCnt >= 0x4000)
        goto longRun;
    do {
        *dstP++ = *srcP++;
    } while (--wordCnt);
    goto nextOp;

longRun:
    wordCnt -= 0x4000;
    pixel = *srcP++;
    do {
        *dstP++ = pixel;
    } while (--wordCnt);
    goto nextOp;
}

void ENTRY(render_frame)(uint16 framenumber, uint16 *pagepointer)
{
    uint16 offset = 0;
    uint16 i, destframe;
    byte *ppointer;
    check_anim_started(render_frame_name);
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

void ENTRY(draw_frame)(uint16 framenumber)
{
    check_anim_started(draw_frame_name);
    load_page(find_page(framenumber), anim->thepage);
    render_frame(framenumber, anim->thepage);
}

void ENTRY(anim_load)(char *buffer)
{
    uint16 i;
    int size;
    if (!anim_started) {
#ifdef ANIM_SECONDARY
        anim = SafeMalloc(sizeof(*anim));
#endif
        anim_started = 1;
    }

    anim->buffer = (byte *)buffer;
    anim->curlpnum = 0xffff;
    anim->currentframe = -1;
    size = sizeof(struct file_header);
    memcpy(&anim->lpheader, buffer, size);
    buffer += size + 128;
    /* File palette entries contain B, G, R and one unused byte. */
    for (i = 0; i < 768; i += 3) {
        anim->pal[i + 2] = *buffer++;
        anim->pal[i + 1] = *buffer++;
        anim->pal[i] = *buffer++;
        buffer++;
    }
    size = sizeof(anim->LpArray);
    memcpy(anim->LpArray, buffer, size);
}

void ENTRY(anim_free)(void)
{
    if (anim_started) {
#ifdef ANIM_SECONDARY
        SafeFree(anim);
#endif
        anim_started = 0;
    }
}

int ENTRY(anim_num_frames)(void)
{
    check_anim_started(num_frames_name);
    return anim->lpheader.nRecords;
}

byte *ENTRY(anim_draw_frame)(int framenumber)
{
    int cnt;
    check_anim_started(draw_anim_name);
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

byte *ENTRY(anim_get_palette)(void)
{
    check_anim_started(get_palette_name);
    return anim->pal;
}
