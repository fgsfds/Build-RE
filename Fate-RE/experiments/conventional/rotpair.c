/* Watcom shares the final register restores and RET 12 between the
 * collision test and point rotation. Keep them in one engine unit. */
#define FATE_ENGINE_UNIT
#include "clipline.c"
#include "rotpoint.c"
