#ifndef PS_SEQUENCE_H
#define PS_SEQUENCE_H

extern void precacheanims(void);
extern void LoadSequences(void);
extern short SpriteSequence(short nSprite, short nSeq, short nFrame);
extern void DrawStatusSequence(short nSeq, short nFrame, short yOffset);
extern void DrawSequenceT(short nSeq, short nFrame);
extern void DrawPilotLightSeq(short xOffset, short yOffset);
extern short DrawGunSequence(short nSeq, short nFrame, short xOffset, short yOffset,
                             signed char shade, signed char pal);
extern void FillSequence(short nSeq, short nFrame);
extern short GetFirstSeqPicnum(short nSeq);
extern short GetSeqPicnum(short nSeq, short nOffset, short nFrame);
extern short GetSeqPicnum2(short nSeq, short nFrame);
extern short GetFrameFlag(short nSeq, short nFrame);
extern short GetFrameSound(short nSeq, short nFrame);

#endif
