#ifndef PS_OBJECT_H
#define PS_OBJECT_H

/* Object records adapted from PCExhumed object.cpp (NBlood 6f382f3).
 * The extra word in a DOS trail gives it an eight-byte stride.
 * See object.c and licenses/GPL-2.0.txt. */
#pragma pack(1)

typedef struct {
    short first, id, last, reserved;
} Trail;

typedef struct {
    short sector, trail, point, flags, target;
    int speed;
    short channel;
} MoveSect;

typedef struct {
    short sprite, delay;
} Drip;

typedef char ObjectSizes[
    sizeof(Trail) == 8 && sizeof(MoveSect) == 16 && sizeof(Drip) == 4 ? 1 : -1];

typedef struct {
    short channel, wall, count;
    short pic[8];
} WallSwitch;

typedef char WallSwitchSize[sizeof(WallSwitch) == 22 ? 1 : -1];

typedef struct {
    short timer, sprite, type;
    short wall1, wall2, pic1, pic2, reserved;
} Trap;

typedef char TrapSize[sizeof(Trap) == 16 ? 1 : -1];

typedef struct {
    short sector;
    unsigned char phase, ceiling;
    long z;
} SectorBob;

typedef char BobSize[sizeof(SectorBob) == 8 ? 1 : -1];

#pragma pack()

void InitObjects(void);
void InitElev(void);
short CheckSectorSprites(short nSector, short crush);
void MoveSectorSprites(short nSector, int dz);
void StartElevSound(short nSprite, short flags);
void InitWallFace(void);
int BuildWallFace(short nChannel, short nWall, short count, ...);
void FuncWallFace(int msg, int damage, short run);
void InitPoint(void);
short GrabPoint(void);
void DropPoint(short nPoint);
int LongSeek(int *value, int target, int minStep, int maxStep);
void InitSlide(void);
short GrabSlide(void);
int BuildTrap(short nSprite, short fire, short tag, short speed);
void FuncTrap(int msg, int damage, short run);
void BuildArrow(short nSprite, short speed);
void BuildFireBall(short nSprite, short tag, short speed);
#ifndef RELEASE_SEPT
int BuildSpark(short source, short type);
void FuncSpark(int msg, int damage, short run);
void ExplodeScreen(short nSprite);
#endif
void AddSectorBob(short sect, short id, short ceiling);
void BuildDrip(short nSprite);
short FindTrail(short id);
int SectIsMoving(short nSector);
void AddMovingSector(short nSector, short tag, short id, short flags);

#endif
