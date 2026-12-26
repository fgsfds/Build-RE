#include "WEAPONS.H"

int set_bow_state(int next)
{
    if (next < 0 || next >= 7) {
        log_number(bow_invalid_state, next);
        return 0;
    }
    if (next == bow_state)
        return next;
    if (totalclock - bow_clock > bow_frames[bow_state].duration) {
        switch (bow_state) {
            case 4:
                check_player(myconnectindex, bow_state_player);
                player_sound(7, players[myconnectindex].i);
                break;
            case 6:
                bow_loaded = 1;
                break;
            case 2:
                bow_loaded = 0;
                break;
        }
        bow_state = next;
        bow_clock = totalclock;
    }
    return bow_state;
}
