//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment
Copyright (C) 2000, 2003 - Matt Saettler (EDuke Enhancements)

This file is part of Enhanced Duke Nukem 3D version 1.5 - Atomic Edition

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Original Source: 1996 - Todd Replogle
Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms

EDuke enhancements integrated: 04/13/2003 - Matt Saettler

Note: EDuke source was in transition.  Changes are in-progress in the
source as it is released.

*/

#include "player.h"
#include "sndstate.h"
#include "sndcards.h"

#define MODE_EOL 8
#define MENUSCREEN 2456
#define INGAMEDUKETHREEDEE 2499
#define PLUTOPAKSPRITE 2501
#define BONUSSCREEN 3240
#define VICTORY1 3260
#define PIPEBOMB_EXPLODE 14
#define DUKETALKTOBOSS 56
#define SQUISHED 69
#define SHOTGUN_FIRE 109
#define SHOTGUN_COCK 169
#define BONUS_SPEECH1 195
#define BONUS_SPEECH2 196
#define BONUS_SPEECH3 197
#define BONUS_SPEECH4 199
#define BOSSTALKTODUKE 230
#define FLY_BY 244
#define BONUSMUSIC 249
#define ENDSEQVOL3SND4 288
#define ENDSEQVOL3SND5 289
#define ENDSEQVOL3SND6 290
#define ENDSEQVOL3SND7 291
#define ENDSEQVOL3SND8 292
#define ENDSEQVOL3SND9 293

extern short myconnectindex, numplayers, from_bonus, connecthead, last_level, frags[16][16];
extern unsigned char eog, palette[], endingpal[], playerswhenstarted;
extern long volume_number, coop, lockout, player_skill, multimode;
extern int music_enabled, music_device;
extern volatile long totalclock;
extern long xdim, ydim, ototalclock, partime[], designertime[];
extern char player_names[][32], level_names[][33], score_text[];
extern volatile unsigned char KB_KeyDown[];
extern void KB_FlushKeyboardQueue(void);
extern long KB_KeyWaiting(void);
extern void palto(char, char, char, long), clearview(long), nextpage(void);
extern void setview(long, long, long, long), flushperms(void);
extern int FX_StopAllSounds(void), MUSIC_StopSong(void);
extern void FX_SetReverb(int), clearsoundlocks(void), sendscore(char *);
extern void rotatesprite(long, long, long, short, int, int, int, int, long, long, long, long);
extern int menutext(int, int, short, short, char *);
extern unsigned game_text(unsigned, unsigned, char *, unsigned char, short);
extern unsigned mini_text(unsigned, unsigned, char *, unsigned char, unsigned char);
extern void playanm(char *, char), screencapture(char *, char);
extern void sound(short), getpackets(void);
extern int rand(void), sprintf(char *, const char *, ...);

/* This is the linked Watcom writer. Its conversion scanner stops at
 * NUL after a trailing percent in the fixed bonus_percent_fmt. The next
 * call immediately overwrites the intermediate percentage. */
extern int format_statistics(char *, const char *, ...);
#pragma aux format_statistics "sprintf_";

struct BonusMotion {
    long words[30];
};
struct BonusBreath {
    long words[20];
};
extern const struct BonusMotion bonus_motion;
extern const struct BonusBreath bonus_breath;
extern char bonus_cinema2[], bonus_end1[], bonus_end2[];
extern char bonus_end3[], bonus_fans1[], bonus_fans2[];
extern char bonus_fans3[], bonus_fans4[], bonus_fans5[];
extern char bonus_team[], bonus_cinema3[], bonus_logo[];
extern char bonus_totals[], bonus_continue[], bonus_names[];
extern char bonus_kills_fmt[], decimal_fmt[], bonus_stats_fmt[];
extern char bonus_deaths[], capture_template[], bonus_completed[];
extern char bonus_time[], bonus_par[], bonus_designer[];
extern char bonus_time_fmt[], bonus_killed[], bonus_left[];
extern char bonus_count_fmt[], bonus_na[], bonus_found[];
extern char bonus_missed[], bonus_percent_fmt[];

/* The caller supplies a completed map and a valid player list. A map
 * with discovered secrets has a nonzero max_secret_rooms. */
