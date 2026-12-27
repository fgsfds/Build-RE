#ifndef PS_SEQUENCE_H
#define PS_SEQUENCE_H

extern short GetFirstSeqPicnum(short nSeq);
extern short GetSeqPicnum(short nSeq, short nOffset, short nFrame);
extern short GetSeqPicnum2(short nSeq, short nFrame);
extern short GetFrameFlag(short nSeq, short nFrame);
extern short GetFrameSound(short nSeq, short nFrame);

#endif
