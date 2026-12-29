#include "WEAPONS.H"

extern long shotgun_saved_ceiling[1024];
extern const char shotgun_fire_player[], shotgun_fire_pointer[], shotgun_hitsect_error[],
    shotgun_hitsprite_label[], shotgun_cstat_error[], shotgun_hitsector_label[],
    shotgun_rest_error[];

/* Watcom holds the pellet count and spread inputs in separate registers.
 * These bindings emit no instructions. */
extern int in_ebx(int);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact nomemory [];
extern int in_ecx(int);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];
extern int in_edi(int);
#pragma aux in_edi = parm nomemory [edi] value [edi] modify exact nomemory [];
extern int in_edx(int);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];
extern int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];

void fire_hunt_shotgun(short player)
{
    struct player_record *ps;
    short angle;
    int vertical;

    /* Keep the pellet count and spread values live across all nine cases. */
    struct {
        int remaining;
        long dy, fromz;
    } pellet;
    int i;

    struct {
        long fromy, dx;
        int vlarge;
    } spread;

    struct {
        int small, large;
    } horizontal;

    struct {
        long hitz, hity, hitx;
    } hit;
    short hitwall, hitsprite, hitsect;

    struct {
        long fromx, dz;
    } ray;
    int j;

    hitsect = 0;
    hitsprite = 0;
    hitwall = 0;
    hit.hitx = 0;
    hit.hity = 0;
    hit.hitz = 0;

    if (!shotgun_loaded && shotgun_state == 5)
        hunt_quote(16);
    if (shotgun_state == 5 && shotgun_loaded && set_shotgun_state(6) == 6) {
        check_player(player, shotgun_fire_player);
        pellet.remaining = in_edi(9);
        check_player_pointer(&players[player], shotgun_fire_pointer);
        ps = &players[player];
        player_sound(4, ps->i);
        do {
            ray.fromx = ps->posx;
            /* The height scratch becomes the small vertical spread. */
            vertical = ps->pyoff;
            spread.fromy = in_eax(ps->posy);
            pellet.fromz = in_eax(ps->posz + vertical);
            if (in_ebx(shotgun_ammo) == 7) {
                angle = 2;
                horizontal.small = 4;
                horizontal.large = in_edx(8);
                vertical = 2048;
                spread.vlarge = in_edi(4096);
            } else {
                angle = horizontal.small = in_eax(2);
                horizontal.large = in_edi(4);
                vertical = in_edx(512);
                spread.vlarge = in_ecx(1024);
            }

            /* Four diagonal pellets, two vertical, two horizontal and the center. */
            ray.dz = (100 - ps->horiz) << 11;
            switch (in_ecx(pellet.remaining)) {
                case 9:
                    angle += ps->ang;
                    angle = (angle - in_ebx(horizontal.small)) & 2047;
                    spread.dx = sintable[(angle + 512) & 2047];
                    pellet.dy = sintable[angle & 2047];
                    ray.dz += vertical;
                    break;
                case 8:
                    angle += ps->ang;
                    angle = (angle + in_ebx(horizontal.small)) & 2047;
                    spread.dx = sintable[(angle + 512) & 2047];
                    pellet.dy = sintable[angle & 2047];
                    ray.dz += vertical;
                    break;
                case 7:
                    angle += ps->ang;
                    angle = (angle - in_ebx(horizontal.small)) & 2047;
                    spread.dx = sintable[(angle + 512) & 2047];
                    pellet.dy = sintable[angle & 2047];
                    ray.dz -= vertical;
                    break;
                case 6:
                    angle += ps->ang;
                    angle = (angle + in_ebx(horizontal.small)) & 2047;
                    spread.dx = sintable[(angle + 512) & 2047];
                    pellet.dy = sintable[angle & 2047];
                    ray.dz -= vertical;
                    break;
                case 5:
                    angle += ps->ang;
                    angle = angle & 2047;
                    spread.dx = sintable[(angle + 512) & 2047];
                    pellet.dy = sintable[angle & 2047];
                    ray.dz -= spread.vlarge;
                    break;
                case 4:
                    angle += ps->ang;
                    angle = angle & 2047;
                    spread.dx = sintable[(angle + 512) & 2047];
                    pellet.dy = sintable[angle & 2047];
                    ray.dz += spread.vlarge;
                    break;
                case 3:
                    angle += ps->ang;
                    angle = (angle - horizontal.large) & 2047;
                    spread.dx = sintable[(angle + 512) & 2047];
                    pellet.dy = sintable[angle & 2047];
                    break;
                case 2:
                    angle += ps->ang;
                    angle = (angle + horizontal.large) & 2047;
                    spread.dx = sintable[(angle + 512) & 2047];
                    pellet.dy = sintable[angle & 2047];
                    break;
                case 1:
                    angle += ps->ang;
                    angle = angle & 2047;
                    spread.dx = sintable[(angle + 512) & 2047];
                    pellet.dy = sintable[angle & 2047];
                    break;
                default:
                    return;
            }

            for (i = 0; i < numsectors; i++) {
                shotgun_saved_ceiling[i] = sectors[i].ceilingz;
                sectors[i].ceilingz = -409600;
            }
            hitscan(ray.fromx, spread.fromy, pellet.fromz, ps->cursectnum, spread.dx,
                    pellet.dy, ray.dz, &hitsect, &hitwall, &hitsprite, &hit.hitx, &hit.hity,
                    &hit.hitz, 0x1000040);
            for (j = 0; j < numsectors; j++)
                sectors[j].ceilingz = shotgun_saved_ceiling[j];
            --pellet.remaining;
            if (hitsect < 0) {
                print_notice(shotgun_hitsect_error);
                return;
            }
            report_impact(hitwall, hitsprite, hitsect, hit.hitx, hit.hity, hit.hitz);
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
                continue;
            }
            hunt_quote(4);
        } while (pellet.remaining > 0);
    }
}
