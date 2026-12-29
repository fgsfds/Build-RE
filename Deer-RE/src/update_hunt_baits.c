#include "HUNT.H"

extern const char bait_flying_label[], bait_flying_sector_error[],
    bait_landing_player_label[], bait_static_label[], bait_static_sector_error[];
extern int bait_bob[32];
void delete_sprite(long);
#pragma aux delete_sprite modify exact [eax]
short move_sprite(long, long, long, long, unsigned);
#pragma aux move_sprite modify exact [eax ebx ecx edx]

void update_hunt_baits(void)
{
    long ceiling_z = 0, ceiling_hit = 0, floor_z = 0, floor_hit = 0;
    long landing_z, i, next_ground;
    struct sprite_record *flying;
    long next_flying;

    {
        struct sprite_record *ground;
        /* Floating scent and decoys use the sprite z velocity as a phase. */
        for (i = headspritestat[811]; i >= 0; i = next_ground) {
            next_ground = nextspritestat[i];
            check_sprite((short)i, bait_static_label);
            ground = &sprites[i];
            if (ground->sectnum < 0 || ground->sectnum >= numsectors) {
                log_number(bait_static_sector_error, ground->sectnum);
                delete_sprite(i);
            } else if (sectors[ground->sectnum].hitag == 2003) {
                if (ground->zvel < 0 || ground->zvel >= 32)
                    ground->zvel = 0;
                else {
                    ground->z = 256 + sectors[ground->sectnum].floorz + bait_bob[ground->zvel];
                    ground->zvel += 1;
                }
            }
            if (ground->picnum == 7073 && ground->extra > 0)
                ground->extra--;
        }
    }

    /* Landing moves the sprite to list 811. Save the next link first. */
    for (i = headspritestat[810]; i >= 0; i = next_flying) {
        next_flying = nextspritestat[i];
        check_sprite((short)i, bait_flying_label);
        flying = &sprites[i];
        if (flying->sectnum < 0 || flying->sectnum >= numsectors) {
            log_number(bait_flying_sector_error, flying->sectnum);
            delete_sprite(i);
            continue;
        }
        move_sprite((short)i, flying->xvel, flying->yvel, 0, 0x1000040);
        get_z_range(flying->x, flying->y, flying->z, flying->sectnum, &ceiling_z, &ceiling_hit, &floor_z,
                    &floor_hit, 32, 0x10001);
        landing_z = floor_z;
        if (landing_z - 2048 < sprites[i].z) {
            change_sprite_status(i, 811);
            flying->extra = 9600;
            flying->z = landing_z;
            flying->zvel = 0;
            if (flying->picnum == 7072) {
                flying->cstat = 1;
                check_player(myconnectindex, bait_landing_player_label);
                if (sectors[flying->sectnum].hitag == 2003)
                    player_sound(90, players[myconnectindex].i);
                else
                    player_sound(89, players[myconnectindex].i);
            }
        } else {
            sprites[i].z += sprites[i].zvel;
            sprites[i].zvel += 512;
        }
    }
}
