#include "HUNT.H"

extern const char bait_pickup_player_label[], bait_pickup_player_pointer[],
    bait_pickup_sprite_label[], bait_pickup_sprite_pointer[];
void delete_sprite(long);
#pragma aux delete_sprite modify exact [eax]

void pickup_hunt_bait(short index, short player)
{
    struct player_record *ps;
    check_player(player, bait_pickup_player_label);
    ps = &players[player];
    check_player_pointer(ps, bait_pickup_player_pointer);
    check_sprite(index, bait_pickup_sprite_label);
    check_sprite_pointer(&sprites[index], bait_pickup_sprite_pointer);
    if (sprites[index].statnum == 811 && sprites[index].picnum != 7073) {
        delete_sprite(index);
        ++decoy_count;
        flag_hunt_status(64);
        show_quote(147, ps);
    }
}
