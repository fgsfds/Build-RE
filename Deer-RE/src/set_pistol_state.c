#include "WEAPONS.H"

int set_pistol_state(int next)
{

    if (next < 0 || next >= 15) {
        return 0;
    }
    if (next == pistol_state)
        return pistol_state;
    if (totalclock - pistol_clock > pistol_frames[pistol_state].duration) {
        int old_state = pistol_state;
        switch (old_state) {
            case 10:
                check_player(myconnectindex, pistol_state_player);
                player_sound(1, players[myconnectindex].i);
                break;
            case 14:
                pistol_loaded = 6;
                break;
            case 2:
                if (!pistol_loaded)
                    print_notice(pistol_empty_error);
                else
                    --pistol_loaded;
                break;
        }
        pistol_state = next;
        pistol_clock = totalclock;
    }
    return pistol_state;
}
