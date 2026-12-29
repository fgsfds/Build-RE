#ifndef PS_ANIMS_H
#define PS_ANIMS_H

#ifdef RELEASE_SEPT
extern short BuildAnim(int nSprite, int nSequence, int nOffset, int x, int y, int z,
                       int nSector, int nRepeat, int nFlag);
#else
extern short BuildAnim(short nSprite, short nSequence, short nOffset, int x, int y, int z,
                       short nSector, short nRepeat, short nFlag);
#endif
extern void DestroyAnim(short nAnim);
extern short GetAnimSprite(short nAnim);

#endif
