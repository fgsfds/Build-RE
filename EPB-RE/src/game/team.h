#ifndef EPB_GAME_TEAM_H
#define EPB_GAME_TEAM_H

#include "world.h"

/* Live team state extends the launcher roster with a sprite pointer,
 * an active flag, an owner index and, in the update, display state. */
struct Slot {
    spritetype *s;
    long active, owner, weapon;
#ifdef GAME_UPDATE
    long tile, unknown[5], current;
#endif
};
#ifdef GAME_UPDATE
typedef char team_size[sizeof(struct Slot) == 44 ? 1 : -1];
#else
typedef char team_size[sizeof(struct Slot) == 16 ? 1 : -1];
#endif

extern struct Slot home[8], away[8];
extern long deleted, needs_teams;
extern long home_x, home_y, home_z, away_x, away_y, away_z;
extern short myconnectindex;
#ifdef GAME_UPDATE
extern short numplayers;
extern long team_icon[8];
#endif
extern void setup_teams(void);

#endif
