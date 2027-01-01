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

#include "actors.h"

#define TIMBRE_BANK_SIZE 8000
#define NITEVISION_ONOFF 213
#define MIRROR 560
#define MAXPLAYERS 16
#define TICRATE 120

extern unsigned char ready2send, palette[], loadfromgrouponly;
extern short myconnectindex, numplayers;
extern long xdim, ydim, multimode;
extern void KB_FlushKeyboardQueue(void), setview(long, long, long, long);
extern void clearview(long), palto(char, char, char, long), flushperms(void), nextpage(void);
extern int MUSIC_StopSong(void);
extern void waitforeverybody(void), sound(short);
extern int kopen4load(const char *, char);
extern long kread(int, void *, long), kfilelength(int);
extern void kclose(int), MUSIC_RegisterTimbreBank(char *);
extern char timbre_file[];
extern int save_results(void);
extern void SoundShutdown(void), MusicShutdown(void), uninittimer(void), uninitengine(void);
extern void CONTROL_Shutdown(void), CONFIG_WriteSetup(void), KB_Shutdown(void);
extern long *labelcode;
extern char *mymembuf, *label, confilename[], writing_defaults[];
extern void loadefs(char *, char *);
extern int printf(const char *, ...), puts(const char *);
extern long const_visibility, impact_damage, max_player_health, max_armour_amount;
extern long default_limit_a, default_limit_b, running_speed;
extern long blast_radius_1, pipebombblastradius, blast_radius_3, tripbombblastradius;
extern long blast_radius_5, blast_radius_6, seenineblastradius, numfreezebounces;
extern unsigned char camerashitable, freezerhurtowner, lasermode;
extern short spriteqamount;
extern char startup_header[], abort_help[], loading_art[], art_path[], progress_line[];
extern char loading_palette[], network_ready[], start_music[], start_sound[];
extern char opening_data[], data_error[], trigger_message[], data_ready[], load_profiles[];
extern long no_sound, no_music, SoundToggle, ControllerType;
extern int music_enabled;
extern short tilesizx[], tilesizy[];
extern unsigned char playerreadyflag[MAXPLAYERS], networkmode;
extern long background_ready;
extern void KB_Startup(void), CONFIG_GetSetupFilename(void), CONFIG_ReadSetup(void);
extern void CONTROL_Startup(int, long (*)(void), long);
extern long GetTime(void);
extern void initengine(void), inittimer(void), loadpics(char *);
extern void genspriteremaps(void), readsavenames(void);
extern int read_menu_palettes(void);
extern void initmultiplayers(long, long, long), SetupGameButtons(void);
extern void MusicStartup(void), SoundStartup(void), getnames(void), resetplayerstats(short);
extern int read_game_data(int);
extern void trigger_handler(const char *);
extern unsigned wrap_strlen(const char *);
extern void genericmultifunction(long, char *, long, long);

void Logo(void)
{
    ready2send = 0;
    KB_FlushKeyboardQueue();
    setview(0, 0, xdim - 1, ydim - 1);
    clearview(0L);
    palto(0, 0, 0, 63);
    flushperms();
    nextpage();
    MUSIC_StopSong();

    if (multimode > 1)
        nextpage();
    waitforeverybody();
    flushperms();
    clearview(0L);
    nextpage();
    ps[myconnectindex].palette = palette;
    sound(NITEVISION_ONOFF);
    palto(0, 0, 0, 0);
    clearview(0L);
}

/* The supplied bank must fit the original 8000-byte stack buffer.
 * The game reads its full file length before calling the audio driver. */
void loadtmb(void)
{
    char tmb[TIMBRE_BANK_SIZE];
    int fil;
    long len;
    fil = kopen4load(timbre_file, 0);
    if (fil == -1)
        return;
    len = kfilelength(fil);
    kread(fil, tmb, len);
    MUSIC_RegisterTimbreBank(tmb);
    kclose(fil);
}

void Shutdown(void)
{
    save_results();
    SoundShutdown();
    MusicShutdown();
    uninittimer();
    uninitengine();
    CONTROL_Shutdown();
    CONFIG_WriteSetup();
    KB_Shutdown();
}

/* Before loading a map, the compiler borrows the hit, sector and
 * sprite arrays for its script text, label offsets and names. */
void compilecons(void)
{
    mymembuf = (char *)&hittype[0];
    labelcode = (long *)&sector[0];
    label = (char *)&sprite[0];
    loadefs(confilename, mymembuf);
    if (loadfromgrouponly) {
        printf(writing_defaults);
        loadefs(confilename, mymembuf);
    }
}

void game_defaults(void)
{
    const_visibility = 512;
    impact_damage = 100;
    max_player_health = 1;
    max_armour_amount = 1;
    default_limit_a = 500;
    default_limit_b = 500;
    running_speed = 40000;
    blast_radius_1 = 1024;
    pipebombblastradius = 1024;
    blast_radius_3 = 1024;
    tripbombblastradius = 1024;
    blast_radius_5 = 1024;
    blast_radius_6 = 1024;
    seenineblastradius = 1024;
    camerashitable = 1;
    freezerhurtowner = 1;
    numfreezebounces = 3;
    lasermode = 1;
    spriteqamount = 64;
}

void Startup(void)
{
    int i;
    puts(startup_header);
    KB_Startup();
    compilecons();
    game_defaults();
    CONFIG_GetSetupFilename();
    CONFIG_ReadSetup();

    if (no_sound)
        SoundToggle = 0;
    if (no_music)
        music_enabled = 0;
    CONTROL_Startup((unsigned char)ControllerType, &GetTime, TICRATE);
    initengine();
    inittimer();
    puts(abort_help);
    puts(loading_art);
    loadpics(art_path);
    puts(progress_line);
    puts(loading_palette);
    genspriteremaps();
    read_menu_palettes();
    puts(progress_line);
    readsavenames();

    background_ready = 0;
    tilesizx[MIRROR] = tilesizy[MIRROR] = 0;
    for (i = 0; i < MAXPLAYERS; i++)
        playerreadyflag[i] = 0;
    initmultiplayers(0, 0, 0);
    if (numplayers > 1)
        puts(network_ready);
    ps[myconnectindex].palette = palette;
    SetupGameButtons();
    if (networkmode == 255)
        networkmode = 1;

    puts(start_music);
    MusicStartup();
    puts(start_sound);
    SoundStartup();

    puts(opening_data);
    if (read_game_data(0) == -1) {
        puts(data_error);
        trigger_handler(trigger_message);
    } else
        puts(data_ready);
    loadtmb();
    puts(load_profiles);
    getnames();
    resetplayerstats(myconnectindex);
}

void sendscore(char *s)
{
    if (numplayers > 1)
        genericmultifunction(-1, s, wrap_strlen(s) + 1, 5);
}
