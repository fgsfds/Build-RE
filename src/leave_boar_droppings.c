#include "HUNT.H"

/* Preserve the level and count registers without emitting instructions. */
long level_in_ebx(long);
#pragma aux level_in_ebx = parm nomemory [ebx] value [ebx] modify exact [];
int drop_count_in_ecx(int);
#pragma aux drop_count_in_ecx = parm nomemory [ecx] value [ecx] modify exact [];

void leave_boar_droppings(short source)
{
    short drop, angle;
    long cz = 0, ch = 0, fz = 0, fh = 0;
    struct sprite_record *animal, *s;
    if (boar_drop_count < 24) {
        animal = &sprites[source];
        drop = insert_drop_sprite(animal->sectnum);
        if (drop < 0 || drop >= 4096) {
            print_notice(boar_drop_error);
            return;
        }
        s = &sprites[drop];
        check_sprite_pointer(s, boar_drop_pointer);
        get_z_range(animal->x, animal->y, animal->z, animal->sectnum, &cz, &ch, &fz, &fh, 128,
                    0x10001);
        if (fz < sectors[animal->sectnum].floorz)
            fz = sectors[animal->sectnum].floorz - 8;
        set_sprite(drop, animal->x, animal->y, fz);
        change_sprite_status(drop, 805);
        angle = animal->ang;
        s->cstat = 0;
        s->ang = angle;
        s->owner = source;
        /* Both branches select the same tile in Deer 1.06. */
        if (level_in_ebx(level_number) == 3)
            s->picnum = 983;
        else
            s->picnum = 983;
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

        boar_drop_count = drop_count_in_ecx(boar_drop_count + 1);
    }
}
