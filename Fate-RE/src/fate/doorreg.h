#ifndef FATE_DOORREG_H
#define FATE_DOORREG_H

#include "doorrec.h"

extern short level_sector_count[DOOR_BOARDS];
extern RegisteredDoor level_sector_ids[DOOR_BOARDS][DOOR_SLOTS];
extern DoorCenter level_sector_x[DOOR_BOARDS][DOOR_SLOTS];

#endif
