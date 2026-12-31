#ifndef EPB_GAME_ROSTER_H
#define EPB_GAME_ROSTER_H

/* The launcher writes two teams of eight unaligned game.dat records.
 * The game selects the uniform with the first character of the name
 * and values[0]. The final dword supplies the weapon. */
#pragma pack(push, 1)
struct RosterEntry {
    char name[51];
    long values[5];
};
#pragma pack(pop)

typedef char entry_size[sizeof(struct RosterEntry) == 71 ? 1 : -1];
extern struct RosterEntry home_roster[8], away_roster[8];
extern long game_mode;

#endif
