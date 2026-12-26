#include "HUNT.H"

void leave_boar_track(short source)
{
    short track, i, next, angle;
    long cz = 0, ch = 0, fz = 0, fh = 0;
    struct sprite_record *animal;
    struct sprite_record *s;
    animal = &sprites[source];
    if (boar_track_count < boar_track_limit) {
        track = insert_sprite(animal->sectnum, 0);
        if (track < 0 || track >= 4096) {
            print_notice(boar_insert_error);
            boar_track_limit = boar_track_count;
            log_number(boar_limit_label, boar_track_limit);
        } else
            ++boar_track_count;
    } else {
        track = oldest_boar_track();
        if (track < 0 || track >= 4096) {
            print_notice(boar_invalid_track);
            return;
        }
    }
    for (i = headspritestat[804]; i >= 0; i = next) {
        next = nextspritestat[i];
        ++sprites[i].extra;
    }
    s = &sprites[track];
    check_sprite_pointer(s, boar_track_pointer);
    get_z_range(animal->x, animal->y, animal->z, animal->sectnum, &cz, &ch, &fz, &fh, 128,
                0x10001);
    if (fz < sectors[animal->sectnum].floorz)
        fz = sectors[animal->sectnum].floorz - 8;
    set_sprite(track, animal->x, animal->y, fz);
    change_sprite_status(track, 804);
    angle = animal->ang;
    s->cstat = 32;
    s->extra = 0;
    s->ang = angle;
    s->owner = source;
    if (level_number == 3)
        s->picnum = 7084;
    else
        s->picnum = 7085;
    s->pal = 0;
    s->xoffset = 0;
    s->yoffset = 0;
    s->xvel = 0;
    s->yvel = 0;
    s->zvel = 0;
    s->shade = -28;
    s->xrepeat = 14;
    s->yrepeat = 18;
    s->clipdist = 32;
}
