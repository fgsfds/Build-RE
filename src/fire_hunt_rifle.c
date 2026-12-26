#include "WEAPONS.H"

void fire_hunt_rifle(short player)
{
    short hitsect = 0, hitwall = 0, hitsprite = 0, angle;
    long hitx = 0, hity = 0, hitz = 0, fromx, fromy, fromz, dx, dy, dz;
    struct player_record *ps;
    unsigned i;
    if (!rifle_loaded && rifle_state == 5)
        hunt_quote(16);
    if (rifle_loaded && rifle_state == 5 && set_rifle_state(6) == 6) {
        check_player(player, rifle_fire_player);
        ps = &players[player];
        check_player_pointer(ps, rifle_fire_pointer);
        player_sound(6, ps->i);
        fromy = ps->posy;
        fromz = ps->posz + ps->pyoff;
        angle = ps->ang;
        angle += 2;
        angle &= 2047;
        dx = sintable[(angle + 512) & 2047];
        dy = sintable[angle & 2047];
        dz = (100 - ps->horiz) << 11;
        fromx = ps->posx;
        for (i = 0; i < (unsigned)numsectors; i++) {
            rifle_saved_ceiling[i] = sectors[i].ceilingz;
            sectors[i].ceilingz = -409600;
        }
        hitscan(fromx, fromy, fromz, ps->cursectnum, dx, dy, dz, &hitsect, &hitwall, &hitsprite,
                &hitx, &hity, &hitz, 0x1000040);
        for (i = 0; i < (unsigned)numsectors; i++)
            sectors[i].ceilingz = rifle_saved_ceiling[i];
        if (hitsect < 0) {
            print_notice(rifle_hitsect_error);
            return;
        }
        report_impact(hitwall, hitsprite, hitsect, hitx, hity, hitz);
        if (hitsprite >= 0) {
            check_sprite(hitsprite, rifle_hitsprite_label);
            if (sprites[hitsprite].cstat == 32768) {
                print_notice(rifle_cstat_error);
                return;
            }
            check_sector(sprites[hitsprite].sectnum, rifle_hitsector_label);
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
