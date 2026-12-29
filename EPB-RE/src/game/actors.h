#ifndef EPB_GAME_ACTORS_H
#define EPB_GAME_ACTORS_H

#include "player.h"
#include "world.h"
#include "sndstate.h"

/* Common tile constants shared by the actor units. */
#define WOODENHORSE 904
#define FIREEXT 916
#define HORSEONSIDE 1026
#define RUBBERCAN 1062
#define OOZFILTER 1079
#define NUKEBARREL 1227
#define NUKEBARRELDENTED 1228
#define NUKEBARRELLEAKED 1229
#define CANWITHSOMETHING 1232
#define EXPLODINGBARREL 1238
#define FIREBARREL 1240
#define SEENINE 1247
#define STEAM 1250
#define CEILINGSTEAM 1255
#define FIREVASE 1390
#define RADIUSEXPLOSION 1670
#define EXPLOSION2 1890
#define SCRAP6 2390
#define TRIPBOMB 2566
#define RPG 2605
#define CANWITHSOMETHING2 4580
#define CANWITHSOMETHING3 4581
#define CANWITHSOMETHING4 4582

#pragma pack(push, 1)
struct weaponhit {
    unsigned char cgg;
    short picnum, ang, extra, owner, movflag;
    short tempang, actorstayput, dispicnum, timetosleep;
    long floorz, ceilingz, lastvx, lastvy, bposx, bposy, bposz;
    long temp_data[6];
};
#pragma pack(pop)
typedef char hit_size[sizeof(struct weaponhit) == 71 ? 1 : -1];

extern struct weaponhit hittype[];
extern short sintable[], headspritestat[], nextspritestat[];
extern long msx[], msy[];
extern short global_random;

extern short EGS(short sector_id, long x, long y, long z, short tile, signed char shade,
                 signed char xrepeat, signed char yrepeat, short angle, short speed, long zvel,
                 short owner, signed char status);
extern int krand(void);
extern short findplayer(spritetype *, long *);
extern int deletesprite(short);

/* Build uses AX. Preserve default promotion of sprite indices and
 * the crane's full 32-bit index argument from msy. */
extern int setsprite();

extern void execute(short, short, long);
extern int getangle(long, long);
extern void makeitfall(short);
extern short spawn(short, short);
extern short ssp(short, unsigned long);
extern short ifhitbyweapon(short);

/* Watcom evaluates the stacked arguments from right to left, then
 * the register arguments. The order of krand calls affects later ticks. */
#define RANDOM_SCRAP(s, i) \
    EGS((s)->sectnum, (s)->x + (unsigned long)(krand() & 255) - 128, \
        (s)->y + (unsigned long)(krand() & 255) - 128, (s)->z - (8ul << 8) - (krand() & 8191), \
        SCRAP6 + (krand() & 15), -8, 48, 48, krand() & 2047, (krand() & 63) + 64, \
        -512 - (krand() & 2047), (i), 5)

#endif
