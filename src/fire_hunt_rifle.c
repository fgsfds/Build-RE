#include "WEAPONS.H"

/* The rifle restores the ceilings with an unsigned count in ECX. */
unsigned in_ecx(unsigned);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];

void fire_hunt_rifle(short player)
{
    short angle;
    long fromz;
    short hitwall, hitsprite, hitsect;
    struct player_record *ps;
    unsigned j;
    long fromy, dy, fromx;

    struct {
        long hitz, hity, hitx;
    } hit;

    /* Watcom splits this pair into the vertical and horizontal hitscan slots. */
    struct {
        long dz, dx;
    } shot;

    unsigned i;

    hitsect = 0;
    hitsprite = 0;
    hitwall = 0;
    hit.hitx = 0;
    hit.hity = 0;
    hit.hitz = 0;

    if (!rifle_loaded && rifle_state == 5)
        hunt_quote(16);
    if (rifle_loaded && rifle_state == 5 && set_rifle_state(6) == 6) {
        check_player(player, rifle_fire_player);
        check_player_pointer(&players[player], rifle_fire_pointer);
        ps = &players[player];
        player_sound(6, ps->i);
        fromx = ps->posx;
        fromy = ps->posy;
        fromz = ps->posz + ps->pyoff;
        angle = ps->ang;
        angle += 2;
        angle &= 2047;
        shot.dx = sintable[(angle + 512) & 2047];
        dy = sintable[angle & 2047];
        shot.dz = (100 - ps->horiz) << 11;
        for (i = 0; i < (unsigned)numsectors; i++) {
            rifle_saved_ceiling[i] = sectors[i].ceilingz;
            sectors[i].ceilingz = -409600;
        }
        hitscan(fromx, fromy, fromz, ps->cursectnum, shot.dx, dy, shot.dz, &hitsect,
                &hitwall, &hitsprite, &hit.hitx, &hit.hity, &hit.hitz, 0x1000040);
        for (j = 0; j < in_ecx((unsigned)numsectors); j++)
            sectors[j].ceilingz = rifle_saved_ceiling[j];
        if (hitsect < 0) {
            print_notice(rifle_hitsect_error);
            return;
        }
        report_impact(hitwall, hitsprite, hitsect, hit.hitx, hit.hity, hit.hitz);
        if (hitsprite >= 0) {
            check_sprite(hitsprite, rifle_hitsprite_label);
            if (sprites[hitsprite].cstat == 32768) {
                print_notice(rifle_cstat_error);
                return;
            }
            trace_sector_index(sprites[hitsprite].sectnum, rifle_hitsector_label);
            if (sectors[sprites[hitsprite].sectnum].hitag == 2000) {
                print_notice(rifle_rest_error);
                return;
            }
            record_trophy_hit(hitsprite, rifle_ammo);
            damage_hunt_sprite(hitsprite);
            return;
        }
        hunt_quote(4);
    }
}
