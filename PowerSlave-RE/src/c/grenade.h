#ifndef PS_GRENADE_H
#define PS_GRENADE_H

/* DOS grenade layout from grenade.c. See the attribution and GPL notice there. */
#define MAX_GRENADES 50

typedef struct {
    short frameStep;
    short frame;
    short nSprite;
    short spriteRun;
    short tickRun;
    short sequence;
    short exploding;
    short fuse;
    int speed;
    int x;
    int y;
    int reserved;
} GrenadeRec;

typedef char GrenadeSize[sizeof(GrenadeRec) == 32 ? 1 : -1];

extern int nGrenadeCount;
extern GrenadeRec GrenadeList[MAX_GRENADES];
extern short GrenadeFree[MAX_GRENADES];
extern int nGrenadesFree;
extern short nGrenadePlayer[MAX_GRENADES];

#ifdef RELEASE_SEPT
#define GRENADE_PLAYERS 16
#else
#define GRENADE_PLAYERS 8
#endif

extern short nPlayerGrenade[GRENADE_PLAYERS];

void InitGrenades(void);
short GrabGrenade(void);
void DestroyGrenade(short grenade);
void BounceGrenade(short grenade, short angle);
int ThrowGrenade(short player, int unusedX, int unusedY, int dz, int pitch);
int BuildGrenade(short player);
void ExplodeGrenade(short grenade);
void FuncGrenade(int message, int damage, short run);

#endif
