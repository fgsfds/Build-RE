/*
Copyright (C) 2010-2019 EDuke32 developers and contributors
Copyright (C) 2019 Nuke.YKT, sirlemonhead

This file is part of PCExhumed.

PCExhumed is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License version 2
as published by the Free Software Foundation.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.
*/

/* Sample handling adapted from PCExhumed sound.cpp (NBlood 6f382f3).
 * The DOS releases use the Miles sample API. See licenses/GPL-2.0.txt. */
#include "build95.h"
#include "sound.h"
#include "cache1d.h"
#include "player.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#pragma pack(1)
typedef struct {
    short nSprite;
    short nSound;
    short f_4;
    short nAngle;
    short f_8;
    short f_a;
    short f_c;
    void *hFX;
    int f_12;
    int pitch;
    int nClock;
    int x;
    int y;
    int z;
    short nSector;
    short nChannel;
    char pad[18];
} ActiveSound;
#pragma pack()

typedef char ActiveSoundSize[sizeof(ActiveSound) == 64 ? 1 : -1];

#ifdef RELEASE_SEPT
#define STATIC_SOUNDS 76
#else
#define STATIC_SOUNDS 80
#endif

short gMusicVolume = 200;
short gFXVolume = 200;
short nSoundsPlaying = 0;
short nAmbientChannel = -1;
short nLocalChan = 0;
char *SoundFiles[STATIC_SOUNDS] = {
    "spl_big", "spl_smal", "bubble_l", "grn_drop", "p_click", "grn_roll",
    "cosprite", "m_chant0", "anu_icu", "item_reg", "item_spe", "item_key",
    "torch_on", "jon_bnst", "jon_gasp", "jon_land", "jon_gags", "jon_fall",
    "jon_drwn", "jon_air1", "jon_glp1", "jon_bbwl", "jon_pois", "amb_ston",
    "cat_icu", "bubble_h", "set_land", "jon_hlnd", "jon_laf2", "spi_jump",
    "jon_scub", "item_use", "tr_arrow", "swi_foot", "swi_ston", "swi_wtr1",
    "tr_fire", "m_skull5", "spi_atak", "anu_hit", "fishdies", "scrp_icu",
    "jon_wade", "amb_watr", "tele_1", "wasp_stg", "res", "drum4",
    "rex_icu", "m_hits_u", "q_tail",
#ifdef RELEASE_SEPT
    "dr_alin1",
#else
    "vatr_mov",
#endif
    "jon_hit3", "jon_t_2", "jon_t_1", "jon_t_5", "jon_t_6", "jon_t_8",
    "jon_t_4", "rasprit1", "jon_fdie", "wijaf1", "ship_1", "saw_on",
    "ra_on", "amb_ston", "vatr_stp", "mana1", "mana2", "ammo",
    "pot_pc1", "pot_pc2", "weapon", "alarm", "tick1", "scrp_zap",
#ifndef RELEASE_SEPT
    "jon_t_3", "jon_laf1", "blasted", "jon_air2",
#endif
};
short active_song = -1;
short nLocalSectFlags = 0;

extern short bNoSound;
extern long soundx, soundy, soundz;
extern int soundsect;
extern volatile long totalclock;
extern short sintable[2048];
extern void *dig;
extern void *mdi;
extern void *S;
extern short nDistTable[];
extern int nSoundCount;
extern int nActiveSounds;
extern void *handle;
extern long SoundBuf[];
extern unsigned short SectFlag[];
extern short nDronePitch;
extern ActiveSound sActiveSound[8];
extern int nNextFreq;
extern short nSwirlyFrames;

extern char AIL_error[];
extern void *__cdecl AIL_allocate_sample_handle(void *driver);
extern void __cdecl AIL_shutdown(void);
extern void __cdecl AIL_end_sequence(void *S);
extern void __cdecl AIL_set_sequence_volume(void *S, int vol, int ms);
extern int __cdecl AIL_sample_status(void *h);
extern void __cdecl AIL_set_sample_volume(void *h, int vol);
extern void __cdecl AIL_set_sample_playback_rate(void *h, int rate);
extern void __cdecl AIL_set_sample_pan(void *h, int pan);
extern void __cdecl AIL_end_sample(void *h);
extern void __cdecl AIL_lock(void);
extern void __cdecl AIL_unlock(void);
extern void _nfree(void *p);
extern void *__cdecl AIL_install_MDI_INI(void);
extern void *__cdecl AIL_allocate_sequence_handle(void *driver);
extern void __cdecl AIL_init_sample(void *h);
extern int __cdecl AIL_set_sample_file(void *h, void *buf, int block);
extern void __cdecl AIL_set_sample_loop_count(void *h, int count);
extern void __cdecl AIL_start_sample(void *h);
extern short PlayFX2(int sound, int spr);
extern int __cdecl AIL_sample_playback_rate(void *h);

