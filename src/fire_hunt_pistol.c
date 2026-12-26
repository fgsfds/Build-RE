#include "WEAPONS.H"

void fire_hunt_pistol(short player)
{
    short hitsect = 0, hitwall = 0, hitsprite = 0, angle;
    long hitx = 0, hity = 0, hitz = 0, fromx, fromy, fromz, dx, dy, dz;
    struct player_record *ps;
    int i;
    long horizontal, vertical;
    if (!pistol_loaded && pistol_state == 0)
        hunt_quote(16);
    if (pistol_loaded && pistol_state == 0 && set_pistol_state(1) == 1) {
        check_player(player, pistol_fire_player);
        ps = &players[player];
        check_player_pointer(ps, pistol_fire_pointer);
        player_sound(2, ps->i);
        fromx = ps->posx;
        fromy = ps->posy;
        fromz = ps->posz + ps->pyoff;
        if (pistol_ammo == 3) {
            horizontal = 4 - (hunt_random() & 7);
            vertical = 2047 - (hunt_random() & 4095);
        } else {
            horizontal = 8 - (hunt_random() & 15);
            vertical = 4096 - (hunt_random() & 8192);
        }
        horizontal += 2;
        angle = horizontal;
        angle += ps->ang;
        angle &= 2047;
        dx = sintable[(angle + 512) & 2047];
        dy = sintable[angle & 2047];
        dz = ((100 - ps->horiz) << 11) + vertical;
        for (i = 0; i < numsectors; i++) {
            pistol_saved_ceiling[i] = sectors[i].ceilingz;
            sectors[i].ceilingz = -409600;
        }
        hitscan(fromx, fromy, fromz, ps->cursectnum, dx, dy, dz, &hitsect, &hitwall, &hitsprite,
                &hitx, &hity, &hitz, 0x1000040);
        for (i = 0; i < numsectors; i++)
            sectors[i].ceilingz = pistol_saved_ceiling[i];
        if (hitsect < 0) {
            print_notice(pistol_hitsect_error);
            return;
        }
        report_impact(hitwall, hitsprite, hitsect, hitx, hity, hitz);
        if (hitsprite >= 0) {
            check_sprite(hitsprite, pistol_hitsprite_label);
            if (sprites[hitsprite].cstat == 32768) {
                print_notice(pistol_cstat_error);
                return;
            }
            check_sector(sprites[hitsprite].sectnum, pistol_hitsector_label);
            if (sectors[sprites[hitsprite].sectnum].hitag == 2000) {
                print_notice(pistol_rest_error);
                return;
            }
            record_trophy_hit(hitsprite, pistol_ammo);
            damage_hunt_sprite(hitsprite);
            return;
        }
        hunt_quote(4);
    }
}
