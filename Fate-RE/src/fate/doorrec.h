#ifndef FATE_DOORREC_H
#define FATE_DOORREC_H

#define DOOR_BOARDS 26
#define DOOR_SLOTS 32

/* Both board loaders register doors in slots 1 through 31. GAMEDATA
 * serializes all 32 entries for each board, including unused slot zero. */
typedef struct { short id, active; } RegisteredDoor;
typedef struct { long x, y; } DoorCenter;
typedef struct { short left, middle, right; } LevelIcons;

#endif
