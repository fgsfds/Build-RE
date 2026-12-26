#include "WEAPONS.H"

int set_shotgun_state(int next)
{

    if (next < 0 || next >= 15) {
        return -1;
    }
    if (next == shotgun_state)
        return next;
    if (totalclock - shotgun_clock > shotgun_frames[shotgun_state].duration) {
        switch (shotgun_state) {
            case 7:
            case 11:
                check_player(myconnectindex, shotgun_state_player);
                player_sound(3, players[myconnectindex].i);
                break;
            case 10:
            case 14:
                shotgun_loaded = 1;
                break;
            case 6:
                shotgun_loaded = 0;
                break;
        }
        shotgun_state = next;
        shotgun_clock = totalclock;
    }
    return shotgun_state;
}
