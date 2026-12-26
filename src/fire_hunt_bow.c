#include "WEAPONS.H"

void fire_hunt_bow(short player)
{
    struct player_record *ps;
    if (!bow_loaded && (bow_state == 1 || bow_state == 0))
        hunt_quote(16);
    if (bow_loaded && bow_state == 1 && set_bow_state(2) == 2) {
        check_player(player, bow_fire_player);
        ps = &players[player];
        check_player_pointer(ps, bow_fire_pointer);
        player_sound(8, ps->i);
        spawn_hunt_arrow(player);
    }
}