void dobonus(char bonusonly)
{
    short t, r, gfx_offset;
    long i, y, xfragtotal, yfragtotal;
    short bonuscnt;
    /* The seventh five-word motion record aliases the first breathing
     * record. Keep the original stack ordering and expose both views
     * of these contiguous words through a Watcom anonymous union. */
    union {
        struct {
            struct BonusMotion motion;
            struct BonusBreath breath;
        };
        long words[50];
    } frames;

    frames.breath = bonus_breath;
    frames.motion = bonus_motion;
    bonuscnt = 0;
    for (t = 0; t < 64; t += 7)
        palto(0, 0, 0, t);
    setview(0, 0, xdim - 1, ydim - 1);
    clearview(0L);
    nextpage();
    flushperms();
    FX_StopAllSounds();
    clearsoundlocks();
    FX_SetReverb(0L);

    if (bonusonly)
        goto FRAGBONUS;
    if (numplayers < 2 && eog && from_bonus == 0)
        switch (volume_number) {
        case 0:
            if (lockout == 0) {
                clearview(0L);
                rotatesprite(0, 50 << 16, 65536L, 0, VICTORY1, 0, 0, 2 + 8 + 16 + 64 + 128, 0, 0,
                             xdim - 1, ydim - 1);
                nextpage();
                ps[myconnectindex].palette = endingpal;
                for (t = 63; t >= 0; t--)
                    palto(0, 0, 0, t);
                KB_FlushKeyboardQueue();
                totalclock = 0;

                while (1) {
                    clearview(0L);
                    rotatesprite(0, 50 << 16, 65536L, 0, VICTORY1, 0, 0, 2 + 8 + 16 + 64 + 128, 0,
                                 0, xdim - 1, ydim - 1);
                    if (totalclock > 390 && totalclock < 780)
                        for (t = 0; t < 35; t += 5)
                            if (frames.words[t + 2] && (totalclock % 390) > frames.words[t] &&
                                (totalclock % 390) <= frames.words[t + 1]) {
                                if (t == 10 && bonuscnt == 1) {
                                    sound(SHOTGUN_FIRE);
                                    sound(SQUISHED);
                                    bonuscnt++;
                                }
                                rotatesprite((unsigned long)frames.words[t + 3] << 16,
                                             (unsigned long)frames.words[t + 4] << 16, 65536L, 0,
                                             frames.words[t + 2], 0, 0, 2 + 8 + 16 + 64 + 128, 0, 0,
                                             xdim - 1, ydim - 1);
                            }
                    if (totalclock < 450 || totalclock >= 750) {
                        if (totalclock >= 750) {
                            rotatesprite(86 << 16, 59 << 16, 65536L, 0, VICTORY1 + 8, 0, 0,
                                         2 + 8 + 16 + 64 + 128, 0, 0, xdim - 1, ydim - 1);
                            if (totalclock >= 750 && bonuscnt == 2) {
                                sound(DUKETALKTOBOSS);
                                bonuscnt++;
                            }
                        }
                        for (t = 0; t < 20; t += 5)
                            if (frames.breath.words[t + 2] &&
                                (totalclock % 120) > frames.breath.words[t] &&
                                (totalclock % 120) <= frames.breath.words[t + 1]) {
                                if (t == 5 && bonuscnt == 0) {
                                    sound(BOSSTALKTODUKE);
                                    bonuscnt++;
                                }
                                rotatesprite((unsigned long)frames.breath.words[t + 3] << 16,
                                             (unsigned long)frames.breath.words[t + 4] << 16,
                                             65536L, 0, frames.breath.words[t + 2], 0, 0,
                                             2 + 8 + 16 + 64 + 128, 0, 0, xdim - 1, ydim - 1);
                            }
                    }
                    getpackets();
                    nextpage();
                    if (KB_KeyWaiting())
                        break;
                }
            }
            for (t = 0; t < 64; t++)
                palto(0, 0, 0, t);
            KB_FlushKeyboardQueue();
            ps[myconnectindex].palette = palette;
            rotatesprite(0, 0, 65536L, 0, 3292, 0, 0, 2 + 8 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
            nextpage();
            for (t = 63; t > 0; t--)
                palto(0, 0, 0, t);
            while (!KB_KeyWaiting())
                getpackets();
            for (t = 0; t < 64; t++)
                palto(0, 0, 0, t);
            MUSIC_StopSong();
            FX_StopAllSounds();
            clearsoundlocks();
            break;
        case 1:
            MUSIC_StopSong();
            clearview(0L);
            nextpage();
            if (lockout == 0) {
                playanm(bonus_cinema2, 1);
                KB_FlushKeyboardQueue();
                clearview(0L);
                nextpage();
            }
            sound(PIPEBOMB_EXPLODE);
            for (t = 0; t < 64; t++)
                palto(0, 0, 0, t);
            setview(0, 0, xdim - 1, ydim - 1);
            KB_FlushKeyboardQueue();
            ps[myconnectindex].palette = palette;
            rotatesprite(0, 0, 65536L, 0, 3293, 0, 0, 2 + 8 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
            nextpage();
            for (t = 63; t > 0; t--)
                palto(0, 0, 0, t);
            while (!KB_KeyWaiting())
                getpackets();
            for (t = 0; t < 64; t++)
                palto(0, 0, 0, t);
            break;
        case 3:
            setview(0, 0, xdim - 1, ydim - 1);
            MUSIC_StopSong();
            clearview(0L);
            nextpage();
            if (lockout == 0) {
                KB_FlushKeyboardQueue();
                playanm(bonus_end1, 8);
                clearview(0L);
                nextpage();
                playanm(bonus_end2, 10);
                clearview(0L);
                nextpage();
                playanm(bonus_end3, 11);
                clearview(0L);
                nextpage();
            }
            FX_StopAllSounds();
            clearsoundlocks();
            sound(ENDSEQVOL3SND4);
            KB_FlushKeyboardQueue();
            ps[myconnectindex].palette = palette;
            palto(0, 0, 0, 63);
            clearview(0L);
            menutext(160, 60, 0, 0, bonus_fans1);
            menutext(160, 60 + 16, 0, 0, bonus_fans2);
            menutext(160, 60 + 16 + 16, 0, 0, bonus_fans3);
            menutext(160, 70 + 16 + 16 + 16, 0, 0, bonus_fans4);
            menutext(160, 70 + 16 + 16 + 16 + 16, 0, 0, bonus_fans5);
            nextpage();
            for (t = 63; t > 0; t -= 3)
                palto(0, 0, 0, t);
            KB_FlushKeyboardQueue();
            while (!KB_KeyWaiting())
                getpackets();
            for (t = 0; t < 64; t += 3)
                palto(0, 0, 0, t);
            clearview(0L);
            nextpage();
            playanm(bonus_team, 4);
            KB_FlushKeyboardQueue();
            while (!KB_KeyWaiting())
                getpackets();
            clearview(0L);
            nextpage();
            palto(0, 0, 0, 63);
            FX_StopAllSounds();
            clearsoundlocks();
            KB_FlushKeyboardQueue();
            break;
        case 2:
            MUSIC_StopSong();
            clearview(0L);
            nextpage();
            if (lockout == 0) {
                for (t = 63; t >= 0; t--)
                    palto(0, 0, 0, t);
                playanm(bonus_cinema3, 2);
                KB_FlushKeyboardQueue();
                ototalclock = totalclock + 200u;
                while (totalclock < ototalclock)
                    getpackets();
                clearview(0L);
                nextpage();
                FX_StopAllSounds();
                clearsoundlocks();
            }
            playanm(bonus_logo, 3);
            if (lockout == 0 && !KB_KeyWaiting()) {
                sound(ENDSEQVOL3SND5);
                while (sample_state[ENDSEQVOL3SND5].lock >= 200)
                    getpackets();
                if (KB_KeyWaiting())
                    goto ENDANM;
                sound(ENDSEQVOL3SND6);
                while (sample_state[ENDSEQVOL3SND6].lock >= 200)
                    getpackets();
                if (KB_KeyWaiting())
                    goto ENDANM;
                sound(ENDSEQVOL3SND7);
                while (sample_state[ENDSEQVOL3SND7].lock >= 200)
                    getpackets();
                if (KB_KeyWaiting())
                    goto ENDANM;
                sound(ENDSEQVOL3SND8);
                while (sample_state[ENDSEQVOL3SND8].lock >= 200)
                    getpackets();
                if (KB_KeyWaiting())
                    goto ENDANM;
                sound(ENDSEQVOL3SND9);
                while (sample_state[ENDSEQVOL3SND9].lock >= 200)
                    getpackets();
            }
            KB_FlushKeyboardQueue();
            totalclock = 0;
            while (!KB_KeyWaiting() && totalclock < 120)
                getpackets();
        ENDANM:
            FX_StopAllSounds();
            clearsoundlocks();
            KB_FlushKeyboardQueue();
            clearview(0L);
            break;
        }

FRAGBONUS:
    ps[myconnectindex].palette = palette;
    KB_FlushKeyboardQueue();
    totalclock = 0;

    bonuscnt = 0;
    MUSIC_StopSong();
    FX_StopAllSounds();
    clearsoundlocks();
    if (playerswhenstarted > 1 && coop != 1) {
        if (!(music_enabled == 0 || music_device == NumSoundCards))
            sound(BONUSMUSIC);
        rotatesprite(0, 0, 65536L, 0, MENUSCREEN, 16, 0, 2 + 8 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
        rotatesprite(160 << 16, 34 << 16, 65536L, 0, INGAMEDUKETHREEDEE, 0, 0, 10, 0, 0, xdim - 1,
                     ydim - 1);
        rotatesprite((260) << 16, 36 << 16, 65536L, 0, PLUTOPAKSPRITE + 2, 0, 0, 2 + 8, 0, 0,
                     xdim - 1, ydim - 1);
        game_text(160, 58 + 2, bonus_totals, 0, 2 + 8 + 16);
        game_text(160, 58 + 10, level_names[(volume_number * 11) + last_level - 1], 0, 2 + 8 + 16);
        game_text(160, 165, bonus_continue, 0, 2 + 8 + 16);
        t = 0;
        mini_text(23, 80, bonus_names, 8, 2 + 8 + 16 + 128);
        for (i = 0; i < playerswhenstarted; i++) {
            sprintf(score_text, bonus_kills_fmt, i + 1);
            mini_text(92 + (i * 23), 80, score_text, 3, 2 + 8 + 16 + 128);
        }
        for (i = 0; i < playerswhenstarted; i++) {
            xfragtotal = 0;
            sprintf(score_text, decimal_fmt, i + 1);
            mini_text(30, 90 + t, score_text, 0, 2 + 8 + 16 + 128);
            mini_text(38, 90 + t, player_names[i], ps[i].palookup, 2 + 8 + 16 + 128);
            for (y = 0; y < playerswhenstarted; y++) {
                if (i == y) {
                    sprintf(score_text, bonus_kills_fmt, (long)ps[y].fraggedself);
                    mini_text(92 + (y * 23), 90 + t, score_text, 2, 2 + 8 + 16 + 128);
                    xfragtotal -= ps[y].fraggedself;
                } else {
                    sprintf(score_text, bonus_kills_fmt, (long)frags[i][y]);
                    mini_text(92 + (y * 23), 90 + t, score_text, 0, 2 + 8 + 16 + 128);
                    xfragtotal += frags[i][y];
                }
                if (myconnectindex == connecthead) {
                    sprintf(score_text, bonus_stats_fmt, i + 1, y + 1, (long)frags[i][y]);
                    sendscore(score_text);
                }
            }
            sprintf(score_text, bonus_kills_fmt, xfragtotal);
            mini_text(101 + (8 * 23), 90 + t, score_text, 2, 2 + 8 + 16 + 128);
            t += 7;
        }
        for (y = 0; y < playerswhenstarted; y++) {
            yfragtotal = 0;
            for (i = 0; i < playerswhenstarted; i++) {
                if (i == y)
                    yfragtotal += ps[i].fraggedself;
                yfragtotal += frags[i][y];
            }
            sprintf(score_text, bonus_kills_fmt, yfragtotal);
            mini_text(92 + (y * 23), 96 + (8 * 7), score_text, 2, 2 + 8 + 16 + 128);
        }
        mini_text(45, 96 + (8 * 7), bonus_deaths, 8, 2 + 8 + 16 + 128);
        nextpage();
        for (t = 0; t < 64; t += 7)
            palto(0, 0, 0, 63 - t);
        KB_FlushKeyboardQueue();
        while (KB_KeyWaiting() == 0)
            getpackets();
        if (KB_KeyDown[88]) {
            KB_KeyDown[88] = 0;
            screencapture(capture_template, 0);
        }
        if (bonusonly || multimode > 1)
            return;
        for (t = 0; t < 64; t += 7)
            palto(0, 0, 0, t);
    }
    if (bonusonly || multimode > 1)
        return;

    switch (volume_number) {
    case 1:
        gfx_offset = 5;
        break;
    default:
        gfx_offset = 0;
        break;
    }
    rotatesprite(0, 0, 65536L, 0, BONUSSCREEN + gfx_offset, 0, 0, 2 + 8 + 16 + 64 + 128, 0, 0,
                 xdim - 1, ydim - 1);
    menutext(160, 20 - 6, 0, 0, &level_names[(volume_number * 11) + last_level - 1][0]);
    menutext(160, 36 - 6, 0, 0, bonus_completed);
    game_text(160, 192, bonus_continue, 16, 2 + 8 + 16);
    if (!(music_enabled == 0 || music_device == NumSoundCards))
        sound(BONUSMUSIC);
    nextpage();
    KB_FlushKeyboardQueue();
    for (t = 0; t < 64; t++)
        palto(0, 0, 0, 63 - t);
    bonuscnt = 0;
    totalclock = 0;

    while (1) {
        if (ps[myconnectindex].gm & MODE_EOL) {
            rotatesprite(0, 0, 65536L, 0, BONUSSCREEN + gfx_offset, 0, 0, 2 + 8 + 16 + 64 + 128, 0,
                         0, xdim - 1, ydim - 1);
            if (totalclock > (1000000000L) && totalclock < (1000000320L)) {
                switch ((totalclock >> 4) % 15) {
                case 0:
                    if (bonuscnt == 6) {
                        bonuscnt++;
                        sound(SHOTGUN_COCK);
                        switch (rand() & 3) {
                        case 0:
                            sound(BONUS_SPEECH1);
                            break;
                        case 1:
                            sound(BONUS_SPEECH2);
                            break;
                        case 2:
                            sound(BONUS_SPEECH3);
                            break;
                        case 3:
                            sound(BONUS_SPEECH4);
                            break;
                        }
                    }
                /* Fall through to draw the first closing frame. */
                case 1:
                case 4:
                case 5:
                    rotatesprite(199 << 16, 31 << 16, 65536L, 0, BONUSSCREEN + 3 + gfx_offset, 0, 0,
                                 2 + 8 + 16 + 64 + 128, 0, 0, xdim - 1, ydim - 1);
                    break;
                case 2:
                case 3:
                    rotatesprite(199 << 16, 31 << 16, 65536L, 0, BONUSSCREEN + 4 + gfx_offset, 0, 0,
                                 2 + 8 + 16 + 64 + 128, 0, 0, xdim - 1, ydim - 1);
                    break;
                }
            } else if (totalclock > (10240 + 120L))
                break;
            else {
                switch ((totalclock >> 5) & 3) {
                case 1:
                case 3:
                    rotatesprite(199 << 16, 31 << 16, 65536L, 0, BONUSSCREEN + 1 + gfx_offset, 0, 0,
                                 2 + 8 + 16 + 64 + 128, 0, 0, xdim - 1, ydim - 1);
                    break;
                case 2:
                    rotatesprite(199 << 16, 31 << 16, 65536L, 0, BONUSSCREEN + 2 + gfx_offset, 0, 0,
                                 2 + 8 + 16 + 64 + 128, 0, 0, xdim - 1, ydim - 1);
                    break;
                }
            }
            menutext(160, 20 - 6, 0, 0, &level_names[(volume_number * 11) + last_level - 1][0]);
            menutext(160, 36 - 6, 0, 0, bonus_completed);
            game_text(160, 192, bonus_continue, 16, 2 + 8 + 16);
            if (totalclock > (60 * 3)) {
                game_text(10, 59 + 9, bonus_time, 0, 2 + 8 + 16);
                game_text(10, 69 + 9, bonus_par, 0, 2 + 8 + 16);
                game_text(10, 78 + 9, bonus_designer, 0, 2 + 8 + 16);
                if (bonuscnt == 0)
                    bonuscnt++;
                if (totalclock > (60 * 4)) {
                    if (bonuscnt == 1) {
                        bonuscnt++;
                        sound(PIPEBOMB_EXPLODE);
                    }
                    sprintf(score_text, bonus_time_fmt,
                            (ps[myconnectindex].player_par / (26 * 60)) % 60,
                            (ps[myconnectindex].player_par / 26) % 60);
                    game_text((320 >> 2) + 71, 60 + 9, score_text, 0, 2 + 8 + 16);
                    sprintf(score_text, bonus_time_fmt,
                            (partime[volume_number * 11 + last_level - 1] / (26 * 60)) % 60,
                            (partime[volume_number * 11 + last_level - 1] / 26) % 60);
                    game_text((320 >> 2) + 71, 69 + 9, score_text, 0, 2 + 8 + 16);
                    sprintf(score_text, bonus_time_fmt,
                            (designertime[volume_number * 11 + last_level - 1] / (26 * 60)) % 60,
                            (designertime[volume_number * 11 + last_level - 1] / 26) % 60);
                    game_text((320 >> 2) + 71, 78 + 9, score_text, 0, 2 + 8 + 16);
                }
            }
            if (totalclock > (60 * 6)) {
                game_text(10, 94 + 9, bonus_killed, 0, 2 + 8 + 16);
                game_text(10, 99 + 4 + 9, bonus_left, 0, 2 + 8 + 16);
                if (bonuscnt == 2) {
                    bonuscnt++;
                    sound(FLY_BY);
                }
                if (totalclock > (60 * 7)) {
                    if (bonuscnt == 3) {
                        bonuscnt++;
                        sound(PIPEBOMB_EXPLODE);
                    }
                    sprintf(score_text, bonus_count_fmt, (long)ps[myconnectindex].actors_killed);
                    game_text((320 >> 2) + 70, 93 + 9, score_text, 0, 2 + 8 + 16);
                    if (player_skill > 3) {
                        sprintf(score_text, bonus_na);
                        game_text((320 >> 2) + 70, 99 + 4 + 9, score_text, 0, 2 + 8 + 16);
                    } else {
                        if ((ps[myconnectindex].max_actors_killed -
                             ps[myconnectindex].actors_killed) < 0)
                            sprintf(score_text, bonus_count_fmt, (long)0);
                        else
                            sprintf(score_text, bonus_count_fmt,
                                    (long)ps[myconnectindex].max_actors_killed -
                                        ps[myconnectindex].actors_killed);
                        game_text((320 >> 2) + 70, 99 + 4 + 9, score_text, 0, 2 + 8 + 16);
                    }
                }
            }
            if (totalclock > (60 * 9)) {
                game_text(10, 120 + 9, bonus_found, 0, 2 + 8 + 16);
                game_text(10, 130 + 9, bonus_missed, 0, 2 + 8 + 16);
                if (bonuscnt == 4)
                    bonuscnt++;
                if (totalclock > (60 * 10)) {
                    if (bonuscnt == 5) {
                        bonuscnt++;
                        sound(PIPEBOMB_EXPLODE);
                    }
                    sprintf(score_text, bonus_count_fmt, (long)ps[myconnectindex].secret_rooms);
                    game_text((320 >> 2) + 70, 120 + 9, score_text, 0, 2 + 8 + 16);
                    if (ps[myconnectindex].secret_rooms > 0)
                        format_statistics(score_text, bonus_percent_fmt,
                                          (long)(100 * ps[myconnectindex].secret_rooms /
                                                 ps[myconnectindex].max_secret_rooms));
                    sprintf(score_text, bonus_count_fmt,
                            (long)ps[myconnectindex].max_secret_rooms -
                                ps[myconnectindex].secret_rooms);
                    game_text((320 >> 2) + 70, 130 + 9, score_text, 0, 2 + 8 + 16);
                }
            }
            if (totalclock > 10240 && totalclock < 10240 + 10240)
                totalclock = 1024;
            if (KB_KeyWaiting() && totalclock > (60 * 2)) {
                if (KB_KeyDown[88]) {
                    KB_KeyDown[88] = 0;
                    screencapture(capture_template, 0);
                }
                if (totalclock < (60 * 13)) {
                    KB_FlushKeyboardQueue();
                    totalclock = (60 * 13);
                } else if (totalclock < (1000000000L))
                    totalclock = (1000000000L);
            }
        } else
            break;
        nextpage();
    }
}
