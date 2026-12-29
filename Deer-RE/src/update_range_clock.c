#include "HUNT.H"

void update_range_clock(void)
{
    if (range_state == 2)
        return;
    if (range_state == 1) {
        if ((int)(totalclock - range_end_clock) >= 240) {
            check_high_score();
            range_state = 2;
        }
    } else {
        if (totalclock - range_tick_clock >= 120) {
            if (range_seconds > 0)
                --range_seconds;
            else if (range_minutes > 0) {
                range_seconds = 59;
                --range_minutes;
            } else {
                range_state = 1;
                check_player(myconnectindex, range_player_label);
                range_end_clock = totalclock;
                show_quote(145, &players[myconnectindex]);
            }
            range_tick_clock = totalclock;
            weapon_notice(32);
        }
    }
}
