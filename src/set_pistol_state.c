#include "WEAPONS.H"

int set_pistol_state(int next)
{
    int mode = pistol_state, result = next;
    if (next < 0 || next >= 15) {
        result = 0;
        goto done;
    }
    if (next == mode)
        goto done;
    if (totalclock - pistol_clock > pistol_frames[mode].duration) {
        switch (mode) {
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
        mode = next;
        pistol_clock = totalclock;
    }
    result = mode;
done:
    pistol_state = mode;
    return result;
}
