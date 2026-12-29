#include "HUNT.H"

extern const char moving_arrow_label[];
short move_sprite(long, long, long, long, unsigned);
#pragma aux move_sprite modify exact [eax ebx ecx edx]
void get_global_z(long);
#pragma aux get_global_z modify exact [eax]
void delete_sprite(long);
#pragma aux delete_sprite modify exact [eax]
int get_bow_ammo(void);
#pragma aux get_bow_ammo modify exact [eax]
/* Like the trophy call, pass the sign-extended hit index in EAX.
 * The range target entry consumes its low word. */
void hit_range_target_from_arrow(int);
#pragma aux hit_range_target_from_arrow "hit_range_target_" parm [eax] modify exact [eax]
void arrow_notice(long);
#pragma aux arrow_notice modify exact [eax]

/* These constraints emit no instructions. */
int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact [];
int hit_in_ebx(int);
#pragma aux hit_in_ebx = parm nomemory [ebx] value [ebx] modify exact [];

void move_hunt_arrows(void)
{
    long i, next, oldx, oldy, index, oldz;
    short oldsector, collision;
    struct sprite_record *s;
    for (i = headspritestat[809]; i >= 0; i = next) {
        /* A hit deletes the sprite, so save the next link before moving. */
        next = nextspritestat[i];
        index = in_eax((short)i);
        s = &sprites[i];
        check_sprite(index, moving_arrow_label);
        if (s->sectnum < 0 || s->sectnum >= numsectors) {
            delete_sprite(i);
            continue;
        }

        get_global_z(index);
        oldx = s->x;
        oldy = s->y;
        oldz = s->z;
        oldsector = s->sectnum;
        collision = move_sprite(index, s->xvel, s->yvel, s->zvel, 0x1000040);
        if (collision) {
            s->x = oldx;
            s->y = oldy;
            s->z = oldz;
            change_sprite_sector(i, oldsector);

            if ((collision & 0xc000) == 0xc000) {
                collision &= 0xfff;
                player_sound(59, i);
                record_trophy_hit(collision, get_bow_ammo());
                hit_range_target_from_arrow(hit_in_ebx(collision));
            } else {
                if ((collision & 0xc000) == 0x8000 && level_number > 3)
                    player_sound(59, i);
                arrow_notice(4);
            }
            delete_sprite(i);
        }
    }
}
