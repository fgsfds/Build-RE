#include "TROPHY.H"

extern const char hit_index_label[], hit_pointer_label[];

int has_trophy_hit(short sprite)
{
    int i;
    check_sprite(sprite, hit_index_label);
    check_sprite_pointer(&sprites[sprite], hit_pointer_label);
    for (i = 0; i < hit_count; i++) {
        if (hits[i].sprite == sprite)
            return 1;
    }
    return 0;
}
