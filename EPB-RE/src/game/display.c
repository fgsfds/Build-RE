/*
 * Adapted from the timer and text helpers in
 * NBlood/Redneck-Rampage-RE game1.c (revision linked below).
 * Timer callback also follows Deer-RE src/next_counter.c (b2b6895).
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/fe4012ed8b49d6a2aa78cbca20b6722fd9ba2a97/game1.c
 */

#include "ts_task.h"

extern volatile unsigned long totalclock;
extern task *timer_handle;
#pragma aux TS_ScheduleTask modify exact [eax ebx ecx edx];
#pragma aux TS_Dispatch modify exact [eax];
#pragma aux TS_Shutdown modify exact [eax];
#pragma aux TS_Terminate modify exact [eax];

void advance_clock_counter(task *timer)
{
    (void)timer;
    /* The interrupt reads the volatile counter before the memory increment. */
    totalclock++;
}

void start_game_timer(void)
{
    timer_handle = TS_ScheduleTask(advance_clock_counter, 120, 1, 0);
    TS_Dispatch();
}

void stop_game_timer(void)
{
    if (timer_handle)
        TS_Terminate(timer_handle);
    timer_handle = 0;
    TS_Shutdown();
}

extern short tile_width[];
extern int xdim, ydim;
extern int ascii_upper(int);
extern char *ltoa(long, char *, unsigned);
/* Game text sign-extends its short drawing flags to the full stack slot. */
extern void draw_text_tile(long, long, long, short, int, int, int, int, long, long, long, long);
#pragma aux draw_text_tile "rotatesprite_" modify exact [eax edx ebx ecx];

#define STARTALPHANUM 1025
#define ENDALPHANUM 1118
#define MINIFONT 1025
#define SHADED_MINIFONT 3072

/* The large font starts at 'A' in EPB. Keep the digit tests after the
 * range checks as emitted, even though a leading digit fails the check.
 * The palette variant shares the normal renderer's final return. */
unsigned game_text(unsigned x, unsigned y, char *text, unsigned char shade, short flags)
{
    short tile, width;
    char centre, *start;

    centre = (x == 160);
    width = 0;
    start = text;

    if (centre) {
        while (*text) {
            if (*text == ' ') {
                width += 5;
                text++;
                continue;
            }
            tile = *text - 'A' + STARTALPHANUM;

            if (tile < STARTALPHANUM || tile > ENDALPHANUM)
                break;

            if (*text >= '0' && *text <= '9')
                width += 8;
            else
                width += tile_width[tile] / 2;
            text++;
        }

        text = start;
        x = 160 - (width >> 1);
    }

    while (*text) {
        if (*text == ' ') {
            x += 5;
            text++;
            continue;
        }
        tile = *text - 'A' + STARTALPHANUM;

        if (tile < STARTALPHANUM || tile > ENDALPHANUM)
            break;

        draw_text_tile((long)(x << 16), (long)(y << 16), 32768L, 0, tile, shade, 0, flags, 0, 0,
                       xdim - 1, ydim - 1);

        if (*text >= '0' && *text <= '9')
            x += 8;
        else
            x += tile_width[tile] / 2;

        text++;
    }

    return x;
}

unsigned game_text_palette(unsigned x, unsigned y, char *text, unsigned char shade,
                           unsigned char palette)
{
    short tile, width;
    char centre, *start;

    centre = (x == 160);
    width = 0;
    start = text;

    if (centre) {
        while (*text) {
            if (*text == ' ') {
                width += 5;
                text++;
                continue;
            }
            tile = *text - 'A' + STARTALPHANUM;

            if (tile < STARTALPHANUM || tile > ENDALPHANUM)
                break;

            if (*text >= '0' && *text <= '9')
                width += 8;
            else
                width += tile_width[tile];
            text++;
        }

        text = start;
        x = 160 - (width >> 1);
    }

    while (*text) {
        if (*text == ' ') {
            x += 5;
            text++;
            continue;
        }
        tile = *text - 'A' + STARTALPHANUM;

        if (tile < STARTALPHANUM || tile > ENDALPHANUM)
            break;

        draw_text_tile((long)(x << 16), (long)(y << 16), 65536L, 0, tile, shade, palette, 26, 0,
                       0, xdim - 1, ydim - 1);
        if (*text >= '0' && *text <= '9')
            x += 8;
        else
            x += tile_width[tile];

        text++;
    }

    return x;
}

