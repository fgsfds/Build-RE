#include "WEAPONS.H"

/* Watcom holds both sector limits in ECX. The two spread paths join
 * with the vertical offset in EBX and adjust the horizontal angle in
 * EDX before moving the vertical offset to EAX. */
int in_ecx(int);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];
int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];
int in_ebx(int);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact nomemory [];
int in_edx(int);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];

void fire_hunt_pistol(short player)
{
    int i;
    long dz, dx;
    int j;
    long vertical;

    struct {
        long fromy, fromx, fromz;
    } shot;

    struct player_record *ps;
    long horizontal;
    short hitsect, hitsprite, hitwall;
    long dy;

    struct {
        long hitz, hity, hitx;
    } hit;
    short angle;

    hitsect = 0;
    hitsprite = 0;
    hitwall = 0;
    hit.hitx = 0;
    hit.hity = 0;
    hit.hitz = 0;

    if (!pistol_loaded && pistol_state == 0)
        hunt_quote(16);
    if (pistol_loaded && pistol_state == 0 && set_pistol_state(1) == 1) {
        check_player(player, pistol_fire_player);
        check_player_pointer(&players[player], pistol_fire_pointer);
        ps = &players[player];
        player_sound(2, ps->i);
        shot.fromx = ps->posx;
        shot.fromy = ps->posy;
        shot.fromz = ps->posz + ps->pyoff;
        if (pistol_ammo == 3) {
            horizontal = 4 - (hunt_random() & 7);
            vertical = in_ebx(2047 - (hunt_random() & 4095));
        } else {
            horizontal = 8 - (hunt_random() & 15);
            vertical = in_ebx(4096 - (hunt_random() & 8192));
        }
        vertical = in_ebx(vertical);
        angle = in_edx(horizontal + 2);
        vertical = in_eax(vertical);
        angle = (angle + ps->ang) & 2047;
        dx = sintable[(angle + 512) & 2047];
        dy = sintable[angle & 2047];
        dz = (100 - ps->horiz) << 11;
        dz += vertical;
        for (i = 0; i < in_ecx(numsectors); i++) {
            pistol_saved_ceiling[i] = sectors[i].ceilingz;
            sectors[i].ceilingz = -409600;
        }
        hitscan(shot.fromx, shot.fromy, shot.fromz, ps->cursectnum, dx, dy, dz, &hitsect,
                &hitwall, &hitsprite, &hit.hitx, &hit.hity, &hit.hitz, 0x1000040);
        for (j = 0; j < in_ecx(numsectors); j++)
            sectors[j].ceilingz = pistol_saved_ceiling[j];
        if (hitsect < 0) {
            print_notice(pistol_hitsect_error);
            return;
        }
        report_impact(hitwall, hitsprite, hitsect, hit.hitx, hit.hity, hit.hitz);
        if (hitsprite >= 0) {
            check_sprite(hitsprite, pistol_hitsprite_label);
            if (sprites[hitsprite].cstat == 32768) {
                print_notice(pistol_cstat_error);
                return;
            }
            trace_sector_index(sprites[hitsprite].sectnum, pistol_hitsector_label);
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
