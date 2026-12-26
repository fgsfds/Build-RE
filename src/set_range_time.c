#include "HUNT.H"

void set_range_time(unsigned minutes)
{
    range_minutes = minutes;
    range_tick_clock = 0;
    range_seconds = 0;
    range_state = 0;
}
