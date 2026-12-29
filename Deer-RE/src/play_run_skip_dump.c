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
/* Packed loads adapted from EPB-RE 013d060742af3aeb8e4a4005a58d3c8727b99659. */
/* The page stream uses an escape byte followed by a little-endian
 * word at a possibly odd address. Watcom reads it directly. */
#pragma pack(push, 1)
struct packed_word {
    unsigned short value;
};
#pragma pack(pop)

void play_run_skip_dump(char *srcP, char *dstP)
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
    cnt = (signed char)((unsigned char)cnt - 0x80);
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
