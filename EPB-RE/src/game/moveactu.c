/* The EPB update visits every sprite slot, including the unused ones.
 * The retail loop is a separate implementation. */
#include "actors.h"

void moveactors(void)
{
    short i, current, sector_id, player;
    long distance;
    spritetype *s;

    for (i = 0; i < 4096; ++i) {
        current = i;
        s = &sprite[i];
        sector_id = s->sectnum;
        if (!s->xrepeat || sector_id < 0 || sector_id >= 1024)
            deletesprite(current);
        else {
            hittype[i].bposx = s->x;
            hittype[i].bposy = s->y;
            hittype[i].bposz = s->z;
        }

        /* Even a removed slot reaches the script dispatcher. findplayer
         * always writes distance before the dispatcher takes its value. */
        player = findplayer(s, &distance);
        execute(current, player, distance);
    }
}