#ifndef RELEASE_SEPT
int SoundCardActive(void) {
    return dig != 0;
}
#endif

void CreateDistTable(void) {
    int i;
    int val = 260;

    for (i = 0; i < 256; i++) {
        if (val > 0xff00) {
            nDistTable[i] = 0xff;
        } else {
            nDistTable[i] = (short)(val >> 8);
            val *= val;
            val >>= 8;
        }
    }
}

void InitSoundInfo(void) {
    int i;

    memset(sActiveSound, 0xff, sizeof(sActiveSound));
    for (i = 0; i < 8; i++) {
        sActiveSound[i].nChannel = i;
        sActiveSound[i].hFX = AIL_allocate_sample_handle(dig);
    }
    nActiveSounds = i;
    handle = AIL_allocate_sample_handle(dig);
}

#ifdef RELEASE_SEPT
extern void LoadStaticSounds(void);
#endif
extern void __cdecl AIL_startup(void);
extern int __cdecl AIL_set_preference(int id, int val);
extern void *__cdecl AIL_install_DIG_INI(void);
extern int nTotalSoundBytes;
extern short nCreepyTimer;

void InitFX(void) {
    AIL_startup();
    if (bNoSound) {
        dig = 0;
        return;
    }
    CreateDistTable();
    AIL_set_preference(1, 1);
    AIL_set_preference(8, 0);
    AIL_set_preference(7, 1);
    dig = AIL_install_DIG_INI();
    if (!dig) {
#ifndef RELEASE_SEPT
        DebugOut("Error initializing sound card!\n");
#endif
        printf("Error initializing sound card!\n");
#ifndef RELEASE_SEPT
        DebugOut("ERROR: %s\n", AIL_error);
#endif
        return;
    }
    InitSoundInfo();
    nTotalSoundBytes = 0;
    nSoundCount = 0;
#ifdef RELEASE_SEPT
    LoadStaticSounds();
#endif
    nCreepyTimer = 450;
}

void UnInitFX(void) {
    AIL_shutdown();
}

void InitMusic(void) {
    if (bNoSound) {
        mdi = 0;
        return;
    }
    mdi = AIL_install_MDI_INI();
    if (!mdi) {
        printf("AIL_install midi failed\n");
        return;
    }
    S = AIL_allocate_sequence_handle(mdi);
    if (!S) {
        printf("Midi handle failed");
    }
}

void UnInitMusic(void) {
    if (mdi) {
        AIL_end_sequence(S);
    }
}

void FadeSong(void) {
    AIL_set_sequence_volume(S, 0, 1000);
}

extern char pMusicBuf[45000];
extern char message_text[];
extern short message_timer;
extern int __cdecl AIL_init_sequence(void *seq, void *data, int index);
extern void __cdecl AIL_start_sequence(void *seq);
extern void __cdecl AIL_set_sequence_loop_count(void *seq, int count);
extern char szSoundName[][8];

int LoadSong(char *name) {
    FILE *fp;

    if (!mdi) {
        return 0;
    }
    AIL_end_sequence(S);
    fp = fopen(name, "rb");
    if (!fp) {
        sprintf(message_text, "Unable to midi open file '%s'!\n", name);
        message_timer = 1000;
        return 0;
    }
    /* The DOS code tests the item count against the buffer size even
     * though it requests a single item. Keep that historical test. */
    if (fread(pMusicBuf, sizeof(pMusicBuf), 1, fp) == sizeof(pMusicBuf)) {
        sprintf(message_text, "Programmer error: not enough memory allocated for song file.\n");
        message_timer = 1000;
        fclose(fp);
        return 0;
    }
    fclose(fp);
    AIL_init_sequence(S, pMusicBuf, 0);
    AIL_start_sequence(S);
    AIL_set_sequence_loop_count(S, 0);
    AIL_set_sequence_volume(S, gMusicVolume >> 1, 0);
    return 1;
}

