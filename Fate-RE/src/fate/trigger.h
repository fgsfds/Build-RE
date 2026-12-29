#ifndef FATE_TRIGGER_H
#define FATE_TRIGGER_H

/* Board scripts scan slots 1 through trigger_count. GAMEDATA includes
 * slot zero and all unused entries. The high target bits encode its kind. */
#define TRIGGER_SLOTS 101
typedef struct { short sprite; unsigned short target; } RegisteredTrigger;

#endif
