#ifndef PS_SWITCH_H
#define PS_SWITCH_H

typedef struct {
    short ticks;
    short nPause;
    short nChannel;
    short nLink;
    short timerRun;
    short nSector;
    short sectorRun;
    short nWall;
    short wallRun;
    unsigned short keyMask;
    short field_14;
    char reserved[10];
} Switch;

typedef char SwitchSize[sizeof(Switch) == 32 ? 1 : -1];

extern short LinkCount;
extern short SwitchCount;
extern Switch SwitchData[1024];
extern signed char LinkMap[1024][8];

extern void InitLink(void);
extern int BuildLink(int nCount, ...);
extern void InitSwitch(void);
extern int BuildSwReady(short nChannel, short nLink);
extern int BuildSwPause(short nChannel, short nLink, short nPause);
extern int BuildSwStepOn(short nChannel, short nLink, short nSector);
extern int BuildSwNotOnPause(short nChannel, short nLink, short nSector, short nPause);
extern int BuildSwPressSector(short nChannel, short nLink, short nSector, unsigned short keyMask);
extern int BuildSwPressWall(short nChannel, short nLink, short nWall);

extern void FuncSwReady(int a, int b, short nRun);
extern void FuncSwPause(int a, int b, short nRun);
extern void FuncSwStepOn(int a, int b, short nRun);
extern void FuncSwNotOnPause(int a, int b, short nRun);
extern void FuncSwPressSector(int a, int b, short nRun);
extern void FuncSwPressWall(int a, int b, short nRun);

#endif
