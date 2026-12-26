#include "WEAPONS.H"

extern long shotgun_saved_ceiling[1024];
extern const char shotgun_fire_player[], shotgun_fire_pointer[], shotgun_hitsect_error[],
    shotgun_hitsprite_label[], shotgun_cstat_error[], shotgun_hitsector_label[],
    shotgun_rest_error[];

void fire_hunt_shotgun(short player)
{
    short hitsect = 0, hitwall = 0, hitsprite = 0, angle;
    long hitx = 0, hity = 0, hitz = 0, fromx, fromy, fromz, dx, dy, dz;
    int pellets, hsmall, hlarge, vsmall, vlarge, i;
    struct player_record *ps;
    if (!shotgun_loaded && shotgun_state == 5)
        hunt_quote(16);
    if (shotgun_state == 5 && shotgun_loaded && set_shotgun_state(6) == 6) {
        check_player(player, shotgun_fire_player);
        ps = &players[player];
        pellets = 9;
        check_player_pointer(ps, shotgun_fire_pointer);
        player_sound(4, ps->i);
        do {
            fromx = ps->posx;
            fromy = ps->posy;
            fromz = ps->posz + ps->pyoff;
            if (shotgun_ammo == 7) {
                angle = 2;
                hsmall = 4;
                hlarge = 8;
                vsmall = 2048;
                vlarge = 4096;
            } else {
                angle = 2;
                hsmall = 2;
                hlarge = 4;
                vsmall = 512;
                vlarge = 1024;
            }
            dz = (100 - ps->horiz) << 11;
            switch (pellets) {
                case 9:
                    angle += ps->ang;
                    angle = (angle - hsmall) & 2047;
                    dx = sintable[(angle + 512) & 2047];
                    dy = sintable[angle & 2047];
                    dz = dz + vsmall;
                    break;
                case 8:
                    angle += ps->ang;
                    angle = (angle + hsmall) & 2047;
                    dx = sintable[(angle + 512) & 2047];
                    dy = sintable[angle & 2047];
                    dz = dz + vsmall;
                    break;
                case 7:
                    angle += ps->ang;
                    angle = (angle - hsmall) & 2047;
                    dx = sintable[(angle + 512) & 2047];
                    dy = sintable[angle & 2047];
                    dz = dz - vsmall;
                    break;
                case 6:
                    angle += ps->ang;
                    angle = (angle + hsmall) & 2047;
                    dx = sintable[(angle + 512) & 2047];
                    dy = sintable[angle & 2047];
                    dz = dz - vsmall;
                    break;
                case 5:
                    angle += ps->ang;
                    angle = (angle) & 2047;
                    dx = sintable[(angle + 512) & 2047];
                    dy = sintable[angle & 2047];
                    dz = dz - vlarge;
                    break;
                case 4:
                    angle += ps->ang;
                    angle = (angle) & 2047;
                    dx = sintable[(angle + 512) & 2047];
                    dy = sintable[angle & 2047];
                    dz = dz + vlarge;
                    break;
                case 3:
                    angle += ps->ang;
                    angle = (angle - hlarge) & 2047;
                    dx = sintable[(angle + 512) & 2047];
                    dy = sintable[angle & 2047];
                    break;
                case 2:
                    angle += ps->ang;
                    angle = (angle + hlarge) & 2047;
                    dx = sintable[(angle + 512) & 2047];
                    dy = sintable[angle & 2047];
                    break;
                case 1:
                    angle += ps->ang;
                    angle = (angle) & 2047;
                    dx = sintable[(angle + 512) & 2047];
                    dy = sintable[angle & 2047];
                    break;
                default:
                    return;
            }
            for (i = 0; i < numsectors; i++) {
                shotgun_saved_ceiling[i] = sectors[i].ceilingz;
                sectors[i].ceilingz = -409600;
            }
            hitscan(fromx, fromy, fromz, ps->cursectnum, dx, dy, dz, &hitsect, &hitwall,
                    &hitsprite, &hitx, &hity, &hitz, 0x1000040);
            for (i = 0; i < numsectors; i++)
                sectors[i].ceilingz = shotgun_saved_ceiling[i];
            --pellets;
            if (hitsect < 0) {
                print_notice(shotgun_hitsect_error);
                return;
            }
            report_impact(hitwall, hitsprite, hitsect, hitx, hity, hitz);
            if (hitsprite >= 0) {
                check_sprite(hitsprite, shotgun_hitsprite_label);
                if (sprites[hitsprite].cstat == 32768) {
                    print_notice(shotgun_cstat_error);
                    return;
                }
                trace_sector_index(sprites[hitsprite].sectnum, shotgun_hitsector_label);
                if (sectors[sprites[hitsprite].sectnum].hitag == 2000) {
                    print_notice(shotgun_rest_error);
                    return;
                }
                record_trophy_hit(hitsprite, shotgun_ammo);
                damage_hunt_sprite(hitsprite);
                if (pellets > 0)
                    continue;
                return;
            }
            hunt_quote(4);
        } while (pellets > 0);
    }
}
