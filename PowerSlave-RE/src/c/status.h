#ifndef PS_STATUS_H
#define PS_STATUS_H

extern int BuildStatusAnim(short val, short nFlags);
extern void SetAirFrame(void);
extern void SetCounter(short nVal);
extern void SetCounterImmediate(short nVal);
extern void SetHealthFrame(short nVal);
extern void SetMagicFrame(void);
extern void SetPlayerItem(short nPlayer, short nItem);
extern void StatusMessage(short timer, const char *fmt, ...);

#endif