/* The caller passes the lock in EBX, handle in EAX and size in EDX.
 * allocache stores the new cache cursor from EBX and returns with that
 * value intact. The diagnostic below uses this cursor. */
extern long reserveSound(unsigned char *lock, long *handle, long bytes);
#pragma aux reserveSound "allocache_" parm [ebx] [eax] [edx] value [ebx] modify exact [eax ebx edx];

int LoadSound(char *name) {
    int i;
    char path[32], *p;
    long file, size, cursor;

    if (!dig) {
        return 0;
    }
    for (i = 0; i < nSoundCount; i++) {
        if (!strnicmp(szSoundName[i], name, 8)) {
            return i;
        }
    }
    if (i >= 200) {
        bail2dos("Too many sounds being loaded... increase array size\n");
    }
    strncpy(szSoundName[i], name, 8);
    path[0] = 0;
    strncat(path, name, 8);
    /* The original scan starts on the terminator. */
    p = path + strlen(path);
    while ((int)(signed char)*p == ' ' && p != path) {
        *p-- = 0;
    }
    strcat(path, ".voc");
    file = kopen4load(path, 1);
    if (file != -1) {
        size = kfilelength(file);
        /* The DOS call supplies the same address in EAX and EBX.
         * The cache lock therefore aliases the low byte of the handle. */
        cursor = reserveSound((unsigned char *)&SoundBuf[i], &SoundBuf[i], size);
        if (!SoundBuf[i]) {
#ifdef RELEASE_SEPT
            printf("Error allocating buf '%s' to %ld  (size=%ld)!\n", path, cursor, size);
            exit(0);
#else
            bail2dos("Error allocating buf '%s' to %ld  (size=%ld)!\n", path, cursor, size);
#endif
        }
        if (kread(file, (void *)SoundBuf[i], size) != size) {
#ifdef RELEASE_SEPT
            printf("Error reading '%s'!\n", path);
            exit(0);
#else
            bail2dos("Error reading '%s'!\n", path);
#endif
        }
    } else {
        bail2dos("Unable to open sound '%s'!\n", path);
        SoundBuf[i] = 0;
        return -1;
    }
    kclose(file);
    nSoundCount++;
    return i;
}

void FreeSounds(void) {
    short i;
    for (i = 0; i < nSoundCount; i++) {
        _nfree((void *)SoundBuf[i]);
    }
}

