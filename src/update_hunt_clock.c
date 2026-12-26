#include "HUNT.H"

void update_hunt_clock(void)
{
    ++hunt_ticks;
    ++hunt_subsecond;
    if (hunt_subsecond == 4) {
        if (timer0 > 0)
            --timer0;
        if (timer1 > 0)
            --timer1;
        if (timer2 > 0)
            --timer2;
        if (timer3 > 0)
            --timer3;
        ++hunt_seconds;
        hunt_subsecond = 0;
        if (hunt_seconds == 10) {
            ++hunt_minutes;
            hunt_seconds = 0;
        }
    }
}
