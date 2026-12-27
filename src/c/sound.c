#include "build95.h"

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
    int f_16;
    int nClock;
    int x;
    int y;
    int z;
    short nSector;
    short nChannel;
    char pad[18];
} ActiveSound;
#pragma pack()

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
extern ActiveSound sActiveSound[];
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
extern void StartSwirly(int ch);
extern int fread(void *ptr, int size, int n, void *fp);
extern char *SoundFiles[];
extern short StaticSound[];
extern short LoadSound(char *name);
extern void PlayLocalSound(int nSound, int nRate);

int SoundCardActive(void) {
    return dig != 0;
}

void CreateDistTable(void) {
    int val = 0x104;
    int i;
    for (i = 0; i < 256; i++) {
        if (val > 0xff00) {
            nDistTable[i] = 0xff;
        } else {
            nDistTable[i] = (short)(val >> 8);
            val = (val * val) >> 8;
        }
    }
}

void UnInitFX(void) {
    AIL_shutdown();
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
        if ((SectFlag[nSect] ^ (int)nLocalSectFlags) & 0x2000) {
            *pVol >>= 1;
            *pRate -= 1200;
        }
    }
}

void BendAmbientSound(void) {
    short ch = nAmbientChannel;
    if (ch >= 0) {
        AIL_set_sample_playback_rate(sActiveSound[ch].hFX, nDronePitch + 11000);
    }
}

int GetDistFromDXDY(int dx, int dy) {
    int d = dx * dx + dy * dy;
    return (d >> 3) - (d >> 5);
}

void MuteSounds(void) {
    int i;
    if (!dig) {
        return;
    }
    for (i = 1; i < 8; i++) {
        if (AIL_sample_status(sActiveSound[i].hFX) == 4) {
            AIL_set_sample_volume(sActiveSound[i].hFX, 0);
        }
    }
}

void SetChanPan(int ch, int pan) {
    AIL_set_sample_pan(sActiveSound[ch].hFX, pan);
}

void StopAllSounds(void) {
    short i;
    if (dig) {
        for (i = 1; i < 8; i++) {
            AIL_end_sample(sActiveSound[i].hFX);
        }
        nSoundsPlaying = 0;
        nAmbientChannel = -1;
    }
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
        if (nLocalChan == nAmbientChannel) {
            nAmbientChannel = -1;
        }
        if (LocalSoundPlaying()) {
            AIL_end_sample(sActiveSound[nLocalChan].hFX);
        }
    }
}

void LoadFX(void) {
    int i;
    if (dig) {
        for (i = 0; i < 80; i++) {
            StaticSound[i] = LoadSound(SoundFiles[i]);
            if (StaticSound[i] < 0) {
                bail2dos("error loading static sound #%d ('%.8s')\n", i, SoundFiles[i]);
            }
        }
    }
}

void SetLocalChan(short chan) {
    nLocalChan = chan;
}

void PlayLogoSound(void) {
    PlayLocalSound((unsigned short)StaticSound[28], 7000);
}
