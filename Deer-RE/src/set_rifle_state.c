#include "WEAPONS.H"

int set_rifle_state(int next)
{

    if (next < 0 || next >= 17) {
        return -1;
    }
    if (next == rifle_state)
        return next;
    if (totalclock - rifle_clock > rifle_frames[rifle_state].duration) {
        switch (rifle_state) {
            case 7:
            case 12:
                check_player(myconnectindex, rifle_state_player);
                player_sound(5, players[myconnectindex].i);
                break;
            case 11:
            case 16:
                rifle_loaded = 1;
                break;
            case 6:
                rifle_loaded = 0;
                break;
        }
        rifle_state = next;
        rifle_clock = totalclock;
    }
    return rifle_state;
}
