#include "HUNT.H"

void leave_deer_droppings(short source)
{
    short drop;
    long cz = 0, ch = 0, fz = 0, fh = 0;
    short angle;
    struct sprite_record *animal, *s;
    if (deer_drop_count < 24) {
        animal = &sprites[source];
        drop = insert_drop_sprite(animal->sectnum);
        if (drop < 0 || drop >= 4096) {
            print_notice(deer_drop_error);
            return;
        }
        s = &sprites[drop];
        check_sprite_pointer(s, deer_drop_pointer);
        get_z_range(animal->x, animal->y, animal->z, animal->sectnum, &cz, &ch, &fz, &fh, 128,
                    0x10001);
        if (fz < sectors[animal->sectnum].floorz)
            fz = sectors[animal->sectnum].floorz - 8;
        set_sprite(drop, animal->x, animal->y, fz);
        change_sprite_status(drop, 803);
        angle = animal->ang;
        s->cstat = 0;
        s->ang = angle;
        s->owner = source;
        if (level_number == 3)
            s->picnum = 981;
        else
            s->picnum = 982;
        s->pal = 0;
        s->xoffset = 0;
        s->yoffset = 0;
        s->xvel = 0;
        s->yvel = 0;
        s->zvel = 0;
        s->shade = 8;
        s->xrepeat = 8;
        s->yrepeat = 5;
        s->clipdist = 32;
        s->extra = 0;

        ++deer_drop_count;
    }
}