/* Count only glyphs. The highlighted glyph ends the line and does
 * not contribute to the centering width or the returned cursor. */
unsigned game_text_part(unsigned x, unsigned y, char *text, unsigned char shade,
                        short highlight)
{
    short tile, width, glyph;
    char centre, *start;

    centre = (x == 160);
    width = 0;
    start = text;
    glyph = 0;

    if (centre) {
        while (*text) {
            if (glyph == highlight)
                break;

            if (*text == ' ') {
                width += 5;
                text++;
                continue;
            }
            tile = *text - 'A' + STARTALPHANUM;

            if (tile < STARTALPHANUM || tile > ENDALPHANUM)
                break;

            width += tile_width[tile];
            text++;
            glyph++;
        }

        text = start;
        x = 160 - (width >> 1);
    }

    glyph = 0;
    while (*text) {
        if (*text == ' ') {
            x += 5;
            text++;
            continue;
        }
        tile = *text - 'A' + STARTALPHANUM;

        if (tile < STARTALPHANUM || tile > ENDALPHANUM)
            break;

        if (glyph == highlight) {
            draw_text_tile((long)(x << 16), (long)(y << 16), 65536L, 0, tile, shade, 1, 26, 0,
                           0, xdim - 1, ydim - 1);
            break;
        } else
            draw_text_tile((long)(x << 16), (long)(y << 16), 65536L, 0, tile, shade, 0, 26, 0,
                           0, xdim - 1, ydim - 1);

        x += tile_width[tile];

        text++;
        glyph++;
    }

    return x;
}

/* Both small fonts capitalize the caller's buffer in place. */
unsigned mini_text(unsigned x, unsigned y, char *text, unsigned char palette,
                   unsigned char flags)
{
    short tile;

    while (*text) {
        *text = ascii_upper(*text);
        if (*text == ' ') {
            x += 5;
            text++;
            continue;
        }
        tile = *text - '!' + MINIFONT;

        draw_text_tile((long)(x << 16), (long)(y << 16), 65536L, 0, tile, 0, palette, flags, 0,
                       0, xdim - 1, ydim - 1);
        x += 4;

        text++;
    }
    return x;
}

unsigned mini_text_shaded(unsigned x, unsigned y, char *text, unsigned char shade,
                          unsigned char palette, unsigned char flags)
{
    short tile;

    while (*text) {
        *text = ascii_upper(*text);
        if (*text == ' ') {
            x += 5;
            text++;
            continue;
        }
        tile = *text - '!' + SHADED_MINIFONT;

        draw_text_tile((long)(x << 16), (long)(y << 16), 65536L, 0, tile, shade, palette, flags,
                       0, 0, xdim - 1, ydim - 1);
        x += 4;

        text++;
    }
    return x;
}

void game_number(long x, long y, long value, unsigned char shade)
{
    char buffer[12];
    ltoa(value, buffer, 10);
    game_text(x, y, buffer, shade, 26);
}

extern char ready2send, escape_pressed;
extern short connecthead, connectpoint2[], myconnectindex;
extern char packbuf[];
extern void getpackets(void);
#pragma aux getpackets modify exact [eax];
extern void sendpacket(long, char *, long);
#pragma aux sendpacket modify exact [eax edx ebx];

void leave_session(void)
{
    long peer, attempt;
    unsigned long start;

    ready2send = 0;
    for (attempt = 0; attempt < 8; ++attempt) {
        start = totalclock;
        while ((long)totalclock < (long)(start + 4))
            getpackets();
        if (escape_pressed)
            return;
        packbuf[0] = 127;
        for (peer = connecthead; peer >= 0; peer = connectpoint2[peer])
            if (peer != myconnectindex)
                sendpacket(peer, packbuf, 1);
    }
}

extern char *strcpy(char *, const char *);
#pragma aux strcpy modify exact [eax edx];
extern char messages[4][128];
extern short lifetime[4];
extern unsigned char text_changed;

/* Four 128-byte slots. The caller supplies a terminated message that fits. */
void post_message(const char *text)
{
    int i = 3;

    /* Enter through the test so Watcom keeps the shared loop condition. */
    goto remaining;
shift:
    strcpy(messages[i], messages[i - 1]);
    lifetime[i] = lifetime[i - 1];
    --i;
remaining:
    if (i > 0)
        goto shift;

    strcpy(messages[0], text);
    lifetime[0] = 180;
    text_changed = 1;
}
