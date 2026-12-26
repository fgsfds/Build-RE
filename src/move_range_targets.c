#include "HUNT.H"

extern const char moving_target_label[];
short move_sprite(long, long, long, long, unsigned);
#pragma aux move_sprite modify exact [eax ebx ecx edx]

void move_range_targets(void)
{
    long i, next;

    struct {
        long x, y, z;
    } old;

    long remainder;
    short oldsector, collision;
    struct sprite_record *s;

    /* The last valid position survives across iterations. */
    old.x = 0;
    old.y = 0;
    old.z = 0;
    oldsector = 0;
    for (i = headspritestat[808]; i >= 0; i = next) {
        next = nextspritestat[i];
        check_sprite((short)i, moving_target_label);
        s = &sprites[i];
        if (range_state != 0)
            collision = 0;
        else {
            old.x = s->x;
            old.y = s->y;
            old.z = s->z;
            oldsector = s->sectnum;
            collision =
                move_sprite((short)i, (s->xvel * sintable[1536]) >> 14, 0, 0, 0x1000040);
        }
        if (collision || s->sectnum != oldsector) {
            s->x = old.x;
            s->y = old.y;
            s->z = old.z;
            change_sprite_sector(i, oldsector);
            s->yvel = -s->yvel;
            remainder = hunt_random() % 224;
            s->xvel = (short)(remainder + 64);
            if (s->yvel == -1)
                s->xvel = -(remainder + 64);
            s->cstat ^= 4;
            randomize_hunt_target((short)i);
            if (s->extra != 0) {
                /* Make a hit target visible again on its next turn. */
                s->cstat |= 256;
                s->cstat &= ~0x8000;
                s->extra = 0;
                remainder = hunt_random() % 224;
                s->xvel = (short)(remainder + 64);
                if (s->yvel == -1)
                    s->xvel = -(remainder + 64);
            }
        }
    }
    if (level_number > 3)
        update_range_clock();
}
