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
extern void *SoundBuf[];
extern unsigned short SectFlag[];
extern short nLocalSectFlags;
extern short nAmbientChannel;
extern short nDronePitch;
extern ActiveSound sActiveSound[8];
extern int nNextFreq;
extern short nSwirlyFrames;
extern short nSoundsPlaying;
extern short gMusicVolume;
extern short gFXVolume;
extern short nLocalChan;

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
extern int printf(const char *fmt, ...);
extern short PlayFX2(int sound, int spr);
extern int fread(void *ptr, int size, int n, void *fp);
extern char *SoundFiles[];
extern short LoadSound(char *name);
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
            val = (val * val) >> 8;
        }
    }
}

#ifdef RELEASE_SEPT
extern void InitSoundInfo(void);
extern void LoadStaticSounds(void);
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
        printf("Error initializing sound card!\n");
        return;
    }
    InitSoundInfo();
    nTotalSoundBytes = 0;
    nSoundCount = 0;
    LoadStaticSounds();
    nCreepyTimer = 450;
}
#endif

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

void FreeSounds(void) {
    short i;
    for (i = 0; i < nSoundCount; i++) {
        _nfree(SoundBuf[i]);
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
    AIL_set_sample_file(sound->hFX, SoundBuf[(short)StaticSound[67]], -1);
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

int GetChunkhdr(void *fp, void *hdr) {
    return fread(hdr, 8, 1, fp) == 1;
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

#ifdef RELEASE_SEPT
#define STATIC_SOUNDS 76
void LoadStaticSounds(void) {
#else
#define STATIC_SOUNDS 80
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

void SetLocalChan(short chan) {
    nLocalChan = chan;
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
    AIL_set_sample_file(sound->hFX, SoundBuf[(unsigned short)nSound], -1);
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

void PlayLogoSound(void) {
    PlayLocalSound((unsigned short)StaticSound[28], 7000);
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