#ifdef RELEASE_SEPT
void LoadStaticSounds(void) {
#else
void LoadFX(void) {
#endif
    int i;

    if (dig) {
        for (i = 0; i < STATIC_SOUNDS; i++) {
            StaticSound[i] = LoadSound(SoundFiles[i]);
            if ((short)StaticSound[i] < 0) {
                bail2dos("error loading static sound #%d ('%.8s')\n", i, SoundFiles[i]);
            }
        }
    }
}

void GetSpriteSoundPitch(short nSect, int *pVol, int *pRate) {
    if (nSect >= 0) {
        short flags = SectFlag[nSect];
        if ((nLocalSectFlags ^ (unsigned short)flags) & 0x2000) {
            *pVol >>= 1;
            *pRate -= 1200;
        }
    }
}

#ifndef RELEASE_SEPT
void BendAmbientSound(void) {
    if (nAmbientChannel >= 0) {
        ActiveSound *sound = &sActiveSound[nAmbientChannel];
        AIL_set_sample_playback_rate(sound->hFX, nDronePitch + 11000);
    }
}
#endif

extern short SectSound[], SectSoundSect[];

/* Keep the flagged sound in AX. PlayFXAtXYZ takes the zero-extended
 * word in EAX, with the source wall's Y coordinate live in ESI. */
extern unsigned short ambientEffect(unsigned short);
#pragma aux ambientEffect = "" parm nomemory [ax] value [ax] modify exact [];

void CheckAmbience(int nSect) {
    short sect = nSect;

    if ((int)SectSound[sect] != -1) {
        short source = SectSoundSect[sect];
        int nWall = sector[source].wallptr;
        walltype *w = &wall[nWall];
        ActiveSound *sound;

        if (nAmbientChannel < 0) {
            int z = sector[source].floorz;
            PlayFXAtXYZ(ambientEffect((unsigned short)(SectSound[sect] | 0x4000)),
                        w->x, w->y, z, sect);
            return;
        }
        sound = &sActiveSound[nAmbientChannel];
        if (sect == source) {
            spritetype *p = &sprite[PlayerList[0].nSprite];
            sound->x = p->x;
            sound->y = p->y;
            sound->z = p->z;
        } else {
            sound->x = w->x;
            sound->y = w->y;
            sound->z = sector[source].floorz;
        }
    } else if ((int)nAmbientChannel != -1) {
        AIL_end_sample(sActiveSound[nAmbientChannel].hFX);
        nAmbientChannel = -1;
    }
}

int GetDistFromDXDY(int dx, int dy) {
    /* The original shifts are signed and the sum wraps to 32 bits. */
    int d = (int)((unsigned)dx * dx + (unsigned)dy * dy);
    dx = d >> 3;
    dy = d >> 5;
    return dx - dy;
}

void MuteSounds(void) {
    int i;
    ActiveSound *p;

    if (!dig) {
        return;
    }
    p = sActiveSound;
    p++;  /* Channel zero is reserved. */
    for (i = 1; i < 8; i++, p++) {
        if (AIL_sample_status(p->hFX) == 4) {
            AIL_set_sample_volume(p->hFX, 0);
        }
    }
}

void SetChanPan(int ch, int pan) {
    AIL_set_sample_pan(sActiveSound[ch].hFX, pan);
}

void SoundBigEntrance(void) {
    int i;
    short pitch;
    ActiveSound *sound;

    StopAllSounds();
    /* Stagger four channels by 512 pitch units. */
    i = 0;
    pitch = i * 512 - 1200;
    for (sound = sActiveSound; i < 4; i++, pitch += 512, sound++) {
        AIL_init_sample(sound->hFX);
        sound->pitch = pitch;
        AIL_set_sample_playback_rate(sound->hFX, 11000 + pitch);
        AIL_set_sample_file(sound->hFX, (void *)SoundBuf[12], -1);
        AIL_set_sample_volume(sound->hFX, 200);
        AIL_set_sample_pan(sound->hFX, 63 - (i & 1) * 127);
        AIL_start_sample(sound->hFX);
    }
}

void StartSwirly(int ch) {
    ActiveSound *sound = &sActiveSound[ch];
    short pitch;
    int volume;

    sound->nAngle &= 2047;
    AIL_init_sample(sound->hFX);
    pitch = nNextFreq - RandomSize(9);
    sound->pitch = pitch;
    nNextFreq = 25000 - RandomSize(10) * 6;
    if (nNextFreq > 32000) {
        nNextFreq = 32000;
    }
    AIL_set_sample_file(sound->hFX, (void *)SoundBuf[(short)StaticSound[67]], -1);
    volume = nSwirlyFrames + 1;
    if (volume >= 220) {
        volume = 220;
    }
    AIL_set_sample_volume(sound->hFX, volume);
    AIL_set_sample_playback_rate(sound->hFX, pitch);
    AIL_set_sample_loop_count(sound->hFX, 1);
    AIL_set_sample_pan(sound->hFX, sound->nAngle);
    AIL_start_sample(sound->hFX);
}

void StartSwirlies(void) {
    int i;

    StopAllSounds();
    nNextFreq = 19000;
    nSwirlyFrames = 0;
    for (i = 1; i <= 4; i++) {
        StartSwirly(i);
    }
}

void UpdateSwirlies(void) {
    ActiveSound *sound;
    int i;

    nSwirlyFrames++;
    for (i = 1; i <= 4; i++) {
        int pan;
        sound = &sActiveSound[i];
        if (AIL_sample_status(sound->hFX) != 4) {
            StartSwirly(i);
        }
        pan = 64 + (sintable[((unsigned long)totalclock << (4 + i)) & 2047] >> 8);
        sound->nAngle = pan;
        AIL_set_sample_pan(sound->hFX, pan);
    }
}

short LocalSoundPlaying(void) {
    if (!dig) {
        return 0;
    }
    if (AIL_sample_status(sActiveSound[nLocalChan].hFX) == 4) {
        return 1;
    }
    return 0;
}

short GetLocalSound(void) {
    if (!LocalSoundPlaying()) {
        return -1;
    }
    return sActiveSound[nLocalChan].nSound & 0x1ff;
}

void UpdateLocalSound(void) {
    if (dig) {
        AIL_set_sample_volume(sActiveSound[nLocalChan].hFX, gFXVolume >> 1);
    }
}

void StopLocalSound(void) {
    if (dig) {
#ifndef RELEASE_SEPT
        if (nLocalChan == nAmbientChannel) {
            nAmbientChannel = -1;
        }
#endif
        if (LocalSoundPlaying()) {
            AIL_end_sample(sActiveSound[nLocalChan].hFX);
        }
    }
}

void SetLocalChan(short chan) {
    nLocalChan = chan;
}

void PlaySound(int sound) {
    if (dig) {
        AIL_init_sample(handle);
        AIL_set_sample_file(handle, (void *)SoundBuf[(unsigned short)sound], -1);
        AIL_set_sample_volume(handle, gFXVolume >> 1);
        if ((int)((signed char *)SoundBuf[(unsigned short)sound])[26] == 6) {
            AIL_set_sample_loop_count(handle, 0);
        }
        AIL_start_sample(handle);
    }
}

void PlayLocalSound(int nSound, short pitch) {
    ActiveSound *sound;
    signed char block;

    if (!dig) {
        return;
    }
#ifndef RELEASE_SEPT
    if (nAmbientChannel == nLocalChan) {
        nAmbientChannel = -1;
    }
#endif
    sound = &sActiveSound[nLocalChan];
    AIL_init_sample(sound->hFX);
    AIL_set_sample_file(sound->hFX, (void *)SoundBuf[(unsigned short)nSound], -1);
    AIL_set_sample_volume(sound->hFX, gFXVolume >> 1);
    if (pitch) {
        pitch += AIL_sample_playback_rate(sound->hFX);
        AIL_set_sample_playback_rate(sound->hFX, pitch);
    }
    /* The first VOC block type follows the 26-byte header. */
    block = ((signed char *)SoundBuf[(unsigned short)nSound])[26];
    if ((int)block == 6) {
        AIL_set_sample_loop_count(sound->hFX, 0);
    }
    AIL_start_sample(sound->hFX);
    sound->nSound = nSound;
    SetLocalChan(0);
}

void PlayTitleSound(void) {
    PlayLocalSound((unsigned short)StaticSound[10], 0);
}

void PlayLogoSound(void) {
    PlayLocalSound((unsigned short)StaticSound[28], 7000);
}

void PlayGameOverSound(void) {
    PlayLocalSound((unsigned short)StaticSound[28], 0);
}

short PlayFXAtXYZ(int sound, long x, long y, long z, int sect) {
    short ch;

    soundx = x;
    soundy = y;
    soundz = z;
    soundsect = (short)(sect & 0x3fff);
    ch = PlayFX2((unsigned short)sound, -1);
    if ((int)ch > -1 && (int)(short)(sect & 0x4000)) {
        sActiveSound[ch].f_c = 2000;
    }
    return ch;
}

void StopSpriteSound(short nSprite) {
    int i;
    if (!dig) {
        return;
    }
    for (i = 0; i < 8; i++) {
        if (AIL_sample_status(sActiveSound[i].hFX) == 4 && sActiveSound[i].nSprite == nSprite) {
            AIL_end_sample(sActiveSound[i].hFX);
            return;
        }
    }
}

void StopAllSounds(void) {
    short i;
    if (dig) {
        for (i = 1; (int)i < 8; i++) {
            AIL_end_sample(sActiveSound[i].hFX);
        }
        nSoundsPlaying = 0;
        nAmbientChannel = -1;
    }
}

void Lock(void) {
    AIL_lock();
}

void UnLock(void) {
    AIL_unlock();
}

void SetMusicVolume(void) {
    if (mdi != (void *)-1) {
        AIL_set_sequence_volume(S, gMusicVolume >> 1, 0);
    }
}

int GetChunkhdr(FILE *fp, void *hdr) {
    return fread(hdr, 8, 1, fp) == 1;
}
