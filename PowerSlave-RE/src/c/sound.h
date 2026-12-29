#ifndef PS_SOUND_H
#define PS_SOUND_H

extern unsigned short StaticSound[];
extern void StopAllSounds(void);
extern void SetLocalChan(short chan);
extern void PlayLocalSound(int nSound, short pitch);
extern short D3PlayFX(int nSound, int nSprite);
extern short PlayFXAtXYZ(int sound, long x, long y, long z, int sect);

#endif
