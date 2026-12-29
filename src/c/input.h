#ifndef PS_INPUT_H
#define PS_INPUT_H

#include "player.h"

#ifdef RELEASE_SEPT
#define INPUT_PLAYERS 16
#else
#define INPUT_PLAYERS 8
#endif

typedef struct {
    short level;
    short nettime;
    unsigned long startuptime;
} SyncData;

typedef char SyncDataSize[sizeof(SyncData) == 8 ? 1 : -1];

#ifdef RELEASE_SEPT
extern void PushInput(void *pInput, short nPlayer, int type);
extern void SyncUp(void);
#else
extern void PushInput(void *pInput, short nPlayer);
#endif
extern short PopInput(void *pInput);
extern void InitInput(void);
extern void ClearSpaceBar(short nPlayer);
extern void GetLocalInput(void);
extern void GetModemInput(void);
extern void BackupInput(void);
extern void SendInput(short nPlayer);
extern void SendToUnAckd(void);
extern void LogoffPlayer(short nPlayer);
extern void UpdateInputs(void);
extern void faketimerhandler(void);
extern void ClearAllKeys(void);
extern int WaitNoKey(short nSecs, void (*pFunc)(void));
extern int WaitAnyKey(short nSecs);

#endif
